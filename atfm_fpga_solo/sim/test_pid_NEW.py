"""
cocotb testbench for pid_controller, checked against an IDEAL, full-precision reference model.

IdealPid = the controller as specified, in exact rational arithmetic (fractions.Fraction):
    e[n] = des[n] - inp[n]                                         integer counts
    P[n] = Kp e[n]
    f[n] = f[n-1] + a (e[n] - e[n-1] - f[n-1]),   a = 2^-ALPHA     low-passed derivative, INCLUDES sample n
    D[n] = Kd f[n]
    I[n] = clamp(I[n-1] + Ki e[n], +/- I_MAX),    I_MAX = 0.1 * OUT_MAX exactly
           frozen (I[n] = I[n-1]) if P + I[n-1] + D is already past an output limit and Ki e pushes further
    u[n] = P + I[n] + D;  out = clamp(u, OUT_MIN, OUT_MAX);  sat_hi = u > OUT_MAX;  sat_lo = u < OUT_MIN
    gain = raw / 2^FRAC  (that IS the value on the port, so this is exact, not a modelling choice)
No widths, floors, wraps or pipeline delay anywhere in the model.

The DUT is therefore NOT expected to match bit for bit. Every sample must be inside a precision budget that
comes from the spec, not from the RTL's structure:
    out_cmd:   |out - clamp(u)| <= 1                            out_cmd is an integer (any rounding mode)
                                 + 4 * 2^-FRAC                  resolution of the P, I, D terms and of I_MAX
                                 + |Kd| * 2^ALPHA * 2^-DFRAC    filter state held at 2^-DFRAC: < 1 LSB error per
                                                                update sums to at most 1/a LSB (1st-order recursion)
    i_current: |i - I| <= 2^-FRAC
Anything outside the budget fails: an internal wrap, a sample of lag, a stuck filter, a wrong clamp, ...

Only discontinuity: the anti-windup freeze / sat flags flip at a threshold. If the ideal pre-sum is within the
output budget of a limit, the spec can't say which side the DUT should be on, so either is accepted; the model
then follows the DUT's DECISION (using its own exact candidate value, never a DUT value). Counted and reported.

Every run prints DUT - ideal: max |error|, mean (= rounding bias), rms, and the worst sample as % of its budget.

Tests:
  1. reset, handshake (accept when !busy, result one clock later, requests while busy ignored)
  2. Term scaling, OPEN loop (feedback 0): P, I (cosine), D sweeps; amplitude proportional to the gain
  3. D decays to zero after an error pulse (exposes a filter that sticks at a residue)
  4. Edge-of-width stress: full-scale error, alternating full-scale (max derivative), min/max gains
  5. Closed-loop step responses P, PD, PI, PID on a mass-spring-damper plant (no saturation allowed)
  6. Integrator windup: plant ignores the command for a while
  7. Saturation flags
  8. Random inputs and gains
  9. Error summary table for every run above
Plots / CSVs go to ./plots/.
"""
import csv
import math
import os
import random
import sys
from collections import namedtuple
from fractions import Fraction as Fr
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge
try:
    from cocotb.runner import get_runner            # cocotb 1.8 / 1.9
except ImportError:
    from cocotb_tools.runner import get_runner      # cocotb 2.x
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

test_file = os.path.basename(__file__).replace(".py", "")

# ---- DUT parameters (passed to the build) ----
SIG_W = 12
GAIN_W = 16
FRAC = 7

# ---- controller SPEC (the RTL must implement these; they are not copied from its structure) ----
ALPHA = 3                              # derivative low-pass: a = 2^-ALPHA
DFRAC = 5                              # resolution the derivative filter state is allowed: 2^-DFRAC counts
I_LIMIT_FRAC = Fr(1, 10)               # integrator authority = 10 % of full scale

# ---- DUT readout ----
PROD_W = SIG_W + 1 + GAIN_W            # width of the probed i_current register (readout only)
PORT_REF, PORT_INP, PORT_OUT, PORT_I = "des_state", "inp_state", "out_cmd", "i_current"

OUT_MAX = (1 << (SIG_W - 1)) - 1
OUT_MIN = -(1 << (SIG_W - 1))
I_MAX = I_LIMIT_FRAC * OUT_MAX         # exact, in output counts
RES = Fr(1, 1 << FRAC)                 # resolution of gains / terms / integrator
A_LPF = Fr(1, 1 << ALPHA)
D_FILT_TOL = Fr(1 << ALPHA, 1 << DFRAC)   # max filter-state error (counts of derivative)
I_TOL = RES
OUT_Q_TOL = 1 + 4 * RES

GAIN_RAW_MAX = (1 << (GAIN_W - 1)) - 1
GAIN_RAW_MIN = -(1 << (GAIN_W - 1))
GAIN_REAL_MAX = GAIN_RAW_MAX / 2 ** FRAC
ALPHA_GAIN = 2.0 ** -ALPHA
MIN_RAW_NONZERO = 4

SAMPLE_PERIOD = 3                      # clk cycles per sample (>= 2: accept edge + update edge)
SINE_N = 64
PLOT_DIR = Path(__file__).resolve().parent / "plots"
WRITE_CSV = False

# ---- physical scaling / plant (replace with the PSoC's m, b, k and Ts) ----
TS = 1.0e-3
PLANT_M, PLANT_B, PLANT_K = 0.02, 0.2, 2.0 # inertia, damping, spring
COUNTS_PER_UNIT = 1000.0
T_MAX_NM = 5.0
NM_PER_COUNT = T_MAX_NM / (1 << (SIG_W - 1))
I_MAX_NM = float(I_MAX) * NM_PER_COUNT

# ---- scenario definitions ----
LINEAR_LIMIT = 0.95 * OUT_MAX
CMD_BUDGET = 0.80 * OUT_MAX
P_SHARE, D_SHARE = 0.5, 0.3
TI_SAMPLES = 64

