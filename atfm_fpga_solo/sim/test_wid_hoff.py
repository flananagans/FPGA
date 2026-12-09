"""
cocotb testbench for widrow_hoff_coeff_gen (hdl/widrow_hoff_v2.sv): Widrow-Hoff / LMS harmonic estimator.

What it shows
    - h = 1..10, one at a time: index h-1 of an/bn grows to the test-vector amplitude, the other 9 stay at 0
        phase 0  (d = A sin(h theta))  ->  an[h-1] = A,  bn[h-1] = 0
        phase 90 (d = A cos(h theta))  ->  an[h-1] = 0,  bn[h-1] = A
    - sum of two sinusoids at different harmonics: only those two indices end non-zero, each at its own A, phi
    - phase sweep: (an, bn) = (A cos phi, A sin phi) for any phi, remodulated output matches the input
    - every update bit-exact against an integer model, exactly every DECIM = 12 control samples

Convention (same as the RTL)
    y[n] = sum_i an[i] sin((i+1) theta[n]) + bn[i] cos((i+1) theta[n])           index i <-> harmonic i+1
    an[i] += mu e sin((i+1) theta),  bn[i] += mu e cos((i+1) theta)              every DECIM samples
    amplitude = sqrt(an^2 + bn^2),  phase = atan2(bn, an)

Closed loop, one control sample every CLKS_PER_SAMPLE clocks (compressed time):
    TB drives sin/cos((i+1) theta) Q1.15, e = d - y (Q1.15, saturated), 1-clock data_valid_in
    TB remodulates y from the DUT's current an_out / bn_out (the block outside the DUT)

Run:  cd sim && python test_wid_hoff.py         SIM=verilator (default) or icarus, WAVES=1 for a dump
      WH_T_END=0.3                              seconds per run (0.3 s = 6 time constants at mu = 0.01)
"""
import math
import os
import re
import sys
from collections import namedtuple
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge, Timer
from cocotb.utils import get_sim_time

try:
    from cocotb_tools.runner import get_runner        # cocotb >= 2.0
except ImportError:
    from cocotb.runner import get_runner              # cocotb 1.8 / 1.9

# ---------------------------------------------------------------- DUT parameters
MAX_HARMONIC = 10
DATA_WIDTH = 16                    # err, sin, cos, an/bn: Q1.15
DATA_FRAC = DATA_WIDTH - 1
MU_FRAC = 20                       # mu, leakage: F = 20
W_WIDTH = 32                       # weights: Q1.31
W_FRAC = 31
DECIM = 12                         # update every 12 control samples (48 kHz -> 4 kHz)
CLK_NS = 10
CLKS_PER_SAMPLE = 16               # compressed time (real: 100 MHz / 48 kHz = 2083.3)
LEARNING_RATE_PERIOD = DECIM * CLKS_PER_SAMPLE    # 192: what the counter-based RTL must be built with

MASK = (1 << DATA_WIDTH) - 1
OUT_MAX, OUT_MIN = (1 << DATA_FRAC) - 1, -(1 << DATA_FRAC)
LSB = 2.0 ** -DATA_FRAC
HALF = 1 << (DATA_FRAC - 1)
U_SH = MU_FRAC + 2 * DATA_FRAC - W_FRAC            # 19
L_SH = MU_FRAC                                     # 20
O_SH = W_FRAC - DATA_FRAC                          # 16
W_MAX, W_MIN = (1 << (W_WIDTH - 1)) - 1, -(1 << (W_WIDTH - 1))
assert min(U_SH, L_SH, O_SH) > 0, "all shifts must be > 0"

# ---------------------------------------------------------------- test configuration
FS = 48_000.0                      # control loop rate [Hz]
F_SHAFT = 20.0                     # shaft speed [Hz] -> harmonic 10 at 200 Hz, 20 updates per cycle
ANGLE_BITS = 18                    # binary angle word
HARMONICS = list(range(1, MAX_HARMONIC + 1))       # index i <-> harmonic i+1, same as the RTL
H = len(HARMONICS)
TEST_H = 2                         # harmonic used for the phase sweep
AMP = 0.8                          # single-tone amplitude (fraction of full scale)
MU = 0.01                          # time constant 2/mu = 200 updates = 50 ms
NOISE = 0.01
N_RUN = int(float(os.getenv("WH_T_END", "0.3")) * FS)
TOL = 0.02
SEED = 1

Tone = namedtuple("Tone", "h amp phase")           # d += amp * sin(h theta + phase deg)
EACH_PHASES = (0.0, 90.0)                          # 0: an[h-1] -> A;  90: bn[h-1] -> A
TWO_TONES = [                                      # amplitudes sum <= 0.9 so d fits Q1.15
    (Tone(1, 0.5, 0.0), Tone(2, 0.3, 0.0)),
    (Tone(2, 0.5, 30.0), Tone(7, 0.3, -120.0)),
    (Tone(3, 0.4, 90.0), Tone(4, 0.4, -45.0)),     # adjacent harmonics
    (Tone(5, 0.45, 150.0), Tone(10, 0.45, -90.0)),
]

PROJ = Path(__file__).resolve().parent.parent
RTL = PROJ / "hdl" / "widrow_hoff.sv"
PLOT_DIR = Path(__file__).resolve().parent / "plots" / "wid_hoff_12_02"
test_file = os.path.basename(__file__).replace(".py", "")
_RTL_TEXT = RTL.read_text() if RTL.exists() else ""
USES_COUNTER = bool(re.search(r"parameter\s+int\s+LEARNING_RATE_PERIOD\b", _RTL_TEXT))
HAS_DECIM = bool(re.search(r"parameter\s+int\s+DECIM\b", _RTL_TEXT))

SUMMARY = []
MON = {"events": []}


# ---------------------------------------------------------------- fixed point
def to_fix(x, frac=DATA_FRAC, width=DATA_WIDTH):
    lo, hi = -(1 << (width - 1)), (1 << (width - 1)) - 1
    return np.clip(np.round(np.asarray(x, dtype=float) * 2.0 ** frac), lo, hi).astype(np.int64)


def to_raw(x, frac=MU_FRAC):
    v = round(x * 2 ** frac)
    assert OUT_MIN <= v <= OUT_MAX, f"{x} does not fit a {DATA_WIDTH}-bit port with F = {frac}"
    return v


