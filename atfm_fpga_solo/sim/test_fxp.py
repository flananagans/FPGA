"""
cocotb testbenches for fixed_pt_resize, fixed_pt_mult and fixed_pt_add.

Behaviour being checked (written from the spec, not from the RTL):
  A W-bit signed raw integer r with F fractional bits has the value r * 2**-F.
  Each module forms an exact result  (resize: X,  mult: X*Y,  add: X +/- Y)  and then
      ideal    = floor(exact * 2**FRAC_WIDTH_Z)        truncation, no rounding
      Z        = ideal wrapped to WIDTH_Z bits         two's complement, no saturation
      overflow = 1  iff  ideal does not fit in WIDTH_Z signed bits
  Python ints have unlimited precision, so `exact` and `ideal` below have no width at all.

Integer bits (I = WIDTH - FRAC_WIDTH, sign bit included) Z needs so overflow can never go high:
  resize: I_X          mult: I_X + I_Y          add / sub: max(I_X, I_Y) + 1

What it tests (one build per entry in CONFIGS; the five tests run against that build's module):
  1. Port widths: the build really got the parameters we asked for.
  2. Input corners: min, min+1, -2, -1, 0, 1, 2, max-1, max, powers of two +/-1, for every input, crossed.
  3. Z boundaries: vectors aimed so the exact result lands 1 LSB inside / on / 1 LSB outside the Z range
     (and on both sides of each floor step), which is exactly where wrap and floor bugs live.
  4. Random: uniform, log-uniform magnitude (small numbers, low bits) and near full scale.
  5. Exhaustive: every input combination, when the input space is small enough.
  CONFIGS deliberately include UNDERSIZED outputs (fewer integer bits than the rule needs),
  oversized outputs, widening, identity, negative FRAC_WIDTH_Z, the RTL's computed default
  FRAC_WIDTH_Z, and >64-bit widths.

For every run it prints the error between the DUT and the exact Python result:
  - truncation error on in-range results (must be in (-1, 0] Z LSB, mean ~ -0.5 LSB = floor bias),
  - wrap error on out-of-range results (must be k * 2**WIDTH_Z LSB, and overflow must be high),
and asserts: bit-exact vs the model, no undetected wraps, no false overflow alarms, full-range
configs never overflow, undersized configs really do overflow at the corners, and the integer-bit
rule above is exact (sufficient always, and the corners need exactly that many bits).

Plots / CSVs go to ./plots/, and a one-line-per-run summary table is printed at the end.
Run one subset:  FXP_ONLY=mul_ python test_fixed_pt.py
"""
import csv
import itertools
import json
import os
import random
import sys
import zlib
from fractions import Fraction
from pathlib import Path

import cocotb
from cocotb.triggers import Timer
try:
    from cocotb.runner import get_runner            # cocotb 1.8 / 1.9
except ImportError:
    from cocotb_tools.runner import get_runner      # cocotb 2.x
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

test_file = os.path.basename(__file__).replace(".py", "")

# ---- files / knobs ----
HDL_FILES = ["fixed_pt_resize.sv", "fixed_pt_mult.sv", "fixed_pt_add.sv"]   # all in every build (mult/add use resize)
PLOT_DIR = Path(__file__).resolve().parent / "plots"
SUMMARY_DIR = PLOT_DIR / "summary"
SEED = int(os.getenv("FXP_SEED", "12345"))
N_RANDOM = 4000                    # random vectors per config
EXHAUSTIVE_LIMIT = 1 << 14         # run the exhaustive test if the input space is at most this
MAX_TARGET_VECS = 10000            # cap on Z-boundary vectors (randomly subsampled above this)
SETTLE_NS = 1                      # combinational settle time after driving inputs
WORST_N = 5                        # worst vectors printed per run
WRITE_CSV = True

R, M, A = "fixed_pt_resize", "fixed_pt_mult", "fixed_pt_add"