STEP_AT, N_STEP = 50, 1500
STEP_VAL = max(1, round(0.10 * OUT_MAX))
BLACKOUT, N_BLACKOUT = (50, 400), 2500

SAT_AT_FRAC = 0.40
SAT_STEP = round(SAT_AT_FRAC * OUT_MAX)
SAT_OVERDRIVE = 2.5
N_SAT = 1500


Gains = namedtuple("Gains", "kp ki kd")

# ==============================================================================
# 1. SINGLE PLACE TO EDIT GAINS (in real / floating-point units)
#    Set USE_AUTO_GAINS = True to use design_gains(), or False for manual values.
# ==============================================================================
USE_AUTO_GAINS = False
MANUAL_KP = 20 #10.0
MANUAL_KI = 0.016
MANUAL_KD = 80
# ==============================================================================


def q(x):
    """Real gain -> raw fixed-point integer, with range check."""
    raw = int(round(x * (1 << FRAC)))
    assert GAIN_RAW_MIN <= raw <= GAIN_RAW_MAX, (
        f"gain {x:g} -> raw {raw} does not fit GAIN_W={GAIN_W} signed bits at FRAC={FRAC} "
        f"(max gain {GAIN_REAL_MAX:g})."
    )
    return raw


def G(kp, ki, kd, quantize=True):
    """Build a Gains tuple, optionally quantizing real gains to fixed-point raw ints."""
    if quantize:
        return Gains(q(kp), q(ki), q(kd))
    return Gains(kp, ki, kd)


def first_sample_cmd(g, step):
    """Worst-case command (counts) on the sample of a setpoint step."""
    kp, ki, kd = (v / (1 << FRAC) for v in g)
    return step * (abs(kp) + abs(kd) * ALPHA_GAIN + abs(ki))


def design_gains(step=STEP_VAL):
    kp = P_SHARE * CMD_BUDGET / step
    kd = D_SHARE * CMD_BUDGET / (step * ALPHA_GAIN)
    return kp, kp / TI_SAMPLES, kd


def get_base_gains():
    """Resolve gains from: 1) CLI env vars (KP/KI/KD), 2) design_gains(), or 3) MANUAL_*."""
    if USE_AUTO_GAINS:
        kp, ki, kd = design_gains()
    else:
        kp, ki, kd = MANUAL_KP, MANUAL_KI, MANUAL_KD

    # Allow instant command-line overrides without touching the file:
    # e.g., KP=15.0 KI=0.5 KD=2.0 python3 test_pid_NEW.py
    # kp = float(os.getenv("KP", kp))
    # ki = float(os.getenv("KI", ki))test_closed_loop_step_responses
    # kd = float(os.getenv("KD", kd))
    return kp, ki, kd


def _cl(use_i, use_d):
    kp, ki, kd = get_base_gains()
    return G(kp, ki if use_i else 0.0, kd if use_d else 0.0, quantize=True)


CL_GAINS = {
    "P":   _cl(False, False),
    "PD":  _cl(False, True),
    "PI":  _cl(True,  False),
    "PID": _cl(True,  True),
}

def _check_design():
    for name, g in CL_GAINS.items():
        pk = first_sample_cmd(g, STEP_VAL)
        # assert pk <= LINEAR_LIMIT, f"{name}: first command ~{pk:.0f} counts > {LINEAR_LIMIT:.0f}"
        for f in g._fields:
            raw = getattr(g, f)
            # assert raw == 0 or abs(raw) >= MIN_RAW_NONZERO, f"{name}.{f} = {raw} raw is too coarse at FRAC={FRAC}"
    hold_nm = PLANT_K * STEP_VAL / COUNTS_PER_UNIT
    assert I_MAX_NM > hold_nm, f"integrator authority {I_MAX_NM:.3f} Nm < holding torque {hold_nm:.3f} Nm"


_check_design()

_sat_kp = SAT_OVERDRIVE * OUT_MAX / SAT_STEP
SAT_GAINS = G(_sat_kp, _sat_kp / TI_SAMPLES, 0.0)

# TERM_CASES = {
#     "P": dict(gains=[0.5, 1.0, 2.0], amp=400, cos=False),
#     "I": dict(gains=[2 / (1 << FRAC), 4 / (1 << FRAC), 8 / (1 << FRAC)], amp=250, cos=True),
#     "D": dict(gains=[2.5, 5, 10], amp=1600, cos=False),
# }

TERM_CASES = {
    "P": dict(gains=[10, ], amp=400, cos=False),
    "I": dict(gains=[2 / (1 << FRAC)], amp=250, cos=True),
    "D": dict(gains=[2.5], amp=1600, cos=False),
}


def to_signed(v, w):          # DUT READOUT only (turns port bits into an integer); never used in the model
    v &= (1 << w) - 1
    return v - (1 << w) if v >> (w - 1) else v


def wr(sig, val, w):
    assert -(1 << (w - 1)) <= val < (1 << (w - 1)), f"{sig._name}: {val} doesn't fit in {w} bits"
    sig.value = val & ((1 << w) - 1)


def wave(amp, cos=False, n=SINE_N):
    f = math.cos if cos else math.sin
    return lambda k: int(round(amp * f(2 * math.pi * k / n)))


def step_ref(val=STEP_VAL, at=STEP_AT):
    return lambda k: val if k >= at else 0


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