def pack(vals, w=DATA_WIDTH):
    word = 0
    for i, v in enumerate(vals):
        word |= (int(v) & ((1 << w) - 1)) << (i * w)
    return word


def unpack(word, n=H, w=DATA_WIDTH):
    out = np.empty(n, dtype=np.int64)
    for i in range(n):
        v = (word >> (i * w)) & ((1 << w) - 1)
        out[i] = v - (1 << w) if v >> (w - 1) else v
    return out


def read_uint(sig):
    v = sig.value
    return v.to_unsigned() if hasattr(v, "to_unsigned") else v.integer      # cocotb 2.x / 1.x


def rnd_shift(x, sh):
    return (x + (1 << (sh - 1))) >> sh              # Python >> on ints is arithmetic, like >>>


# ---------------------------------------------------------------- bit-exact model
class WidrowHoffModel:
    """Integer mirror of the RTL datapath: w - rnd(leak*w) + rnd(mu*e*ref), clamped to Q1.31."""

    def __init__(self):
        self.a, self.b = [0] * H, [0] * H

    def update(self, mu, leak, err, sin, cos):
        for i in range(H):
            a = self.a[i] - rnd_shift(leak * self.a[i], L_SH) + rnd_shift(mu * err * int(sin[i]), U_SH)  # a <-> sin
            b = self.b[i] - rnd_shift(leak * self.b[i], L_SH) + rnd_shift(mu * err * int(cos[i]), U_SH)  # b <-> cos
            self.a[i], self.b[i] = min(max(a, W_MIN), W_MAX), min(max(b, W_MIN), W_MAX)

    def outputs(self):
        f = lambda w: min(max(rnd_shift(w, O_SH), OUT_MIN), OUT_MAX)
        return np.array([f(w) for w in self.a], dtype=np.int64), np.array([f(w) for w in self.b], dtype=np.int64)


class UpdateChecker:
    """Model next to the DUT. The latched sample is the one on the bus when data_valid_out rose (offset 0,
    data_valid_in-driven RTL) or the one before (offset 1, counter that fires late in a sample). Both are
    tried until only one keeps matching."""

    def __init__(self, mu, leak, err, sin_q, cos_q):
        self.mu, self.leak, self.err, self.s, self.c = mu, leak, err, sin_q, cos_q
        self.cands = {0: WidrowHoffModel(), 1: WidrowHoffModel()}
        self.recs = []

    def check(self, j, an, bn):
        m0 = j // CLKS_PER_SAMPLE
        preds = {}
        for off, mdl in self.cands.items():
            m = m0 - off
            if m < 0:
                continue
            mdl.update(self.mu, self.leak, int(self.err[m]), self.s[:, m], self.c[:, m])
            preds[off] = (m, *mdl.outputs())
        alive = {o: p for o, p in preds.items() if np.array_equal(p[1], an) and np.array_equal(p[2], bn)}
        if alive:
            self.cands = {o: self.cands[o] for o in alive}
        pick = alive or preds
        m, ea, eb = pick[min(pick)]
        diff = int(max(np.abs(ea - an).max(), np.abs(eb - bn).max()))
        self.recs.append(dict(u=len(self.recs), j=j, m=m, an=an, bn=bn, exp_an=ea, exp_bn=eb, diff=diff,
                              bad=not alive))


# ---------------------------------------------------------------- DUT access
def drive(dut, err, sin_word, cos_word, ang=0, valid=1):
    dut.resid_pos_err.value = int(err) & MASK
    dut.sin_arr_in.value = sin_word
    dut.cos_arr_in.value = cos_word
    dut.angle.value = int(ang) & MASK
    dut.data_valid_in.value = valid


def read(dut):
    return dict(valid=int(dut.data_valid_out.value),
                an=unpack(read_uint(dut.an_out)), bn=unpack(read_uint(dut.bn_out)))


async def monitor(dut):
    """Timestamp + outputs of every data_valid_out pulse, and its width in clocks."""
    while True:
        await RisingEdge(dut.data_valid_out)
        t = get_sim_time("ns")
        await ReadOnly()
        ev = dict(t=t, an=unpack(read_uint(dut.an_out)), bn=unpack(read_uint(dut.bn_out)))
        MON["events"].append(ev)
        await FallingEdge(dut.data_valid_out)
        ev["w"] = round((get_sim_time("ns") - t) / CLK_NS)


async def reset(dut):
    dut.rst.value = 1
    drive(dut, 0, 0, 0, 0, valid=0)
    dut.mu.value = 0
    dut.leakage.value = 0
    for _ in range(4):
        await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)                       # drive on falling edges -> no races with posedge logic
    dut.rst.value = 0


async def init(dut):
    cocotb.start_soon(Clock(dut.clk, CLK_NS, "ns").start())
    MON["events"] = []
    cocotb.start_soon(monitor(dut))
    await reset(dut)


# ---------------------------------------------------------------- runs
async def run_samples(dut, name, n, sin_q, cos_q, err_fn, mu_raw, leak_raw, ang=None, report=True):
    """Reset, then n control samples. err_fn(k, an, bn) -> e[k] (int) sees the DUT's current outputs."""
    await reset(dut)
    dut.mu.value = mu_raw & MASK
    dut.leakage.value = leak_raw & MASK
    sin_w = [pack(sin_q[:, k]) for k in range(n)]
    cos_w = [pack(cos_q[:, k]) for k in range(n)]
    eq = np.zeros(n, dtype=np.int64)
    an_h, bn_h = np.zeros((n, H), dtype=np.int64), np.zeros((n, H), dtype=np.int64)
    chk = UpdateChecker(mu_raw, leak_raw, eq, sin_q, cos_q)
    events = MON["events"]
    events.clear()
    t0 = get_sim_time("ns")
    st = dict(done=0, a=np.zeros(H, dtype=np.int64), b=np.zeros(H, dtype=np.int64), held_bad=0)

    def drain():
        while st["done"] < len(events):
            ev = events[st["done"]]
            st["done"] += 1
            chk.check(round((ev["t"] - t0 - CLK_NS / 2) / CLK_NS), ev["an"], ev["bn"])
            st["a"], st["b"] = ev["an"], ev["bn"]

    for k in range(n):
        drain()
        if k == 5 * DECIM and len(events) < 3:
            raise AssertionError(
                f"{name}: {len(events)} data_valid_out pulses in the first {k} control samples, expected ~5. "
                f"Updates are not every {DECIM} samples. RTL with LEARNING_RATE_PERIOD must be built with "
                f"{LEARNING_RATE_PERIOD} (= DECIM * CLKS_PER_SAMPLE), not the 25000 default: at 16 clocks per "
                f"sample that is one update per 1562 samples. Better: count data_valid_in in the RTL.")
        r = read(dut)
        if not (np.array_equal(r["an"], st["a"]) and np.array_equal(r["bn"], st["b"])):
            st["held_bad"] += 1                      # outputs moved without a data_valid_out pulse
        an_h[k], bn_h[k] = r["an"], r["bn"]
        eq[k] = err_fn(k, r["an"], r["bn"])
        drive(dut, int(eq[k]), sin_w[k], cos_w[k], 0 if ang is None else int(ang[k]))
        await Timer(CLK_NS, "ns")
        dut.data_valid_in.value = 0
        await Timer((CLKS_PER_SAMPLE - 1) * CLK_NS, "ns")
    drain()
    out = dict(name=name, n=n, recs=chk.recs, eq=eq, an=an_h, bn=bn_h, held_bad=st["held_bad"],
               widths=[ev["w"] for ev in events if "w" in ev])
    if report:
        error_report(dut, name, out)
    return out