# ---- configurations: W* = WIDTH_*, F* = FRAC_WIDTH_*, FZ=None -> use the RTL default (resize only) ----
# "UNDER" = Z deliberately has fewer integer bits than the sizing rule requires (overflow must be flagged).
CONFIGS = [
    # ---------------- fixed_pt_resize ----------------
    dict(name="rs_q4.28_to_q4.12",            module=R, WX=32, FX=28, WZ=16, FZ=12),    # full range, drops 16 frac bits
    dict(name="rs_q4.28_default_fz",          module=R, WX=32, FX=28, WZ=16, FZ=None),  # RTL default FZ -> 12
    dict(name="rs_q4.28_to_q1.15_UNDER",      module=R, WX=32, FX=28, WZ=16, FZ=15),    # 3 int bits short
    dict(name="rs_q2.14_to_q4.20_widen",      module=R, WX=16, FX=14, WZ=24, FZ=20),    # adds int + frac bits, exact
    dict(name="rs_q8.8_to_q6.10_UNDER",       module=R, WX=16, FX=8,  WZ=16, FZ=10),    # adds frac, loses int
    dict(name="rs_q8.8_identity",             module=R, WX=16, FX=8,  WZ=16, FZ=8),
    dict(name="rs_q12.4_default_negfz",       module=R, WX=16, FX=4,  WZ=8,  FZ=None),  # default FZ = -4 (LSB = 16)
    dict(name="rs_q2.6_to_q2.2_exh",          module=R, WX=8,  FX=6,  WZ=4,  FZ=2),
    dict(name="rs_q2.6_to_q1.3_exh_UNDER",    module=R, WX=8,  FX=6,  WZ=4,  FZ=3),
    dict(name="rs_q20.60_to_q20.20_wide",     module=R, WX=80, FX=60, WZ=40, FZ=20),    # >64-bit input
    dict(name="rs_q20.60_to_q8.32_wide_UNDER", module=R, WX=80, FX=60, WZ=40, FZ=32),
    # ---------------- fixed_pt_mult ----------------
    dict(name="mul_q1.15xq1.15_to_q2.30",       module=M, WX=16, FX=15, WY=16, FY=15, WZ=32, FZ=30),  # exact
    dict(name="mul_q1.15xq1.15_to_q2.14",       module=M, WX=16, FX=15, WY=16, FY=15, WZ=16, FZ=14),  # truncated
    dict(name="mul_q1.15xq1.15_to_q1.15_UNDER", module=M, WX=16, FX=15, WY=16, FY=15, WZ=16, FZ=15),  # (-1)(-1) only
    dict(name="mul_q1.15xq1.15_to_q8.24_over",  module=M, WX=16, FX=15, WY=16, FY=15, WZ=32, FZ=24),  # oversized
    dict(name="mul_q4.12xq1.7_to_q5.19",        module=M, WX=16, FX=12, WY=8,  FY=7,  WZ=24, FZ=19),  # mixed, exact
    dict(name="mul_q4.12xq1.7_to_q5.3",         module=M, WX=16, FX=12, WY=8,  FY=7,  WZ=8,  FZ=3),
    dict(name="mul_q8.8xq8.8_to_q4.12_UNDER",   module=M, WX=16, FX=8,  WY=16, FY=8,  WZ=16, FZ=12),  # 12 bits short
    dict(name="mul_q1.31xq1.31_to_q2.62",       module=M, WX=32, FX=31, WY=32, FY=31, WZ=64, FZ=62),
    dict(name="mul_q8.40xq20.20_to_q28.60_wide",       module=M, WX=48, FX=40, WY=40, FY=20, WZ=88, FZ=60),
    dict(name="mul_q8.40xq20.20_to_q24.40_wide_UNDER", module=M, WX=48, FX=40, WY=40, FY=20, WZ=64, FZ=40),
    dict(name="mul_q2.2xq2.2_to_q4.4_exh",       module=M, WX=4,  FX=2,  WY=4,  FY=2,  WZ=8,  FZ=4),
    dict(name="mul_q2.2xq2.2_to_q3.1_exh_UNDER", module=M, WX=4,  FX=2,  WY=4,  FY=2,  WZ=4,  FZ=1),
    dict(name="mul_q1.6xq3.4_to_q4.6_exh",       module=M, WX=7,  FX=6,  WY=7,  FY=4,  WZ=10, FZ=6),
    # ---------------- fixed_pt_add ----------------
    dict(name="add_q1.15_q1.15_to_q2.15",        module=A, WX=16, FX=15, WY=16, FY=15, WZ=17, FZ=15, SUB=0),
    dict(name="add_q1.15_q1.15_to_q1.15_UNDER",  module=A, WX=16, FX=15, WY=16, FY=15, WZ=16, FZ=15, SUB=0),
    dict(name="sub_q1.15_q1.15_to_q2.15",        module=A, WX=16, FX=15, WY=16, FY=15, WZ=17, FZ=15, SUB=1),
    dict(name="sub_q1.15_q1.15_to_q1.15_UNDER",  module=A, WX=16, FX=15, WY=16, FY=15, WZ=16, FZ=15, SUB=1),
    dict(name="add_q4.12_q1.7_to_q5.12",         module=A, WX=16, FX=12, WY=8,  FY=7,  WZ=17, FZ=12, SUB=0),
    dict(name="add_q4.12_q1.7_to_q5.3",          module=A, WX=16, FX=12, WY=8,  FY=7,  WZ=8,  FZ=3,  SUB=0),
    dict(name="sub_q4.12_q1.7_to_q4.12_UNDER",   module=A, WX=16, FX=12, WY=8,  FY=7,  WZ=16, FZ=12, SUB=1),
    dict(name="add_q4.12_q4.12_to_q2.14_UNDER",  module=A, WX=16, FX=12, WY=16, FY=12, WZ=16, FZ=14, SUB=0),
    dict(name="add_q1.7_q1.7_to_q2.10_morefrac", module=A, WX=8,  FX=7,  WY=8,  FY=7,  WZ=12, FZ=10, SUB=0),
    dict(name="add_q1.15_q1.15_to_q8.24_over",   module=A, WX=16, FX=15, WY=16, FY=15, WZ=32, FZ=24, SUB=0),
    dict(name="add_q10.60_q30.10_to_q31.60_wide",       module=A, WX=70, FX=60, WY=40, FY=10, WZ=91, FZ=60, SUB=0),
    dict(name="sub_q10.60_q30.10_to_q30.34_wide_UNDER", module=A, WX=70, FX=60, WY=40, FY=10, WZ=64, FZ=34, SUB=1),
    dict(name="add_q2.2_q1.3_to_q3.3_exh",       module=A, WX=4,  FX=2,  WY=4,  FY=3,  WZ=6,  FZ=3,  SUB=0),
    dict(name="add_q2.2_q1.3_to_q2.3_exh_UNDER", module=A, WX=4,  FX=2,  WY=4,  FY=3,  WZ=5,  FZ=3,  SUB=0),
    dict(name="sub_q2.2_q1.3_to_q3.3_exh",       module=A, WX=4,  FX=2,  WY=4,  FY=3,  WZ=6,  FZ=3,  SUB=1),
    dict(name="sub_q4.3_q4.3_to_q4.1_exh_UNDER", module=A, WX=7,  FX=3,  WY=7,  FY=3,  WZ=5,  FZ=1,  SUB=1),
]