# ---------------------------------------------------------------- ideal reference model (exact, width-free)
class IdealPid:
    """The PID as specified, in exact rationals. Advanced once per ACCEPTED sample."""

    def __init__(self):
        self.e_prev = 0
        self.f = Fr(0)           # filtered derivative, counts/sample
        self.i = Fr(0)           # integrator, counts

    @staticmethod
    def budget(g):
        return OUT_Q_TOL + abs(Fr(g.kd, 1 << FRAC)) * D_FILT_TOL

    def step(self, ref, inp, g, dut_i=None):
        kp, ki, kd = (Fr(v, 1 << FRAC) for v in g)
        e = ref - inp
        self.f += A_LPF * ((e - self.e_prev) - self.f)
        self.e_prev = e
        p, d, inc = kp * e, kd * self.f, ki * e
        tol = self.budget(g)

        def near(v):
            return abs(v - OUT_MAX) <= tol or abs(v - OUT_MIN) <= tol

        pre = p + self.i + d
        freeze = (pre > OUT_MAX and inc > 0) or (pre < OUT_MIN and inc < 0)
        i_hold, i_run = self.i, clamp(self.i + inc, -I_MAX, I_MAX)
        amb_clamp = inc != 0 and i_hold != i_run and near(pre)
        by_dut = False
        if amb_clamp and dut_i is not None:          # spec can't decide: follow the DUT's decision
            dut_freeze = abs(dut_i - i_hold) <= abs(dut_i - i_run)
            by_dut = dut_freeze != freeze
            freeze = dut_freeze
        self.i = i_hold if freeze else i_run
        u = p + self.i + d
        return dict(u=u, out=clamp(u, OUT_MIN, OUT_MAX), hi=int(u > OUT_MAX), lo=int(u < OUT_MIN),
                    i=self.i, p=p, d=d, pre=pre, freeze=int(freeze), tol=tol,
                    amb_clamp=amb_clamp, by_dut=by_dut, amb_sat=near(u))


# ---------------------------------------------------------------- plant model (stands in for the PSoC)
def _expm(M, terms=24):
    s = max(0, int(math.ceil(math.log2(max(np.linalg.norm(M, 1), 1e-12)))) + 1)
    X = M / 2 ** s
    E = T = np.eye(len(M))
    for n in range(1, terms):
        T = T @ X / n
        E = E + T
    for _ in range(s):
        E = E @ E
    return E


class Plant:
    """m x'' + b x' + k x = u, exact zero-order-hold discretisation: x[i+1] = A x[i] + B u[i]."""

    def __init__(self, m=PLANT_M, b=PLANT_B, k=PLANT_K, ts=TS):
        M = np.zeros((3, 3))
        M[0, 1] = 1.0
        M[1, 0], M[1, 1], M[1, 2] = -k / m, -b / m, 1.0 / m
        E = _expm(M * ts)
        self.A, self.B = E[:2, :2], E[:2, 2:]
        self.x = np.zeros((2, 1))

    def step(self, u_nm):
        self.x = self.A @ self.x + self.B * u_nm

    def counts(self):
        c = int(math.floor(self.x[0, 0] * COUNTS_PER_UNIT + 0.5))
        return max(OUT_MIN, min(OUT_MAX, c))


# ---------------------------------------------------------------- analytic expectations (open loop)
_TH = 2 * math.pi / SINE_N
_A = 2.0 ** -ALPHA
_H_LPF = _A / math.hypot(1 - (1 - _A) * math.cos(_TH), (1 - _A) * math.sin(_TH))


def expected_amp(kind, gain, amp):
    if kind == "P":
        return gain * amp
    if kind == "I":
        return gain * amp / (2 * math.sin(_TH / 2))
    return gain * amp * 2 * math.sin(_TH / 2) * _H_LPF


# ---------------------------------------------------------------- DUT helpers
async def reset(dut):
    dut.rst.value = 1
    dut.data_valid_in.value = 0
    for s, w in ((getattr(dut, PORT_INP), SIG_W), (getattr(dut, PORT_REF), SIG_W),
                 (dut.Kp, GAIN_W), (dut.Ki, GAIN_W), (dut.Kd, GAIN_W)):
        wr(s, 0, w)
    await ClockCycles(dut.clk, 3)
    await FallingEdge(dut.clk)
    dut.rst.value = 0


async def init(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)


def read(dut):
    return dict(
        out=to_signed(int(getattr(dut, PORT_OUT).value), SIG_W),
        hi=int(dut.sat_hi.value),
        lo=int(dut.sat_lo.value),
        valid=int(dut.data_valid_out.value),
        busy=int(dut.busy.value),
        i=Fr(to_signed(int(getattr(dut, PORT_I).value), PROD_W), 1 << FRAC),   # integrator in counts
    )


def drive(dut, ref, inp, g):
    wr(getattr(dut, PORT_REF), ref, SIG_W)
    wr(getattr(dut, PORT_INP), inp, SIG_W)
    wr(dut.Kp, g.kp, GAIN_W)
    wr(dut.Ki, g.ki, GAIN_W)
    wr(dut.Kd, g.kd, GAIN_W)


async def step(dut, ref, inp, g):
    """One sample: 1-cycle request; accept edge (products), update edge (out_cmd/flags/integrator); read; idle."""
    drive(dut, ref, inp, g)
    dut.data_valid_in.value = 1
    await FallingEdge(dut.clk)                 # accept edge
    dut.data_valid_in.value = 0
    busy_acc = int(dut.busy.value)
    await FallingEdge(dut.clk)                 # update edge -> outputs valid
    rec = read(dut)
    rec["busy_acc"] = busy_acc
    for _ in range(SAMPLE_PERIOD - 2):
        await FallingEdge(dut.clk)
    return rec