def angle_words(n):
    inc = round(F_SHAFT / FS * 2 ** ANGLE_BITS)
    return (inc * np.arange(n, dtype=np.int64)) % 2 ** ANGLE_BITS, inc * FS / 2 ** ANGLE_BITS


def harmonic_angle(angle, h):
    """h*theta as a binary angle: (h * angle_word) mod 2^ANGLE_BITS."""
    return 2 * np.pi * ((h * angle) % 2 ** ANGLE_BITS) / 2 ** ANGLE_BITS


async def run_profile(dut, name, tones, n=None, mu=MU, noise=NOISE, seed=SEED, plot=None):
    """Closed loop: d = sum A sin(h theta + phi) + noise, y = an sin + bn cos from the DUT, e = d - y."""
    n = N_RUN if n is None else n
    assert sum(t.amp for t in tones) + 4 * noise < 1.0, f"{name}: test vector would clip Q1.15"
    angle, f_eff = angle_words(n)
    th = np.array([harmonic_angle(angle, h) for h in HARMONICS])           # (H, n)
    sin_q, cos_q = to_fix(np.sin(th)), to_fix(np.cos(th))
    d_clean = np.zeros(n)
    a_t, b_t = np.zeros(H), np.zeros(H)
    for t in tones:
        k, phi = HARMONICS.index(t.h), math.radians(t.phase)
        d_clean += t.amp * np.sin(th[k] + phi)
        a_t[k], b_t[k] = t.amp * math.cos(phi), t.amp * math.sin(phi)
    d = d_clean + noise * np.random.default_rng(seed).standard_normal(n)
    d_q = to_fix(d)
    y, e = np.zeros(n), np.zeros(n)

    def err_fn(k, an, bn):                            # remodulator: Q1.15, rounded; e saturated
        y_i = (int(an @ sin_q[:, k]) + int(bn @ cos_q[:, k]) + HALF) >> DATA_FRAC
        e_i = min(max(int(d_q[k]) - y_i, OUT_MIN), OUT_MAX)
        y[k], e[k] = y_i * LSB, e_i * LSB
        return e_i

    out = await run_samples(dut, name, n, sin_q, cos_q, err_fn, to_raw(mu), 0,
                            ang=angle >> max(ANGLE_BITS - DATA_WIDTH, 0), report=False)
    exc = [HARMONICS.index(t.h) for t in tones]
    r = dict(name=name, t=np.arange(n) / FS, d=d, d_clean=d_clean, y=y, e=e, a=out["an"] * LSB,
             b=out["bn"] * LSB, a_t=a_t, b_t=b_t, exc=exc, k=exc[0], tones=tones, phase=tones[0].phase,
             mu=mu, noise=noise, f_eff=f_eff, out=out)
    r["metrics"], r["ok"] = checks(r)
    if plot:
        plot(r)                                       # before the asserts, so a failure still leaves a picture
    error_report(dut, name, out, r)
    log_run(dut, r)
    return r


# ---------------------------------------------------------------- analysis
def final_coefs(r):
    n0 = int(0.8 * len(r["t"]))                       # mean over the final 20 % of the run
    return r["a"][n0:].mean(0), r["b"][n0:].mean(0)


def wrap180(x):
    return (x + 180.0) % 360.0 - 180.0


def rolling_rms(x, win):
    return np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))


def checks(r, tol=TOL):
    """Excited indices at their targets, every other index ~0, remodulated output matches the input."""
    a_f, b_f = final_coefs(r)
    out = {}
    for k in r["exc"]:
        out[f"an[{k}] (h={HARMONICS[k]}) - target"] = (float(a_f[k] - r["a_t"][k]), tol)
        out[f"bn[{k}] (h={HARMONICS[k]}) - target"] = (float(b_f[k] - r["b_t"][k]), tol)
    others = [i for i in range(H) if i not in r["exc"]]
    oth = np.hypot(a_f[others], b_f[others])
    j = others[int(np.argmax(oth))]
    out[f"largest other index: [{j}] (h={HARMONICS[j]})"] = (float(oth.max()), tol)
    per = 3 * int(round(FS / r["f_eff"]))                         # last 3 shaft revolutions
    recon = r["y"][-per:] - r["d_clean"][-per:]
    out["remodulated - input, rms"] = (float(np.sqrt(np.mean(recon ** 2))), 0.05 * max(t.amp for t in r["tones"]))
    return out, all(abs(v) <= lim for v, lim in out.values())


def settle_time_ms(r, tol=TOL):
    """Last time any excited (an, bn) pair is more than tol * A from its target."""
    last = 0
    for k in r["exc"]:
        amp = math.hypot(r["a_t"][k], r["b_t"][k])
        err = np.hypot(r["a"][:, k] - r["a_t"][k], r["b"][:, k] - r["b_t"][k])
        bad = np.where(err > tol * amp)[0]
        if len(bad):
            if bad[-1] == len(err) - 1:
                return math.inf
            last = max(last, bad[-1] + 1)
    return last / FS * 1e3