# ---------------------------------------------------------------- width-free integer helpers
def smin(w): return -(1 << (w - 1))
def smax(w): return (1 << (w - 1)) - 1


def to_signed(v, w):
    v &= (1 << w) - 1
    return v - (1 << w) if v >> (w - 1) else v


def lsb(f):
    """Value of one LSB with f fractional bits (f may be negative)."""
    return Fraction(1, 1 << f) if f >= 0 else Fraction(1 << -f)


def real(raw, f):
    return raw * lsb(f)


def floor_shift(raw, s):
    """floor(raw / 2**s) for any sign of raw and s (Python >> is a floor)."""
    return raw >> s if s >= 0 else raw << -s


def signed_bits(v):
    """Minimum two's-complement width that holds v."""
    return (v.bit_length() if v >= 0 else (~v).bit_length()) + 1


def qfmt(w, f):
    return f"Q{w - f}.{f}"


# ---------------------------------------------------------------- reference models (unlimited precision)
class FxpModel:
    two_inputs = True

    def __init__(self, c):
        self.c = c

    def predict(self, x, y):
        c = self.c
        e = self.exact(x, y)                              # exact result, integer at self.fe frac bits
        ideal = floor_shift(e, self.fe - c["FZ"])         # truncate (floor) to FRAC_WIDTH_Z, no width limit
        fits = smin(c["WZ"]) <= ideal <= smax(c["WZ"])
        return dict(exact=e, ideal=ideal, m_z=to_signed(ideal, c["WZ"]), m_ovf=int(not fits))


class ResizeModel(FxpModel):
    two_inputs = False

    def __init__(self, c):
        super().__init__(c)
        self.fe = c["FX"]
        self.int_needed = c["WX"] - c["FX"]

    def exact(self, x, y):
        return x


class MultModel(FxpModel):
    def __init__(self, c):
        super().__init__(c)
        self.fe = c["FX"] + c["FY"]
        self.int_needed = (c["WX"] - c["FX"]) + (c["WY"] - c["FY"])

    def exact(self, x, y):
        return x * y


class AddModel(FxpModel):
    def __init__(self, c):
        super().__init__(c)
        self.fe = max(c["FX"], c["FY"])
        self.int_needed = max(c["WX"] - c["FX"], c["WY"] - c["FY"]) + 1
        self.sign = -1 if c.get("SUB", 0) else 1

    def exact(self, x, y):
        c = self.c
        return (x << (self.fe - c["FX"])) + self.sign * (y << (self.fe - c["FY"]))


MODELS = {R: ResizeModel, M: MultModel, A: AddModel}