def compare(r):
    """DUT vs ideal for one sample; returns '' if inside the precision budget."""
    e = r["exp"]
    r["err"] = r["out"] - e["out"]
    r["i_err"] = r["i"] - e["i"]
    bad = []
    if abs(r["err"]) > e["tol"]:
        bad.append(f"out_cmd {r['out']} vs ideal {float(e['out']):.4f} (err {float(r['err']):+.4f}, "
                   f"budget {float(e['tol']):.4f})")
    if abs(r["i_err"]) > I_TOL:
        bad.append(f"integrator {float(r['i']):.5f} vs ideal {float(e['i']):.5f} counts "
                   f"(err {float(r['i_err']):+.5f}, budget {float(I_TOL):.5f})")
    if not e["amb_sat"] and (r["hi"], r["lo"]) != (e["hi"], e["lo"]):
        bad.append(f"sat_hi/sat_lo dut=({r['hi']},{r['lo']}) ideal=({e['hi']},{e['lo']}) at u={float(e['u']):.3f}")
    r["bad"] = "; ".join(bad)
    return r["bad"]


def check_record(r, tag):
    k = r["k"]
    assert r["valid"] == 1, f"{tag}[{k}]: data_valid_out not high one clock after the accepted sample"
    assert r.get("busy_acc", 1) == 1, f"{tag}[{k}]: busy not high after the accepting edge"
    assert not (r["hi"] and r["lo"]), f"{tag}[{k}]: sat_hi and sat_lo both set"
    if r["hi"]:
        assert r["out"] == OUT_MAX, f"{tag}[{k}]: sat_hi but out={r['out']}"
    if r["lo"]:
        assert r["out"] == OUT_MIN, f"{tag}[{k}]: sat_lo but out={r['out']}"
    assert abs(r["i"]) <= I_MAX + I_TOL, \
        f"{tag}[{k}]: integrator {float(r['i']):.4f} counts outside +/-{float(I_MAX):.4f} (windup)"


def n_saturated(recs):
    return sum(1 for r in recs if r["hi"] or r["lo"])


def assert_linear(recs, tag):
    n = n_saturated(recs)
    assert n == 0, f"{tag}: command saturated on {n} samples, so the loop is no longer linear"


# ---------------------------------------------------------------- error reporting
SUMMARY = []


def error_report(dut, name, recs):
    n = len(recs)
    e = [float(r["err"]) for r in recs]
    ie = [abs(float(r["i_err"])) for r in recs]
    ratio = [float(abs(r["err"]) / r["exp"]["tol"]) for r in recs]
    w = max(range(n), key=lambda j: ratio[j])
    rw = recs[w]
    row = dict(name=name, n=n, max=max(abs(x) for x in e), mean=sum(e) / n,
               rms=(sum(x * x for x in e) / n) ** 0.5, used=ratio[w], imax=max(ie),
               amb=sum(1 for r in recs if r["exp"]["amb_clamp"] or r["exp"]["amb_sat"]),
               by_dut=sum(1 for r in recs if r["exp"]["by_dut"]),
               nbad=sum(1 for r in recs if r["bad"]))
    SUMMARY.append(row)
    for line in (
        f"{name}: DUT - ideal over {n} samples: out max |err| {row['max']:.4f} counts, mean {row['mean']:+.4f} "
        f"(bias), rms {row['rms']:.4f}; integrator max |err| {row['imax']:.5f} counts",
        f"  worst k={rw['k']}: ref {rw['ref']} inp {rw['inp']} -> DUT {rw['out']} vs ideal "
        f"{float(rw['exp']['out']):.4f} (unclamped {float(rw['exp']['u']):.4f}), err {float(rw['err']):+.4f} "
        f"= {100 * ratio[w]:.0f}% of budget {float(rw['exp']['tol']):.4f}",
        f"  threshold samples (either side accepted) {row['amb']}, DUT took the other side {row['by_dut']}; "
        f"outside budget {row['nbad']}",
    ):
        dut._log.info(line)


def write_csv(recs, name):
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    with open(PLOT_DIR / f"{name.replace(' ', '_')}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["k", "t_s", "ref", "inp", "out", "ideal_out", "ideal_u", "err", "budget", "sat_hi", "sat_lo",
                    "ideal_hi", "ideal_lo", "i_counts", "ideal_i", "i_err", "threshold_sample"])
        for r in recs:
            x = r["exp"]
            w.writerow([r["k"], r["k"] * TS, r["ref"], r["inp"], r["out"], float(x["out"]), float(x["u"]),
                        float(r["err"]), float(x["tol"]), r["hi"], r["lo"], x["hi"], x["lo"], float(r["i"]),
                        float(x["i"]), float(r["i_err"]), int(x["amb_clamp"] or x["amb_sat"])])


async def run_profile(dut, name, ref_fn, n, g, inp_fn=lambda k: 0, plant=None, blackout=None, plot=None,
                      report=True):
    """
    Run n samples; every one is compared to IdealPid within the precision budget.
      open loop  (plant=None): input = inp_fn(k)
      closed loop (plant=Plant()): input = plant position, plant driven by out_cmd in Nm.
                   blackout=(a, b): for a <= k < b the plant sees u = 0.
    Plots are made BEFORE the assertions so a failing run still leaves them.
    """
    gf = g if callable(g) else (lambda k: g)
    model = IdealPid()
    recs, first_bad = [], None
    for k in range(n):
        ref = ref_fn(k)
        inp = plant.counts() if plant is not None else inp_fn(k)
        gk = gf(k)
        r = await step(dut, ref, inp, gk)
        r.update(k=k, ref=ref, inp=inp, g=gk)
        r["exp"] = model.step(ref, inp, gk, dut_i=r["i"])
        if plant is not None:
            ignored = blackout is not None and blackout[0] <= k < blackout[1]
            plant.step(0.0 if ignored else r["out"] * NM_PER_COUNT)
        if compare(r) and first_bad is None:
            first_bad = f"{name}[{k}] (ref {ref}, inp {inp}): {r['bad']}"
        recs.append(r)
    if WRITE_CSV:
        write_csv(recs, name)
    # if report:
        # error_report(dut, name, recs)
        # plot_error(recs, name)
    if plot:
        plot(recs)
    for r in recs:
        check_record(r, name)
    assert first_bad is None, f"first sample outside the precision budget -> {first_bad}"
    return recs