def log_run(dut, r):
    a_f, b_f = final_coefs(r)
    for k in r["exc"]:
        t = r["tones"][r["exc"].index(k)]
        dut._log.info(f"{r['name']}: index {k} (h={HARMONICS[k]}): an {a_f[k]:+.4f} (target {r['a_t'][k]:+.4f}), "
                      f"bn {b_f[k]:+.4f} (target {r['b_t'][k]:+.4f}) -> A {math.hypot(a_f[k], b_f[k]):.4f} "
                      f"(applied {t.amp}), phase {math.degrees(math.atan2(b_f[k], a_f[k])):+.1f} deg "
                      f"(applied {wrap180(t.phase):+.1f})")
    for name, (v, lim) in r["metrics"].items():
        if abs(v) > lim:
            dut._log.error(f"{r['name']} [FAIL] {name}: {v:+.4f} (limit {lim:.4f})")
    others = [i for i in range(H) if i not in r["exc"]]
    dut._log.info(f"{r['name']}: other 9 indices max |coef| {np.hypot(a_f[others], b_f[others]).max():.4f}, "
                  f"settled after {settle_time_ms(r):.0f} ms -> {'PASS' if r['ok'] else 'FAIL'}")


def error_report(dut, name, out, r=None):
    """Bit-exactness and update timing of one run; added to SUMMARY, then asserted."""
    recs = out["recs"]
    bad = [x for x in recs if x["bad"]]
    gaps = sorted(set((np.diff([x["j"] for x in recs]) / CLKS_PER_SAMPLE).tolist()))
    widths = sorted(set(out["widths"]))
    s = dict(name=name, n=len(recs), nbad=len(bad), maxlsb=max((x["diff"] for x in recs), default=0),
             gaps=gaps, held=out["held_bad"], ok=None)
    if r is not None:
        a_f, b_f = final_coefs(r)
        others = [i for i in range(H) if i not in r["exc"]]
        s.update(exc=max(math.hypot(a_f[k] - r["a_t"][k], b_f[k] - r["b_t"][k]) for k in r["exc"]),
                 other=float(np.hypot(a_f[others], b_f[others]).max()),
                 recon=r["metrics"]["remodulated - input, rms"][0], settle=settle_time_ms(r), ok=r["ok"])
    SUMMARY.append(s)
    dut._log.info(f"{name}: {len(recs)} updates, {len(bad)} not bit-exact, spacing {gaps} samples, "
                  f"pulse width {widths} clk")
    for x in bad[:3]:
        dut._log.error(f"{name}: update #{x['u']} (sample {x['m']}): RTL an={x['an'].tolist()} bn={x['bn'].tolist()}"
                       f" | model an={x['exp_an'].tolist()} bn={x['exp_bn'].tolist()}")
    assert not bad, f"{name}: {len(bad)} updates differ from the bit-exact model (first #{bad[0]['u']})"
    assert gaps in ([], [DECIM]), f"{name}: updates {gaps} samples apart, expected {DECIM}"
    assert widths in ([], [1]), f"{name}: data_valid_out pulse widths {widths}, expected 1 clock"
    assert out["held_bad"] == 0, f"{name}: an/bn changed without data_valid_out"
    assert len(recs) >= out["n"] // DECIM - 2, f"{name}: only {len(recs)} updates in {out['n']} samples"


# ---------------------------------------------------------------- plots
def _save(fig, name):
    import matplotlib.pyplot as plt
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(PLOT_DIR / f"wh_{re.sub(r'[^0-9A-Za-z]+', '_', name).strip('_')}.png", dpi=110)
    plt.close(fig)


def describe(r):
    d = " + ".join(f"{t.amp:g} sin({t.h} theta {t.phase:+g} deg)" for t in r["tones"])
    return f"Widrow-Hoff RTL, {r['name']}: d = {d}, mu = {r['mu']:g}, update every {DECIM} samples"


def plot_run(r):
    """All 10 indices of an, bn and sqrt(an^2+bn^2) vs time: excited in colour, the rest grey."""
    import matplotlib.pyplot as plt
    t_ms = r["t"] * 1e3
    amp = np.hypot(r["a"], r["b"])
    fig, ((ax1, ax2), (ax3, ax4), (ax5, ax6)) = plt.subplots(3, 2, figsize=(14, 12), constrained_layout=True)
    for i in range(H):                                            # grey first so the excited traces are on top
        if i not in r["exc"]:
            lab = "other indices" if i == min(set(range(H)) - set(r["exc"])) else None
            for ax, v in ((ax1, r["a"]), (ax2, r["b"]), (ax3, amp)):
                ax.plot(t_ms, v[:, i], color="0.75", lw=0.8, label=lab)
    for i in r["exc"]:
        c, lab = f"C{i}", f"index {i} (h={HARMONICS[i]})"
        ax1.plot(t_ms, r["a"][:, i], color=c, lw=1.5, label=lab)
        ax1.axhline(r["a_t"][i], color=c, ls="--", lw=1)
        ax2.plot(t_ms, r["b"][:, i], color=c, lw=1.5, label=lab)
        ax2.axhline(r["b_t"][i], color=c, ls="--", lw=1)
        ax3.plot(t_ms, amp[:, i], color=c, lw=1.5, label=lab)
        ax3.axhline(math.hypot(r["a_t"][i], r["b_t"][i]), color=c, ls="--", lw=1)
    ax1.set_title("1) an_out[i] (sin coefficients); dashed = A cos(phi)", fontsize=10)
    ax2.set_title("2) bn_out[i] (cos coefficients); dashed = A sin(phi)", fontsize=10)
    ax3.set_title("3) sqrt(an^2 + bn^2) per index; dashed = applied amplitude", fontsize=10)
    for ax in (ax1, ax2, ax3):
        ax.set_xlabel("time (ms)")
        ax.set_ylabel("fraction of full scale")
        ax.legend(fontsize=8, loc="center right")

    w = 3 * int(round(FS / r["f_eff"]))
    sl = slice(len(t_ms) - w, None)
    ax4.plot(t_ms[sl], r["d"][sl], color="0.6", lw=1.5, label="input test vector")
    ax4.plot(t_ms[sl], r["y"][sl], "r", lw=1, label="remodulated: sum an sin + bn cos")
    ax4.set_title("4) Last 3 revolutions: remodulated output recreates the input", fontsize=10)
    ax4.set_xlabel("time (ms)")
    ax4.set_ylabel("signal")
    ax4.legend(fontsize=8, loc="upper right")

    win = int(round(FS / r["f_eff"]))
    ax5.plot(t_ms[win:-win], rolling_rms(r["e"], win)[win:-win], "k")
    ax5.set_ylim(bottom=0)
    ax5.axhline(r["noise"], color="gray", ls=":", label="input noise floor")
    ax5.set_title("5) Error (input - remodulated), rms over one revolution", fontsize=10)
    ax5.set_xlabel("time (ms)")
    ax5.set_ylabel("error rms")
    ax5.legend(fontsize=8)

    a_f, b_f = final_coefs(r)
    fin = np.hypot(a_f, b_f)
    ax6.bar([f"{i}\n(h={h})" for i, h in enumerate(HARMONICS)], fin,
            color=[f"C{i}" if i in r["exc"] else "0.7" for i in range(H)])
    ax6.plot(range(H), np.hypot(r["a_t"], r["b_t"]), "k_", ms=25, mew=2, label="applied amplitude")
    for i, v in enumerate(fin):
        ax6.text(i, v + 0.01, f"{v:.3f}", ha="center", fontsize=7)
    ax6.set_title("6) Final amplitude per index: only the excited ones are non-zero", fontsize=10)
    ax6.set_xlabel("index")
    ax6.set_ylabel("sqrt(an^2 + bn^2)")
    ax6.legend(fontsize=8)
    for ax in (ax1, ax2, ax3, ax4, ax5, ax6):
        ax.grid(True, alpha=0.3)
    fig.suptitle(describe(r), fontsize=10)
    _save(fig, r["name"])