def resolve(cfg):
    c = dict(cfg)
    if c.get("FZ") is None:
        assert c["module"] == R, f"{c['name']}: only fixed_pt_resize has a computed FRAC_WIDTH_Z default"
        c["FZ"] = c["WZ"] - (c["WX"] - c["FX"])           # what the RTL default should evaluate to
    model = MODELS[c["module"]](c)
    c.update(FE=model.fe, IZ=c["WZ"] - c["FZ"], INT_NEEDED=model.int_needed)
    c["FULL_RANGE"] = c["IZ"] >= c["INT_NEEDED"]
    c["LOSSLESS"] = c["FZ"] >= c["FE"]
    return c, model


def describe(c):
    z = qfmt(c["WZ"], c["FZ"])
    if c["module"] == R:
        return f"{qfmt(c['WX'], c['FX'])} -> {z}"
    op = " x " if c["module"] == M else (" - " if c.get("SUB", 0) else " + ")
    return f"{qfmt(c['WX'], c['FX'])}{op}{qfmt(c['WY'], c['FY'])} -> {z}"


def rtl_params(cfg):
    p = {"WIDTH_X": cfg["WX"], "FRAC_WIDTH_X": cfg["FX"], "WIDTH_Z": cfg["WZ"]}
    if cfg.get("FZ") is not None:
        p["FRAC_WIDTH_Z"] = cfg["FZ"]
    if cfg["module"] != R:
        p.update(WIDTH_Y=cfg["WY"], FRAC_WIDTH_Y=cfg["FY"])
    if cfg["module"] == A:
        p["SUBTRACT"] = int(cfg.get("SUB", 0))
    return p


# the runner hands each simulation its config through the environment
_cfg_json = os.environ.get("FXP_CFG")
C, MODEL = resolve(json.loads(_cfg_json)) if _cfg_json else (None, None)
EXHAUSTIVE_OK = C is not None and \
    (1 << (C["WX"] + (C["WY"] if MODEL.two_inputs else 0))) <= EXHAUSTIVE_LIMIT