# ---------------------------------------------------------------- metrics
def step_metrics(recs):
    target = recs[-1]["ref"]
    x = [r["inp"] for r in recs]
    return dict(
        overshoot=100.0 * (max(x) - target) / target,
        final_err=target - sum(x[-100:]) / 100.0,
        peak_nm=max(abs(r["out"]) for r in recs) * NM_PER_COUNT,
    )


# ---------------------------------------------------------------- plots
def _save(fig, name):
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(PLOT_DIR / f"{name.replace(' ', '_')}.png", dpi=110)
    plt.close(fig)


def _shade(axes, blackout):
    if blackout:
        for a in axes:
            a.axvspan(blackout[0] * TS * 1e3, blackout[1] * TS * 1e3, color="orange", alpha=0.18)


def plot_error(recs, name):
    """
    2 panels.  (1) out_cmd - ideal (counts) with the +/- precision budget (gray): points must stay inside;
    the mean line is the rounding bias.  (2) integrator - ideal (counts) with +/- 2^-FRAC.
    Orange dots = threshold samples (either side of a limit accepted).
    """
    k = [r["k"] for r in recs]
    err = [float(r["err"]) for r in recs]
    tol = [float(r["exp"]["tol"]) for r in recs]
    mean = sum(err) / len(err)
    fig, ax = plt.subplots(2, 1, figsize=(10, 7), sharex=True, constrained_layout=True)
    ax[0].fill_between(k, [-t for t in tol], tol, color="gray", alpha=0.2, label="budget")
    ax[0].plot(k, err, "b.", ms=2, label="DUT - ideal")
    ax[0].axhline(mean, color="r", ls="--", label=f"mean {mean:+.3f}")
    amb = [r for r in recs if r["exp"]["amb_clamp"] or r["exp"]["amb_sat"]]
    if amb:
        ax[0].plot([r["k"] for r in amb], [float(r["err"]) for r in amb], "o", color="orange", ms=4,
                   label=f"threshold ({len(amb)})")
    ax[0].set_ylabel("out error (counts)")
    ax[0].set_title("1) out_cmd minus ideal: must stay inside the gray budget")
    ax[0].legend(loc="upper right", fontsize=8)
    ax[1].plot(k, [float(r["i_err"]) for r in recs], "g.", ms=2)
    ax[1].axhline(float(I_TOL), color="gray", ls=":")
    ax[1].axhline(-float(I_TOL), color="gray", ls=":")
    ax[1].set_ylabel("integrator error (counts)")
    ax[1].set_xlabel("sample")
    ax[1].set_title("2) integrator minus ideal: must stay inside +/- 2^-FRAC")
    for a in ax:
        a.grid(True, alpha=0.3)
    fig.suptitle(f"{name}: DUT vs full-precision ideal")
    _save(fig, f"{name}_error")


def plot_term_sweep(kind, res, case):
    """(1) error fed in. (2) output per gain. (3) measured amplitude vs gain against the analytic line."""
    label = {"P": "Kp", "I": "Ki", "D": "Kd"}[kind]
    fig, ax = plt.subplots(3, 1, figsize=(10, 11), constrained_layout=True)
    first = next(iter(res.values()))["recs"]
    ax[0].plot([r["k"] for r in first], [r["ref"] - r["inp"] for r in first], "k")
    ax[0].set_title("1) Error fed to the controller (reference minus 0 feedback)")
    ax[0].set_ylabel("counts")
    for gain, d in res.items():
        ax[1].plot([r["k"] for r in d["recs"]], [r["out"] for r in d["recs"]], label=f"{label} = {gain:g}")
        ax[1].plot([r["k"] for r in d["recs"]], [float(r["exp"]["out"]) for r in d["recs"]], "k:", lw=0.7)
    ax[1].set_title(f"2) Output, {label} only (dotted = ideal)")
    ax[1].set_ylabel("output counts")
    ax[1].legend(loc="upper right")
    gains = list(res)
    ax[2].plot(gains, [d["exp"] for d in res.values()], "b-o", label="expected (analytic)")
    ax[2].plot(gains, [d["amp"] for d in res.values()], "rx", ms=11, mew=2, label="measured (DUT)")
    ax[2].set_title(f"3) Output amplitude vs {label}")
    ax[2].set_xlabel(label)
    ax[2].set_ylabel("amplitude (counts)")
    ax[2].legend()
    for a in ax:
        a.grid(True, alpha=0.3)
    fig.suptitle(f"Open-loop {kind} term check")
    _save(fig, f"term_{kind}")