def plot_each_harmonic(runs, phase):
    """2 x 5 grid, one panel per excited harmonic: an[k], bn[k] in colour, |coef| of the other 9 in grey."""
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 5, figsize=(20, 8), sharex=True, sharey=True, constrained_layout=True)
    for ax, r in zip(axs.flat, runs):
        k, t_ms = r["k"], r["t"] * 1e3
        amp = np.hypot(r["a"], r["b"])
        for i in range(H):
            if i != k:
                ax.plot(t_ms, amp[:, i], color="0.75", lw=0.8)
        ax.plot(t_ms, r["a"][:, k], "C0", lw=1.5, label=f"an[{k}]")
        ax.plot(t_ms, r["b"][:, k], "C1", lw=1.5, label=f"bn[{k}]")
        ax.axhline(r["a_t"][k], color="C0", ls="--", lw=1)
        ax.axhline(r["b_t"][k], color="C1", ls="--", lw=1)
        ax.set_title(f"input at h = {HARMONICS[k]}  ->  index {k}", fontsize=10)
        ax.legend(fontsize=8, loc="center right")
        ax.grid(True, alpha=0.3)
    for ax in axs[1]:
        ax.set_xlabel("time (ms)")
    for ax in axs[:, 0]:
        ax.set_ylabel("coefficient")
    fig.suptitle(f"One harmonic at a time, d = {AMP} sin(h theta {phase:+g} deg): an/bn at index h-1 go to "
                 f"(A cos phi, A sin phi) (dashed); grey = |coef| of the other 9 indices, stays ~0")
    _save(fig, f"each harmonic {'sine' if phase == 0 else 'cosine' if phase == 90 else f'phase {phase:g}'}")


def plot_harmonic_matrix(runs, tag, ylabel):
    """Final sqrt(an^2 + bn^2): one row per run, one column per index."""
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm
    M = np.array([np.hypot(*final_coefs(r)) for r in runs])
    fig, ax = plt.subplots(figsize=(10, 1.2 + 0.65 * len(runs)), constrained_layout=True)
    im = ax.imshow(np.clip(M, 1e-4, 1), norm=LogNorm(1e-4, 1), cmap="viridis", aspect="auto")
    for i in range(M.shape[0]):
        for j in range(H):
            ax.text(j, i, f"{M[i, j]:.3f}" if M[i, j] >= 1e-3 else "<1e-3", ha="center", va="center",
                    fontsize=7, color="w" if M[i, j] < 0.1 else "k")
    ax.set_xticks(range(H), [f"{j}\n(h={h})" for j, h in enumerate(HARMONICS)])
    ax.set_yticks(range(len(runs)), [" + ".join(f"h{t.h}" for t in r["tones"]) for r in runs])
    ax.set_xlabel("coefficient index")
    ax.set_ylabel(ylabel)
    fig.colorbar(im, ax=ax, label="final sqrt(an^2 + bn^2)")
    ax.set_title(f"{tag}: only the excited indices may be non-zero")
    _save(fig, f"matrix {tag}")


def plot_phase_sweep(runs):
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6), constrained_layout=True)
    ang = np.linspace(0, 2 * np.pi, 400)
    ax1.plot(AMP * np.cos(ang), AMP * np.sin(ang), color="0.7", ls="--", label=f"circle of radius A = {AMP}")
    est = []
    for i, r in enumerate(runs):
        k, p = r["k"], r["phase"]
        ax1.plot(r["a"][::DECIM, k], r["b"][::DECIM, k], color=f"C{i}", lw=1)
        ax1.plot(r["a_t"][k], r["b_t"][k], "x", color=f"C{i}", ms=10, mew=2)
        ax1.annotate(f"{p:g} deg", (r["a_t"][k], r["b_t"][k]), textcoords="offset points", xytext=(6, 6),
                     color=f"C{i}")
        a_f, b_f = final_coefs(r)
        est.append((p, math.degrees(math.atan2(b_f[k], a_f[k])), math.hypot(a_f[k], b_f[k])))
    ax1.set_aspect("equal")
    ax1.set_xlabel(f"an[{runs[0]['k']}] (sin coef)")
    ax1.set_ylabel(f"bn[{runs[0]['k']}] (cos coef)")
    ax1.set_title("1) (an, bn) path for six input phases; x = (A cos(phi), A sin(phi))", fontsize=10)
    ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.3)
    xs = [wrap180(p) for p, _, _ in est]
    ax2.plot([-180, 180], [-180, 180], color="0.7", ls="--", label="ideal")
    ax2.plot(xs, [ph for _, ph, _ in est], "ro", label="estimated phase")
    for x, (_, ph, m) in zip(xs, est):
        ax2.annotate(f"A={m:.3f}", (x, ph), textcoords="offset points", xytext=(6, -12), fontsize=8)
    ax2.set_xlabel("applied phase (deg)")
    ax2.set_ylabel("estimated phase atan2(bn, an) (deg)")
    ax2.set_title("2) Estimated vs applied phase (final amplitude next to each point)", fontsize=10)
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3)
    fig.suptitle(f"Phase sweep at h = {TEST_H}: every phase lands on the same circle, at the angle +phi")
    _save(fig, "phase sweep")
    return est