# ---------------------------------------------------------------- stimulus
def edge_values(w):
    """min, min+1, -2..2, max-1, max, and powers of two +/-1 (a subset of k for wide inputs)."""
    lo, hi = smin(w), smax(w)
    vals = {lo, lo + 1, lo + 2, -2, -1, 0, 1, 2, hi - 2, hi - 1, hi}
    for k in {0, 1, 2, w // 2, w - 3, w - 2}:
        if 0 <= k <= w - 2:
            p = 1 << k
            vals |= {p - 1, p, p + 1, -p - 1, -p, -p + 1}
    return sorted(v for v in vals if lo <= v <= hi)


def corner_vectors():
    xs = edge_values(C["WX"])
    ys = edge_values(C["WY"]) if MODEL.two_inputs else [0]
    return list(itertools.product(xs, ys))


def target_vectors(rng):
    """Vectors whose exact result sits right at the Z range limits (and around 0), on both sides of a floor step."""
    c, m = C, MODEL
    s = c["FE"] - c["FZ"]
    zlo, zhi = smin(c["WZ"]), smax(c["WZ"])
    targets = set()                                       # exact results (integers at FE frac bits) to aim for
    for b in (zlo - 2, zlo - 1, zlo, zlo + 1, -1, 0, 1, zhi - 1, zhi, zhi + 1, zhi + 2):
        if s >= 0:
            first = b << s                                # smallest exact value that floors to Z = b
            targets |= {first - 1, first, first + (1 << s) - 1, first + (1 << s)}
        else:
            e = b >> -s
            targets |= {e - 1, e, e + 1}
    xlo, xhi = smin(c["WX"]), smax(c["WX"])
    vecs = set()
    if not m.two_inputs:
        vecs = {(t, 0) for t in targets if xlo <= t <= xhi}
    else:
        ylo, yhi = smin(c["WY"]), smax(c["WY"])
        xs = set(edge_values(c["WX"])) | {rng.randint(xlo, xhi) for _ in range(8)}
        for t in targets:
            for x in xs:
                if c["module"] == M:
                    if x == 0:
                        continue
                    q = t // x                            # x*q is the multiple of x just below t
                else:
                    ax, ay = c["FE"] - c["FX"], c["FE"] - c["FY"]
                    q = (m.sign * (t - (x << ax))) >> ay  # solve x_aligned +/- y_aligned = t for y
                for y in (q - 1, q, q + 1):
                    if ylo <= y <= yhi:
                        vecs.add((x, y))
    vecs = sorted(vecs)
    if len(vecs) > MAX_TARGET_VECS:
        vecs = rng.sample(vecs, MAX_TARGET_VECS)
    return vecs


def rand_val(rng, w):
    lo, hi = smin(w), smax(w)
    p = rng.random()
    if p < 0.4:                                           # uniform over the full range
        return rng.randint(lo, hi)
    if p < 0.8:                                           # log-uniform magnitude: small values, low bits
        v = rng.getrandbits(rng.randint(1, w - 1))
        return -v - 1 if rng.random() < 0.5 else v
    return rng.choice([lo + rng.randint(0, 3), hi - rng.randint(0, 3)])   # hugging full scale


def random_vectors(rng, n=N_RANDOM):
    return [(rand_val(rng, C["WX"]), rand_val(rng, C["WY"]) if MODEL.two_inputs else 0) for _ in range(n)]


def exhaustive_vectors():
    xs = range(smin(C["WX"]), smax(C["WX"]) + 1)
    ys = range(smin(C["WY"]), smax(C["WY"]) + 1) if MODEL.two_inputs else [0]
    return list(itertools.product(xs, ys))


def _rng(tag):
    return random.Random(SEED ^ zlib.crc32(f"{C['name']}/{tag}".encode()))


# ---------------------------------------------------------------- DUT helpers
def wr(sig, val, w):
    assert smin(w) <= val <= smax(w), f"{sig._name}: {val} doesn't fit in {w} signed bits"
    sig.value = val & ((1 << w) - 1)


async def apply(dut, x, y):
    wr(dut.X, x, C["WX"])
    if MODEL.two_inputs:
        wr(dut.Y, y, C["WY"])
    await Timer(SETTLE_NS, "ns")
    return to_signed(int(dut.Z.value), C["WZ"]), int(dut.overflow.value)


# ---------------------------------------------------------------- error analysis
def analyse(recs):
    c = C
    q = lsb(c["FZ"])
    s = c["FE"] - c["FZ"]
    bound = Fraction(0) if s <= 0 else 1 - Fraction(1, 1 << s)   # worst floor error, in Z LSB
    st = dict(n=len(recs), mismatch=[], undetected=[], false_alarm=[], bad_wrap=[], trunc_oob=[],
              trunc_bound_lsb=float(bound))
    tr, ov, obs = [], [], 1
    for r in recs:
        r["exact_real"] = real(r["exact"], c["FE"])
        r["dut_real"] = real(r["z"], c["FZ"])
        r["err"] = r["dut_real"] - r["exact_real"]               # hardware minus true answer
        r["err_lsb"] = r["err"] / q
        obs = max(obs, signed_bits(r["ideal"]))
        if r["z"] != r["m_z"] or r["ovf"] != r["m_ovf"]:
            st["mismatch"].append(r)
        if r["z"] != r["ideal"] and not r["ovf"]:
            st["undetected"].append(r)                           # wrong value and nobody told us
        if r["ovf"] and not r["m_ovf"]:
            st["false_alarm"].append(r)
        if r["m_ovf"]:
            ov.append(r)
            if (r["z"] - r["ideal"]) % (1 << c["WZ"]):
                st["bad_wrap"].append(r)                         # not a clean two's-complement wrap
        else:
            tr.append(float(r["err_lsb"]))
            if not (-bound <= r["err_lsb"] <= 0):
                st["trunc_oob"].append(r)
    st["n_in_range"], st["n_overflow"] = len(tr), len(ov)
    st["n_flagged"] = sum(r["ovf"] for r in recs)
    st["trunc_max_lsb"] = max([0.0] + [-e for e in tr])
    st["trunc_mean_lsb"] = sum(tr) / len(tr) if tr else 0.0
    st["trunc_rms_lsb"] = (sum(e * e for e in tr) / len(tr)) ** 0.5 if tr else 0.0
    st["trunc_max_real"] = st["trunc_max_lsb"] * float(q)
    if ov:
        errs = [abs(r["err"]) for r in ov]
        st["wrap_max_real"], st["wrap_min_real"] = float(max(errs)), float(min(errs))
        st["wrap_max_rel"] = max(float(abs(r["err"]) / abs(r["exact_real"])) for r in ov)
        ks = [(r["z"] - r["ideal"]) >> c["WZ"] for r in ov]
        st["wrap_k"] = (min(ks), max(ks))
    st["obs_int_bits"] = obs - c["FZ"]
    st["worst"] = sorted(recs, key=lambda r: abs(r["err"]), reverse=True)[:WORST_N]
    return st


def fmt_rec(r):
    c = C
    s = f"X={r['x']} ({float(real(r['x'], c['FX'])):.8g})"
    if MODEL.two_inputs:
        s += f", Y={r['y']} ({float(real(r['y'], c['FY'])):.8g})"
    return (s + f" -> exact {float(r['exact_real']):.10g}, Z={r['z']} ({float(r['dut_real']):.10g}), "
            f"err {float(r['err']):+.6g} ({float(r['err_lsb']):+.4g} LSB), "
            f"overflow={r['ovf']} (model {r['m_ovf']})")


def report(dut, tag, st):
    c = C
    rng_txt = ("FULL RANGE (overflow impossible)" if c["FULL_RANGE"]
               else f"UNDERSIZED by {c['INT_NEEDED'] - c['IZ']} bit(s) (overflow possible, must be flagged)")
    prec_txt = ("lossless (no fractional bits dropped)" if c["LOSSLESS"]
                else f"drops {c['FE'] - c['FZ']} fractional bit(s)")
    L = [f"===== {c['name']} [{tag}]  {describe(c)}  ({st['n']} vectors) =====",
         f"  Z integer bits {c['IZ']}, sizing rule needs {c['INT_NEEDED']} -> {rng_txt}",
         f"  exact results observed in this run need {st['obs_int_bits']} integer bits",
         f"  Z LSB = 2^{-c['FZ']} = {float(lsb(c['FZ'])):.6g}; {prec_txt}",
         f"  truncation error, in-range results ({st['n_in_range']}): max |err| {st['trunc_max_lsb']:.6g} LSB "
         f"= {st['trunc_max_real']:.6g}, mean {st['trunc_mean_lsb']:+.6g} LSB, rms {st['trunc_rms_lsb']:.6g} LSB "
         f"(allowed [-{st['trunc_bound_lsb']:.6g}, 0] LSB)"]
    if st["n_overflow"]:
        L.append(f"  overflow: {st['n_overflow']} results out of range, {st['n_flagged']} flagged; "
                 f"|Z - exact| from {st['wrap_min_real']:.6g} to {st['wrap_max_real']:.6g} "
                 f"(up to {st['wrap_max_rel']:.3g}x the true value); Z off by k*2^{c['WZ']} LSB, "
                 f"k in [{st['wrap_k'][0]}, {st['wrap_k'][1]}]")
    else:
        L.append(f"  overflow: none in this run (overflow high on {st['n_flagged']} vectors)")
    L.append(f"  undetected wraps {len(st['undetected'])}, false alarms {len(st['false_alarm'])}, "
             f"model mismatches {len(st['mismatch'])}")
    L.append(f"  worst {WORST_N} |Z - exact|:")
    L += ["    " + fmt_rec(r) for r in st["worst"]]
    dut._log.info("\n".join(L))


def check(tag, st):
    c = C

    def first(lst, what):
        return f"{c['name']} [{tag}]: {len(lst)} {what}; first: {fmt_rec(lst[0])}"

    assert not st["undetected"], first(st["undetected"], "results WRAPPED WITHOUT overflow GOING HIGH")
    assert not st["false_alarm"], first(st["false_alarm"], "vectors with overflow high although Z fits")
    assert not st["bad_wrap"], first(st["bad_wrap"], "out-of-range results that are not a clean wrap")
    assert not st["trunc_oob"], first(st["trunc_oob"], "in-range results outside the floor-truncation bound")
    assert not st["mismatch"], first(st["mismatch"], "vectors differ from the bit-exact model "
                                     "(if this is a default-FZ config, check the RTL default)")
    assert st["obs_int_bits"] <= c["INT_NEEDED"], (
        f"exact results needed {st['obs_int_bits']} integer bits but the sizing rule says "
        f"{c['INT_NEEDED']} is enough -> the rule is wrong")
    if c["FULL_RANGE"]:
        assert st["n_flagged"] == 0, f"full-range config raised overflow on {st['n_flagged']} vectors"
    if tag in ("corners", "exhaustive"):
        if not c["FULL_RANGE"]:
            assert st["n_overflow"] > 0, "undersized config never overflowed: the corners should have hit it"
        if c["FZ"] >= 2 - c["INT_NEEDED"]:     # corner values are exact multiples of the Z LSB
            assert st["obs_int_bits"] == c["INT_NEEDED"], (
                f"corners only needed {st['obs_int_bits']} integer bits, rule says {c['INT_NEEDED']} "
                f"-> rule wastes bits")


# ---------------------------------------------------------------- output files
def write_csv(tag, recs):
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    c = C
    with open(PLOT_DIR / f"{c['name']}_{tag}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x_raw", "y_raw", "x", "y", "exact", "ideal_raw", "z_raw", "z", "err", "err_lsb",
                    "overflow_model", "overflow_dut"])
        for r in recs:
            w.writerow([r["x"], r["y"] if MODEL.two_inputs else "", float(real(r["x"], c["FX"])),
                        float(real(r["y"], c["FY"])) if MODEL.two_inputs else "",
                        float(r["exact_real"]), r["ideal"], r["z"], float(r["dut_real"]),
                        float(r["err"]), float(r["err_lsb"]), r["m_ovf"], r["ovf"]])