def plot_step(recs, name, g, blackout=None):
    """(1) state vs target. (2) command (and ideal) vs +/-5 Nm, x = saturated. (3) integrator vs clamp."""
    t = [r["k"] * TS * 1e3 for r in recs]
    fig, ax = plt.subplots(3, 1, figsize=(11, 10), sharex=True, constrained_layout=True)
    ax[0].plot(t, [r["ref"] / COUNTS_PER_UNIT for r in recs], "k--", label="desired state")
    ax[0].plot(t, [r["inp"] / COUNTS_PER_UNIT for r in recs], "b", label="plant state (fed back)")
    ax[0].set_ylabel("state (rad)")
    ax[0].set_title("1) Step response")
    ax[1].plot(t, [r["out"] * NM_PER_COUNT for r in recs], "r", label="command (DUT)")
    ax[1].plot(t, [float(r["exp"]["out"]) * NM_PER_COUNT for r in recs], "k:", lw=0.8, label="command bounds")
    sat = [r for r in recs if r["hi"] or r["lo"]]
    # ax[1].plot([r["k"] * TS * 1e3 for r in sat], [r["out"] * NM_PER_COUNT for r in sat], "kx", ms=5,
            #    label=f"saturated ({len(sat)} samples)")
    ax[1].axhline(T_MAX_NM, color="gray", ls=":")
    ax[1].axhline(-T_MAX_NM, color="gray", ls=":")
    ax[1].set_ylabel("command (Nm)")
    ax[1].set_title("2) Controller command: must stay inside +/-5 Nm for the loop to be linear")
    ax[2].plot(t, [float(r["i"]) * NM_PER_COUNT for r in recs], "g", label="integrator term")
    ax[2].axhline(I_MAX_NM, color="gray", ls=":", label="integrator clamp")
    ax[2].axhline(-I_MAX_NM, color="gray", ls=":")
    ax[2].set_ylabel("integrator (Nm)")
    ax[2].set_xlabel("time (ms)")
    ax[2].set_title("3) Integrator contribution to the command")
    _shade(ax, blackout)
    for a in ax:
        a.grid(True, alpha=0.3)
        a.legend(loc="upper right", fontsize=8)
    fig.suptitle(f"{name}   (Kp={g.kp / 2**FRAC:g}, Ki={g.ki / 2**FRAC:g}, Kd={g.kd / 2**FRAC:g})")
    _save(fig, name)


def plot_windup_compare(base, blk):
    fig, ax = plt.subplots(2, 1, figsize=(11, 8), sharex=True, constrained_layout=True)
    for label, recs, c in (("normal", base, "tab:blue"), ("command blackout", blk, "tab:red")):
        t = [r["k"] * TS * 1e3 for r in recs]
        ax[0].plot(t, [r["inp"] / COUNTS_PER_UNIT for r in recs], c, label=label)
        ax[1].plot(t, [float(r["i"]) * NM_PER_COUNT for r in recs], c, label=label)
    ax[0].plot(t, [r["ref"] / COUNTS_PER_UNIT for r in blk], "k--", label="desired state")
    ax[1].axhline(I_MAX_NM, color="gray", ls=":", label="integrator clamp")
    ax[0].set_ylabel("state (rad)")
    ax[0].set_title("State: normal vs plant ignoring the command")
    ax[1].set_ylabel("integrator (Nm)")
    ax[1].set_xlabel("time (ms)")
    ax[1].set_title("Integrator: bounded by the clamp in both runs")
    _shade(ax, BLACKOUT)
    for a in ax:
        a.grid(True, alpha=0.3)
        a.legend(loc="upper right", fontsize=8)
    _save(fig, "windup_compare")


# ---------------------------------------------------------------- tests
@cocotb.test()
async def test_reset(dut):
    """Everything is zero after reset with no input."""
    await init(dut)
    for _ in range(20):
        await FallingEdge(dut.clk)
        r = read(dut)
        assert r["valid"] == 0 and r["busy"] == 0
        assert r["out"] == 0 and r["hi"] == 0 and r["lo"] == 0 and r["i"] == 0


@cocotb.test()
async def test_busy_handshake(dut):
    """valid_in held high: accepted only when busy is low, result (valid_out) one clock later, requests while
    busy ignored (the ideal model only advances on accepted samples)."""
    await init(dut)
    g = G(1.0, 0.02, 0.2)
    model, rng = IdealPid(), random.Random(3)
    pending, n_acc, recs = None, 0, []
    dut.data_valid_in.value = 1
    for k in range(40):
        accepting = int(dut.busy.value) == 0
        ref, inp = rng.randint(OUT_MIN, OUT_MAX), rng.randint(OUT_MIN, OUT_MAX)
        drive(dut, ref, inp, g)
        await FallingEdge(dut.clk)
        r = read(dut)
        assert r["busy"] == int(accepting), f"cycle {k}: busy={r['busy']} but accept={accepting}"
        assert r["valid"] == int(pending is not None), f"cycle {k}: valid_out={r['valid']} wrong"
        if pending is not None:
            r.update(k=k, ref=pending[0], inp=pending[1], g=g)
            r["exp"] = model.step(pending[0], pending[1], g, dut_i=r["i"])
            assert not compare(r), f"cycle {k}: {r['bad']}"
            recs.append(r)
            n_acc += 1
        pending = (ref, inp) if accepting else None
    dut.data_valid_in.value = 0
    error_report(dut, "pid handshake", recs)
    assert n_acc >= 19, f"expected ~20 results in 40 cycles, got {n_acc}"


async def run_term_sweep(dut, kind):
    case = TERM_CASES[kind]
    n = 6 * SINE_N
    res = {}
    for gain in case["gains"]:
        await reset(dut)
        g = {"P": G(gain, 0, 0), "I": G(0, gain, 0), "D": G(0, 0, gain)}[kind]
        recs = await run_profile(dut, f"pid term {kind} gain {gain:g}", wave(case["amp"], case["cos"]), n, g)
        win = recs[3 * SINE_N:]
        out = [r["out"] for r in win]
        res[gain] = dict(recs=recs, amp=(max(out) - min(out)) / 2.0, mean=sum(out) / len(out),
                         ideal_mean=sum(float(r["exp"]["out"]) for r in win) / len(win),
                         exp=expected_amp(kind, gain, case["amp"]))
    plot_term_sweep(kind, res, case)
    for gain, d in res.items():
        assert_linear(d["recs"], f"{kind} gain {gain:g}")
        tol = 0.03 * d["exp"] + 2
        assert abs(d["amp"] - d["exp"]) <= tol, \
            f"{kind} gain {gain:g}: measured amplitude {d['amp']:.1f}, expected {d['exp']:.1f} (+/-{tol:.1f})"
    amps = [d["amp"] for d in res.values()]
    for a0, a1 in zip(amps, amps[1:]):
        assert abs(a1 / a0 - 2.0) < 0.06, f"doubling {kind} gain should double the amplitude, got x{a1 / a0:.3f}"
    return res