# ---------------------------------------------------------------- tests
@cocotb.test()
async def test_reset(dut):
    """Everything is zero after reset, and data_valid_out stays low with no input samples."""
    await init(dut)
    for _ in range(20):
        await FallingEdge(dut.clk)
        r = read(dut)
        assert r["valid"] == 0, "data_valid_out high after reset"
        assert not r["an"].any() and not r["bn"].any(), f"outputs not zero: an={r['an']} bn={r['bn']}"


@cocotb.test()
async def test_update_every_decim_samples(dut):
    """data_valid_out is a 1-clock pulse exactly every DECIM control samples, an/bn only change on it, and every
    update is bit-exact (random full-range e / sin / cos, open loop)."""
    await init(dut)
    rng = np.random.default_rng(3)
    n = 30 * DECIM
    s, c = rng.integers(OUT_MIN, OUT_MAX + 1, (H, n)), rng.integers(OUT_MIN, OUT_MAX + 1, (H, n))
    err = rng.integers(OUT_MIN, OUT_MAX + 1, n)
    out = await run_samples(dut, "update rate", n, s, c, lambda k, a, b: int(err[k]), to_raw(MU), 0)
    dut._log.info(f"{len(out['recs'])} updates, one every {DECIM} samples = {FS / DECIM:g} Hz at FS = {FS:g} Hz")
    if USES_COUNTER:
        dut._log.warning(f"RTL uses LEARNING_RATE_PERIOD (built with {LEARNING_RATE_PERIOD} = DECIM * "
                         f"CLKS_PER_SAMPLE): this spacing is forced by the TB, not derived from data_valid_in")


@cocotb.test()
async def test_sign_quadrants(dut):
    """One update for every sign of e, sin and cos at one index: an moves by mu*e*sin and bn by mu*e*cos with the
    right sign, nothing else moves. An unsigned packed-array element select fails here."""
    await init(dut)
    k = HARMONICS.index(TEST_H)
    n = 2 * DECIM
    exp = MU * 0.25 * 2 ** DATA_FRAC                              # mu * 0.5 * 0.5 in output LSB
    for se in (1, -1):
        for ss in (1, -1):
            for sc in (1, -1):
                s, c = np.zeros((H, n), dtype=np.int64), np.zeros((H, n), dtype=np.int64)
                s[k], c[k] = ss * HALF, sc * HALF
                out = await run_samples(dut, f"sign e{se:+d} sin{ss:+d} cos{sc:+d}", n, s, c,
                                        lambda kk, a, b, se=se: se * HALF, to_raw(MU), 0)
                first = out["recs"][0]
                assert abs(first["an"][k] - se * ss * exp) <= 1, f"an = {first['an'][k]}, expected {se * ss * exp:.0f}"
                assert abs(first["bn"][k] - se * sc * exp) <= 1, f"bn = {first['bn'][k]}, expected {se * sc * exp:.0f}"
                others = [i for i in range(H) if i != k]
                assert not first["an"][others].any() and not first["bn"][others].any(), "other indices moved"


@cocotb.test()
async def test_each_harmonic_alone(dut):
    """h = 1..10 one at a time, d = A sin(h theta + phi): index h-1 grows to (A cos phi, A sin phi), i.e.
    an[h-1] -> A for phi = 0 and bn[h-1] -> A for phi = 90; the other 9 indices end at 0."""
    await init(dut)
    allruns = []
    for phase in EACH_PHASES:
        runs = []
        for h in HARMONICS:
            runs.append(await run_profile(dut, f"h{h} alone {'sine' if phase == 0 else 'cosine' if phase == 90 else f'phase {phase:g}'}", [Tone(h, AMP, phase)], plot=plot_run))
        plot_each_harmonic(runs, phase)
        plot_harmonic_matrix(runs, f"one harmonic at a time, phase {phase:g}", "excited harmonic")
        allruns += runs
    bad = [r["name"] for r in allruns if not r["ok"]]
    assert not bad, f"did not converge to the applied harmonic: {bad}"


@cocotb.test()
async def test_two_harmonics(dut):
    """d = sum of two sinusoids at different harmonics: only those two indices end non-zero, each with its own
    amplitude and phase, and the remodulated sum recreates the input."""
    await init(dut)
    runs = []
    for tones in TWO_TONES:
        name = "two tones " + " + ".join(f"h{t.h}" for t in tones)
        runs.append(await run_profile(dut, name, list(tones), plot=plot_run))
    plot_harmonic_matrix(runs, "two harmonics at once", "excited harmonics")
    bad = [r["name"] for r in runs if not r["ok"]]
    assert not bad, f"did not converge to the applied harmonics: {bad}"


###################################################################

# ---- amp * (sin + cos) tests
SC_AMP_ONE = 0.5                                   # peak amp*sqrt(2) = 0.71 of full scale
SC_AMP_TWO = 0.3                                   # two at once: peak <= 2 * 0.3 * sqrt(2) = 0.85 (fits Q1.15)
SC_ONE = (1, 2, 3, 5, 7, 10)                       # not exhaustive; use HARMONICS for all ten
SC_PAIRS = [(1, 2), (3, 4), (2, 7), (5, 10)]       # includes an adjacent pair and the extremes


def sin_plus_cos(h, amp):
    """amp*(sin(h theta) + cos(h theta)) = amp*sqrt(2)*sin(h theta + 45 deg)  ->  an = bn = amp."""
    return Tone(h, amp * math.sqrt(2), 45.0)