def _save(fig, name):
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(PLOT_DIR / f"{name}.png", dpi=110)
    plt.close(fig)


def plot_run(tag, recs, st):
    """
    3 panels.  (1) DUT output vs exact result: in range the points sit on the diagonal; red x = out of
    range (wrapped, must have overflow=1); dotted = Z range.  (2) truncation error of in-range results in
    Z LSB vs exact value: must stay in (-1, 0].  (3) histogram of that error: floor gives a mean ~ -0.5 LSB.
    """
    c = C
    ok = [r for r in recs if not r["m_ovf"]]
    bad = [r for r in recs if r["m_ovf"]]
    fig, ax = plt.subplots(3, 1, figsize=(10, 11), constrained_layout=True)
    ex = [float(r["exact_real"]) for r in recs]
    ax[0].plot([float(r["exact_real"]) for r in ok], [float(r["dut_real"]) for r in ok], "b.", ms=3,
               label=f"fits ({len(ok)})")
    if bad:
        ax[0].plot([float(r["exact_real"]) for r in bad], [float(r["dut_real"]) for r in bad], "rx", ms=5,
                   label=f"out of range ({len(bad)}, flagged {sum(r['ovf'] for r in bad)})")
    ax[0].plot([min(ex), max(ex)], [min(ex), max(ex)], "k--", lw=0.8, label="Z = exact")
    for v in (smin(c["WZ"]), smax(c["WZ"])):
        ax[0].axhline(float(real(v, c["FZ"])), color="gray", ls=":")
    ax[0].set_title("1) DUT output vs exact result (dotted = Z range)")
    ax[0].set_xlabel("exact (Python)")
    ax[0].set_ylabel("Z (DUT)")
    ax[0].legend(loc="upper left", fontsize=8)
    ax[1].plot([float(r["exact_real"]) for r in ok], [float(r["err_lsb"]) for r in ok], "g.", ms=3)
    ax[1].axhline(0, color="gray", ls=":")
    ax[1].axhline(-st["trunc_bound_lsb"], color="r", ls=":", label="floor bound")
    ax[1].set_title("2) Truncation error of in-range results, Z - exact (Z LSB): must be in (-1, 0]")
    ax[1].set_xlabel("exact (Python)")
    ax[1].set_ylabel("error (LSB)")
    ax[1].legend(fontsize=8)
    if ok:
        ax[2].hist([float(r["err_lsb"]) for r in ok], bins=50, color="g")
    ax[2].set_title(f"3) Truncation error histogram: mean {st['trunc_mean_lsb']:+.3f} LSB, "
                    f"rms {st['trunc_rms_lsb']:.3f} LSB")
    ax[2].set_xlabel("error (LSB)")
    for a in ax:
        a.grid(True, alpha=0.3)
    fig.suptitle(f"{c['name']} [{tag}]   {describe(c)}")
    _save(fig, f"{c['name']}_{tag}")