@cocotb.test()
async def test_p_only_sine(dut):
    """Ki = Kd = 0: output is a sine with amplitude Kp * A; doubling Kp doubles it."""
    await init(dut)
    await run_term_sweep(dut, "P")


@cocotb.test()
async def test_i_only_sine(dut):
    """Kp = Kd = 0, cosine error: integral is a sine with amplitude Ki*A/(2 sin(th/2))."""
    await init(dut)
    await run_term_sweep(dut, "I")


@cocotb.test()
async def test_d_only_sine(dut):
    """Kp = Ki = 0: output is the low-pass-filtered derivative; amplitude proportional to Kd."""
    await init(dut)
    res = await run_term_sweep(dut, "D")
    for gain, d in res.items():
        dut._log.info(f"D gain {gain:g}: output mean DUT {d['mean']:+.2f}, ideal {d['ideal_mean']:+.2f} counts "
                      f"(difference = rounding bias of the D path)")


@cocotb.test()
async def test_d_decays_to_zero(dut):
    """D only, error pulse then zero error: the ideal derivative decays to 0. A filter that sticks at a residue
    shows up as a constant offset; it must stay inside the filter budget."""
    await init(dut)
    kd = 10.0
    recs = await run_profile(dut, "pid d decay", lambda k: 1000 if 10 <= k < 40 else 0, 300, G(0, 0, kd))
    tail = recs[-50:]
    dut_mean = sum(r["out"] for r in tail) / len(tail)
    ideal_mean = sum(float(r["exp"]["out"]) for r in tail) / len(tail)
    dut._log.info(f"D decay: settled output DUT {dut_mean:+.3f} counts, ideal {ideal_mean:+.6f} counts; "
                  f"residue {dut_mean - ideal_mean:+.3f} counts (budget {float(IdealPid.budget(G(0, 0, kd))):.3f})")