async def run_sin_plus_cos(dut, harmonics, amp):
    """Closed-loop run with d = sum_h amp*(sin(h theta) + cos(h theta)) + noise."""
    tones = [sin_plus_cos(h, amp) for h in harmonics]
    r = await run_profile(dut, "sin+cos " + " + ".join(f"h{h}" for h in harmonics), tones)
    angle, _ = angle_words(len(r["t"]))
    literal = sum(amp * (np.sin(harmonic_angle(angle, h)) + np.cos(harmonic_angle(angle, h))) for h in harmonics)
    assert np.max(np.abs(r["d_clean"] - literal)) < 1e-9, "test vector is not amp*(sin + cos)"
    return r


def check_sin_plus_cos(dut, runs, amp):
    """an and bn at every excited index within TOL of amp; other indices / reconstruction via checks()."""
    bad = []
    for r in runs:
        a_f, b_f = final_coefs(r)
        for k in r["exc"]:
            A, ph = math.hypot(a_f[k], b_f[k]), math.degrees(math.atan2(b_f[k], a_f[k]))
            dut._log.info(f"{r['name']}: index {k} (h={HARMONICS[k]}): an {a_f[k]:+.4f}, bn {b_f[k]:+.4f} "
                          f"(both expect {amp:g}) -> A {A:.4f} (expect {amp * math.sqrt(2):.4f}), "
                          f"phase {ph:+.1f} deg (expect +45)")
            if max(abs(a_f[k] - amp), abs(b_f[k] - amp)) > TOL:
                bad.append(f"{r['name']} index {k}")
        if not r["ok"]:
            bad.append(r["name"])
    assert not bad, f"amp*(sin + cos) not recovered: {sorted(set(bad))}"