def save_summary(tag, st, fail):
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    row = dict(name=C["name"], tag=tag, format=describe(C), iz=C["IZ"], need=C["INT_NEEDED"],
               obs=st["obs_int_bits"], n=st["n"], ovf=st["n_overflow"], flag=st["n_flagged"],
               undet=len(st["undetected"]), false=len(st["false_alarm"]), mism=len(st["mismatch"]),
               tmax=st["trunc_max_lsb"], tmean=st["trunc_mean_lsb"], wmax=st.get("wrap_max_real", 0.0),
               result=("FAIL: " + fail.splitlines()[0][:90]) if fail else "pass")
    (SUMMARY_DIR / f"{C['name']}__{tag}.json").write_text(json.dumps(row))


async def run_vectors(dut, tag, vecs):
    recs = []
    for x, y in vecs:
        z, ovf = await apply(dut, x, y)
        recs.append(dict(x=x, y=y, z=z, ovf=ovf, **MODEL.predict(x, y)))
    st = analyse(recs)
    report(dut, tag, st)
    if WRITE_CSV:
        write_csv(tag, recs)
    plot_run(tag, recs, st)                     # plot before asserting so a failing run still leaves a plot
    try:
        check(tag, st)
    except AssertionError as e:
        save_summary(tag, st, str(e))
        raise
    save_summary(tag, st, "")
    return recs, st