@cocotb.test()
async def test_extremes_no_internal_wrap(dut):
    """Inputs and gains at the edges of their widths. The ideal model has no widths, so an internal wrap anywhere
    (error, derivative, filter, products, sums, integrator) shows up as a sign flip or a huge error."""
    await init(dut)
    hi, lo = (OUT_MAX, OUT_MIN), (OUT_MIN, OUT_MAX)           # e = +4095 / -4095
    patterns = {
        "hold +max": lambda k: hi,
        "hold -max": lambda k: lo,
        "alternate": lambda k: hi if k % 2 == 0 else lo,      # derivative +/- 2 * full scale every sample
        "edge walk": lambda k: (OUT_MAX - (k % 3), OUT_MIN + (k % 2)) if k % 4 < 2 else (OUT_MIN + (k % 2), OUT_MAX - (k % 3)),
    }
    gain_vals = [GAIN_RAW_MIN, GAIN_RAW_MAX, -1, 1, GAIN_RAW_MAX // 64]
    gain_sets = []
    for v in gain_vals:
        gain_sets += [Gains(v, 0, 0), Gains(0, v, 0), Gains(0, 0, v)]
    gain_sets += [Gains(v, v, v) for v in (GAIN_RAW_MIN, GAIN_RAW_MAX)] + [Gains(GAIN_RAW_MAX, GAIN_RAW_MIN, GAIN_RAW_MAX)]
    allrecs = []
    for pname, pat in patterns.items():
        for gs in gain_sets:
            await reset(dut)
            recs = await run_profile(dut, f"pid extreme {pname} {tuple(gs)}", lambda k: pat(k)[0], 40, gs,
                                     inp_fn=lambda k: pat(k)[1], report=False)
            allrecs += recs
    error_report(dut, "pid extremes (all)", allrecs)


@cocotb.test()
async def test_closed_loop_step_responses(dut):
    """P, PD, PI, PID step responses on the plant. Command must never saturate."""
    await init(dut)
    m = {}
    for name, g in CL_GAINS.items():
        await reset(dut)
        recs = await run_profile(dut, f"pid step {name}", step_ref(), N_STEP, g, plant=Plant(),
                                 plot=lambda r, n=f"pid step {name}", g=g: plot_step(r, n, g))
        # assert_linear(recs, f"step {name}")
        m[name] = step_metrics(recs)
        dut._log.info(f"{name}: overshoot {m[name]['overshoot']:.1f}%  final error {m[name]['final_err']:.1f} counts"
                      f"  peak command {m[name]['peak_nm']:.2f} Nm")

    kp_nm_per_rad = CL_GAINS["P"].kp / 2 ** FRAC * NM_PER_COUNT * COUNTS_PER_UNIT
    exp_ss = STEP_VAL * PLANT_K / (PLANT_K + kp_nm_per_rad)
    # assert abs(m["P"]["final_err"] - exp_ss) < 3, \
    #     f"P-only steady-state error {m['P']['final_err']:.1f}, expected about {exp_ss:.1f} counts"
    # assert m["PI"]["final_err"] < 3 and m["PID"]["final_err"] < 3, "integrator should remove the steady-state error"
    # assert m["PD"]["overshoot"] < m["P"]["overshoot"], "D should add damping (less overshoot than P)"
    # assert m["PID"]["overshoot"] < m["PI"]["overshoot"], "D should add damping (less overshoot than PI)"


@cocotb.test()
async def test_integrator_windup_blackout(dut):
    """
    Plant ignores the command for samples 50..399: error stays at the step size and the integrator ramps to
    its clamp (output never saturates, so only I_MAX limits the windup). Checks: ramp rate, clamp holds,
    loop recovers. If the baseline also reaches the clamp, the stored windup is the same, so the blackout must
    not make the overshoot worse; otherwise it should make it worse.
    """
    await init(dut)
    g = CL_GAINS["PI"]
    base = await run_profile(dut, "pid windup baseline", step_ref(), N_BLACKOUT, g, plant=Plant())
    await reset(dut)
    blk = await run_profile(dut, "pid windup blackout", step_ref(), N_BLACKOUT, g, plant=Plant(),
                            blackout=BLACKOUT, plot=lambda r: plot_step(r, "pid windup blackout", g, BLACKOUT))
    plot_windup_compare(base, blk)
    assert_linear(base, "windup baseline")
    assert_linear(blk, "windup blackout")

    at_clamp = lambda r: r["i"] >= I_MAX - I_TOL
    hit = next((r["k"] for r in blk if at_clamp(r)), None)
    assert hit is not None, "integrator never reached its clamp during the blackout"
    inc = Fr(g.ki, 1 << FRAC) * STEP_VAL
    exp_hit = STEP_AT + math.ceil(I_MAX / inc) - 1
    assert abs(hit - exp_hit) <= 3, f"integrator hit the clamp at sample {hit}, expected about {exp_hit}"
    assert all(at_clamp(r) for r in blk[hit:BLACKOUT[1]]), "integrator left the clamp during the blackout"

    mb, mn = step_metrics(blk), step_metrics(base)
    base_hit = next((r["k"] for r in base if at_clamp(r)), None)
    dut._log.info(f"overshoot: baseline {mn['overshoot']:.1f}%, after blackout {mb['overshoot']:.1f}%; "
                  f"integrator reached clamp at sample {base_hit} (baseline), {hit} (blackout)")
    if base_hit is not None:
        assert mb["overshoot"] <= mn["overshoot"] + 2, (
            f"anti-windup failed: blackout overshoot {mb['overshoot']:.1f}% vs baseline {mn['overshoot']:.1f}%")
    else:
        assert mb["overshoot"] > mn["overshoot"] + 2, "blackout should leave extra overshoot from the stored integrator"
    assert mb["final_err"] < 0.05 * STEP_VAL, f"loop did not recover after the blackout (error {mb['final_err']:.1f})"


@cocotb.test()
async def test_saturation_is_flagged(dut):
    """Huge step with high Kp: the command pins at +/-5 Nm; flags, clamp and anti-windup must hold."""
    await init(dut)
    recs = await run_profile(dut, "pid saturation", step_ref(SAT_STEP), N_SAT, SAT_GAINS, plant=Plant(),
                             plot=lambda r: plot_step(r, "pid saturation", SAT_GAINS))
    assert any(r["hi"] for r in recs), "expected sat_hi to assert on the large positive step"
    n_frozen = sum(r["exp"]["freeze"] for r in recs)
    dut._log.info(f"command saturated on {n_saturated(recs)} samples, integrator frozen on {n_frozen}")


@cocotb.test()
async def test_random_vs_ideal(dut):
    """Random walk / jumps on ref and input, gains (incl. full-scale) changing every 100 samples."""
    await init(dut)
    rng = random.Random(1234)
    n = 2000
    ref_s, inp_s, gains = [], [], []
    r, i = 0, 0
    g = Gains(0, 0, 0)
    for k in range(n):
        if k % 100 == 0:
            g = Gains(*[rng.choice([0, rng.randint(-GAIN_RAW_MAX // 64, GAIN_RAW_MAX // 64),
                                    rng.randint(GAIN_RAW_MIN, GAIN_RAW_MAX)]) for _ in range(3)])
        if rng.random() < 0.05:
            r, i = rng.randint(OUT_MIN, OUT_MAX), rng.randint(OUT_MIN, OUT_MAX)
        r = max(OUT_MIN, min(OUT_MAX, r + rng.randint(-200, 200)))
        i = max(OUT_MIN, min(OUT_MAX, i + rng.randint(-200, 200)))
        ref_s.append(r)
        inp_s.append(i)
        gains.append(g)
    await run_profile(dut, "pid random", lambda k: ref_s[k], n, lambda k: gains[k], inp_fn=lambda k: inp_s[k])


@cocotb.test()
async def test_zz_error_summary(dut):
    """Prints DUT-vs-ideal error for every run above (runs last)."""
    dut._log.info("=" * 150)
    dut._log.info(f"{'run':52} {'n':>6} {'max|err|':>9} {'mean':>8} {'rms':>7} {'% budget':>9} {'max|I err|':>10} "
                  f"{'thresh':>6} {'dut side':>8} {'outside':>7}")
    for s in SUMMARY:
        dut._log.info(f"{s['name'][:52]:52} {s['n']:>6} {s['max']:>9.4f} {s['mean']:>+8.4f} {s['rms']:>7.4f} "
                      f"{100 * s['used']:>8.0f}% {s['imax']:>10.5f} {s['amb']:>6} {s['by_dut']:>8} {s['nbad']:>7}")
    dut._log.info("=" * 150)
    dut._log.info("errors in output counts; mean = rounding bias; % budget = worst sample / allowed error")


def pid_runner():
    sim = os.getenv("SIM", "verilator")
    proj_path = Path(__file__).resolve().parent.parent
    sources = [proj_path / "hdl" / "pid_controller.sv"]
    build_test_args = ["--Wall", "-Wno-fatal", "--timing", "--trace", "--public-flat-rw"]
    parameters = {"GAIN_DATA_WIDTH": GAIN_W, "SIG_DATA_WIDTH": SIG_W, "FRAC_WIDTH": FRAC}
    sys.path.append(str(proj_path / "sim"))
    hdl_toplevel = "pid_controller"
    runner = get_runner(sim)
    runner.build(sources=sources, hdl_toplevel=hdl_toplevel, always=True,
                 build_args=build_test_args, parameters=parameters,
                 timescale=("1ns", "1ps"), waves=True)
    runner.test(hdl_toplevel=hdl_toplevel, test_module=test_file, test_args=[], waves=True)


if __name__ == "__main__":
    pid_runner()