def plot_summary(runs, tag, title, example=None):
    """One figure per group of runs:
    1) an (solid) / bn (dashed) at the excited indices vs time    2) largest |coef| at the other indices vs time
    3) final an_out[i] per run           4) final bn_out[i] per run       (excited cells boxed)
    5) input vs remodulated, one example run                       6) error rms over one revolution (linear)"""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    labels = [" + ".join(f"h{t.h}" for t in r["tones"]) for r in runs]
    fig = plt.figure(figsize=(16, 14), constrained_layout=True)
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1.15, 1])
    ax1, ax2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    ax3, ax4 = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    ax5, ax6 = fig.add_subplot(gs[2, 0]), fig.add_subplot(gs[2, 1])
    t_end = runs[0]["t"][-1] * 1e3

    # 1, 2, 6: time traces, one colour per run
    targets = set()
    for i, r in enumerate(runs):
        c, t_ms = f"C{i % 10}", r["t"] * 1e3
        for k in r["exc"]:
            ax1.plot(t_ms, r["a"][:, k], color=c, lw=1.2)
            ax1.plot(t_ms, r["b"][:, k], color=c, lw=1.2, ls="--")
            targets |= {round(float(r["a_t"][k]), 6), round(float(r["b_t"][k]), 6)}
        others = [j for j in range(H) if j not in r["exc"]]
        ax2.plot(t_ms, np.hypot(r["a"][:, others], r["b"][:, others]).max(1), color=c, lw=1, label=labels[i])
        win = int(round(FS / r["f_eff"]))
        ax6.plot(t_ms[win:-win], rolling_rms(r["e"], win)[win:-win], color=c, lw=1)
    for v in targets:
        ax1.axhline(v, color="k", ls=":", lw=1.2)
    for ax in (ax1, ax2):
        ax.axvspan(0.8 * t_end, t_end, color="0.92", zorder=0)
    ax1.legend(handles=[Line2D([], [], color="k", label="an[i] (sin coef)"),
                        Line2D([], [], color="k", ls="--", label="bn[i] (cos coef)"),
                        Line2D([], [], color="k", ls=":", label="target")], fontsize=8, loc="lower right")
    ax1.set_title("1) Excited indices: an and bn grow to their targets (colour = run, grey = check window)",
                  fontsize=10)
    ax1.set_xlabel("time (ms)")
    ax1.set_ylabel("coefficient")
    ax2.axhline(TOL, color="r", ls=":", lw=1.2, label=f"limit {TOL}")
    ax2.set_ylim(bottom=0)
    ax2.set_title("2) Non-excited indices: largest sqrt(an^2 + bn^2) -> 0", fontsize=10)
    ax2.set_xlabel("time (ms)")
    ax2.set_ylabel("max |coef| over the other indices")
    ax2.legend(fontsize=7, ncol=2, loc="upper right")

    # 3, 4: final coefficients per index
    A_f = np.array([final_coefs(r)[0] for r in runs])
    B_f = np.array([final_coefs(r)[1] for r in runs])
    vmax = 1.25 * max(max(np.abs(r["a_t"]).max(), np.abs(r["b_t"]).max()) for r in runs)
    for ax, M, nm in ((ax3, A_f, "an_out"), (ax4, B_f, "bn_out")):
        im = ax.imshow(M, cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto")
        for i, r in enumerate(runs):
            for j in range(H):
                v = M[i, j]
                ax.text(j, i, f"{v:+.3f}" if abs(v) >= 5e-4 else "0", ha="center", va="center", fontsize=7,
                        color="w" if abs(v) > 0.6 * vmax else "k")
            for k in r["exc"]:
                ax.add_patch(plt.Rectangle((k - 0.5, i - 0.5), 1, 1, fill=False, ec="k", lw=1.5))
        ax.set_xticks(range(H), [f"{j}\n(h={h})" for j, h in enumerate(HARMONICS)], fontsize=7)
        ax.set_yticks(range(len(runs)), labels, fontsize=8)
        ax.set_xlabel("coefficient index")
        ax.set_ylabel("input harmonics")
        ax.set_title(f"{'3' if nm == 'an_out' else '4'}) final {nm}[i] (mean of last 20 %); boxed = excited",
                     fontsize=10)
    fig.colorbar(im, ax=[ax3, ax4], shrink=0.8, label="coefficient")

    # 5: one example reconstruction
    ex_i = len(runs) // 2 if example is None else example
    ex = runs[ex_i]
    t_ms = ex["t"] * 1e3
    sl = slice(len(t_ms) - 3 * int(round(FS / ex["f_eff"])), None)
    ax5.plot(t_ms[sl], ex["d"][sl], color="0.6", lw=1.5, label="input test vector")
    ax5.plot(t_ms[sl], ex["y"][sl], "r", lw=1, label="remodulated: sum an sin + bn cos")
    ax5.set_title(f"5) Example {labels[ex_i]}: last 3 revolutions, remodulated output recreates the input",
                  fontsize=10)
    ax5.set_xlabel("time (ms)")
    ax5.set_ylabel("signal")
    ax5.legend(fontsize=8, loc="upper right")

    ax6.axhline(NOISE, color="k", ls=":", lw=1.2, label=f"input noise floor ({NOISE:g})")
    ax6.set_ylim(bottom=0)
    ax6.set_title("6) Error rms over one revolution (linear): decays to the noise floor", fontsize=10)
    ax6.set_xlabel("time (ms)")
    ax6.set_ylabel("error rms")
    ax6.legend(fontsize=8)
    for ax in (ax1, ax2, ax5, ax6):
        ax.grid(True, alpha=0.3)
    fig.suptitle(title, fontsize=11)
    _save(fig, tag)


@cocotb.test()
async def test_sin_plus_cos_one_harmonic(dut):
    """d = amp*(sin(h theta) + cos(h theta)), one harmonic at a time: an[h-1] and bn[h-1] both grow to amp
    (amplitude amp*sqrt(2), phase 45 deg); the other 9 indices end at 0."""
    await init(dut)
    runs = []
    for h in SC_ONE:
        runs.append(await run_sin_plus_cos(dut, [h], SC_AMP_ONE))
    plot_summary(runs, "sin plus cos one harmonic",
                 f"One harmonic at a time: d = {SC_AMP_ONE:g} (sin(h theta) + cos(h theta)) -> "
                 f"an[h-1] = bn[h-1] = {SC_AMP_ONE:g}, all other indices 0")
    check_sin_plus_cos(dut, runs, SC_AMP_ONE)


@cocotb.test()
async def test_sin_plus_cos_two_harmonics(dut):
    """d = amp*(sin + cos) at two harmonics at once: only those two indices end non-zero, an = bn = amp at both."""
    await init(dut)
    runs = []
    for pair in SC_PAIRS:
        runs.append(await run_sin_plus_cos(dut, list(pair), SC_AMP_TWO))
    plot_summary(runs, "sin plus cos two harmonics",
                 f"Two harmonics at once: d = {SC_AMP_TWO:g} (sin(h1 theta) + cos(h1 theta) + sin(h2 theta) + "
                 f"cos(h2 theta)) -> an = bn = {SC_AMP_TWO:g} at both indices, all others 0")
    check_sin_plus_cos(dut, runs, SC_AMP_TWO)
    

@cocotb.test()
async def test_phase_sweep(dut):
    """Phase-shifted inputs at one harmonic: (an, bn) settles on the circle of radius A at angle +phi, and the
    remodulated output matches the input every time."""
    await init(dut)
    runs = []
    for p in (0, 60, 120, 180, 240, 300):
        runs.append(await run_profile(dut, f"phase {p} deg", [Tone(TEST_H, AMP, float(p))]))
    est = plot_phase_sweep(runs)
    for r, (p, ph, m) in zip(runs, est):
        assert r["ok"], f"{r['name']}: did not converge"
        assert abs(wrap180(ph - p)) < 2.0, f"phase {p}: estimate {ph:.2f} deg"
        assert abs(m - AMP) < TOL, f"phase {p}: amplitude {m:.4f}"


@cocotb.test()
async def test_zz_error_summary(dut):
    """Prints bit-exactness, update spacing and convergence for every run above (runs last)."""
    hdr = (f"{'run':28} {'upd':>5} {'bit err':>7} {'spacing':>7} {'excited err':>11} {'max other':>9} "
           f"{'recon':>7} {'settle':>8} {'result':>6}")
    dut._log.info("=" * len(hdr))
    dut._log.info(f"RTL {RTL.name}: update tick from "
                  f"{'LEARNING_RATE_PERIOD counter (forced by TB)' if USES_COUNTER else 'data_valid_in count'}")
    dut._log.info(hdr)
    for s in SUMMARY:
        sp = ",".join(f"{g:g}" for g in s["gaps"]) or "-"
        if s["ok"] is None:
            conv = f"{'-':>11} {'-':>9} {'-':>7} {'-':>8} {'-':>6}"
        else:
            conv = (f"{s['exc']:>11.4f} {s['other']:>9.4f} {s['recon']:>7.4f} {s['settle']:>6.0f}ms "
                    f"{'PASS' if s['ok'] else 'FAIL':>6}")
        dut._log.info(f"{s['name'][:28]:28} {s['n']:>5} {s['nbad']:>7} {sp:>7} {conv}")
    dut._log.info("=" * len(hdr))
    dut._log.info(f"excited err = worst |(an, bn) - target| over excited indices, max other = largest final "
                  f"|coef| at a non-excited index (both limit {TOL}); recon = rms(remodulated - input)")


def wh_runner():
    sim = os.getenv("SIM", "verilator")
    waves = os.getenv("WAVES", "0") == "1"
    if not RTL.exists():
        raise FileNotFoundError(f"{RTL} not found")
    sources = [RTL]
    build_test_args = []
    if sim == "verilator":
        build_test_args = ["--Wall", "-Wno-fatal", "--timing", "--public-flat-rw"]
        if waves:
            build_test_args.append("--trace")
    parameters = {"MAX_HARMONIC": MAX_HARMONIC, "DATA_WIDTH": DATA_WIDTH, "MU_FRAC": MU_FRAC,
                  "W_WIDTH": W_WIDTH, "W_FRAC": W_FRAC}
    if USES_COUNTER:
        parameters["LEARNING_RATE_PERIOD"] = LEARNING_RATE_PERIOD     # 12 samples of compressed time
    elif HAS_DECIM:
        parameters["DECIM"] = DECIM
    else:
        raise RuntimeError(f"{RTL.name} has neither LEARNING_RATE_PERIOD nor DECIM")
    print(f"building {RTL.name} ({'counter' if USES_COUNTER else 'data_valid_in'} update tick) with {parameters}")
    sys.path.append(str(PROJ / "sim"))
    hdl_toplevel = "widrow_hoff_coeff_gen"
    runner = get_runner(sim)
    runner.build(sources=sources, hdl_toplevel=hdl_toplevel, always=True,
                 build_args=build_test_args, parameters=parameters,
                 timescale=("1ns", "1ps"), waves=waves)
    runner.test(hdl_toplevel=hdl_toplevel, test_module=test_file, test_args=[], waves=waves)


if __name__ == "__main__":
    wh_runner()