# ---------------------------------------------------------------- tests
@cocotb.test(skip=C is None)
async def test_port_widths(dut):
    """The build has the widths this config asked for (catches a parameter that never reached the RTL)."""
    assert len(dut.X) == C["WX"], f"X is {len(dut.X)} bits, expected WIDTH_X={C['WX']}"
    if MODEL.two_inputs:
        assert len(dut.Y) == C["WY"], f"Y is {len(dut.Y)} bits, expected WIDTH_Y={C['WY']}"
    assert len(dut.Z) == C["WZ"], f"Z is {len(dut.Z)} bits, expected WIDTH_Z={C['WZ']}"
    dut._log.info(f"{C['name']}: {describe(C)}, Z int bits {C['IZ']} / needed {C['INT_NEEDED']}")


@cocotb.test(skip=C is None)
async def test_input_corners(dut):
    """Every input at min, min+1, -1, 0, 1, max-1, max and powers of two +/-1, all combinations."""
    await run_vectors(dut, "corners", corner_vectors())


@cocotb.test(skip=C is None)
async def test_z_boundaries(dut):
    """Exact results 1 LSB inside / on / outside the Z range and on both sides of each floor step."""
    await run_vectors(dut, "z_boundary", target_vectors(_rng("z_boundary")))


@cocotb.test(skip=C is None)
async def test_random(dut):
    """Uniform, log-uniform (small magnitudes) and near-full-scale random inputs."""
    await run_vectors(dut, "random", random_vectors(_rng("random")))


@cocotb.test(skip=not EXHAUSTIVE_OK)
async def test_exhaustive(dut):
    """Every possible input combination (small configs only)."""
    await run_vectors(dut, "exhaustive", exhaustive_vectors())


# ---------------------------------------------------------------- runner
def print_summary(crashed, ran):
    rows = [json.loads(p.read_text()) for p in sorted(SUMMARY_DIR.glob("*.json"))]
    print("\n" + "=" * 170)
    print(f"{'config':40} {'run':10} {'format':26} {'Zint/need/seen':>14} {'n':>6} {'ovf':>6} {'flag':>6} "
          f"{'undet':>5} {'false':>5} {'trunc max':>9} {'mean':>7} {'max wrap err':>12}  result")
    print("-" * 170)
    for r in rows:
        print(f"{r['name']:40} {r['tag']:10} {r['format']:26} {r['iz']:>4}/{r['need']:>4}/{r['obs']:>4} "
              f"{r['n']:>6} {r['ovf']:>6} {r['flag']:>6} {r['undet']:>5} {r['false']:>5} {r['tmax']:>9.4f} "
              f"{r['tmean']:>+7.3f} {r['wmax']:>12.5g}  {r['result']}")
    missing = sorted(set(ran) - {r["name"] for r in rows})
    for name in missing:
        print(f"{name:40} -- no results (build or simulation crashed)")
    for msg in crashed:
        print(f"CRASH {msg}")
    n_fail = sum(r["result"] != "pass" for r in rows) + len(missing)
    print("=" * 170)
    print(f"{len(rows)} runs, {n_fail} failed/missing  (trunc in Z LSB, wrap error in real units)")


def fxp_runner():
    sim = os.getenv("SIM", "verilator")
    only = os.getenv("FXP_ONLY", "")
    proj_path = Path(__file__).resolve().parent.parent
    sources = [proj_path / "hdl" / f for f in HDL_FILES]
    build_args = ["--Wall", "-Wno-fatal", "--timing"]
    sys.path.append(str(proj_path / "sim"))
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)
    for p in SUMMARY_DIR.glob("*.json"):
        p.unlink()
    runner = get_runner(sim)
    crashed, ran = [], []
    for cfg in CONFIGS:
        if only and only not in cfg["name"]:
            continue
        ran.append(cfg["name"])
        build_dir = proj_path / "sim_build" / cfg["name"]
        try:
            runner.build(sources=sources, hdl_toplevel=cfg["module"], always=True, build_dir=build_dir,
                         build_args=build_args, parameters=rtl_params(cfg),
                         timescale=("1ns", "1ps"), waves=False)
            runner.test(hdl_toplevel=cfg["module"], test_module=test_file, build_dir=build_dir,
                        extra_env={"FXP_CFG": json.dumps(cfg)}, waves=False)
        except (Exception, SystemExit) as e:          # keep going so one bad config doesn't hide the rest
            crashed.append(f"{cfg['name']}: {e}")
    print_summary(crashed, ran)


if __name__ == "__main__":
    fxp_runner()
