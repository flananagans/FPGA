"""
cocotb testbench + plots for widrow_hoff_coeff_gen (Widrow-Hoff / LMS harmonic estimator).

Convention (matches the RTL):
    y[n] = sum_h  a_h sin(h theta[n]) + b_h cos(h theta[n])       an_out = a (sin), bn_out = b (cos)
    a_h += mu e sin(h theta) - leak a_h        b_h += mu e cos(h theta) - leak b_h
    test vector d = A sin(h theta + phi)   ->   a = A cos(phi),  b = A sin(phi)
    amplitude = sqrt(a^2 + b^2),  phase = atan2(b, a)
Signals are normalised by the largest harmonic amplitude, so |a|, |b| <= 1 (Q1.15 at the ports).

Closed loop, one control sample every CLKS_PER_SAMPLE clocks (compressed time):
    TB  drives sin/cos((i+1) theta) in Q1.15, e = d - y (Q1.15, saturated) and a 1-clock data_valid_in
    TB  remodulates y from the DUT's current an_out / bn_out (the block that sits outside the DUT)
    DUT updates all coefficients on every DECIM-th control sample (48 kHz / 12 = 4 kHz)
Checks:
    - every update is bit-exact against an integer model of the datapath
    - updates are exactly DECIM control samples apart
    - excited pair -> (A cos phi, A sin phi), other pairs ~ 0, remodulated output matches the input
    - phase sweep, every harmonic in turn, leakage bias

Run:  cd sim && python test_widrow_hoff.py          (SIM=icarus default; SIM=verilator also works)
      WH_T_END=0.4 python test_widrow_hoff.py       shorter runs
      WH_RTL=path/to/file.sv                        different RTL file
"""
import copy
import math
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer
from cocotb.utils import get_sim_time

import csv
import random
import sys
from collections import namedtuple
from fractions import Fraction as Fr


test_file = os.path.basename(__file__).replace(".py", "")

# ---------------- DUT parameters (passed to the build by wh_runner) ----------------
MAX_HARMONIC = 10
DATA_WIDTH = 16
DATA_FRAC = DATA_WIDTH - 1
MU_FRAC = 20
W_WIDTH = 32                      # Q1.31 weights
W_FRAC = 31
DECIM = 12                        # update every 12 control samples
MASK = (1 << DATA_WIDTH) - 1

# ---------------- test configuration ----------------
FS = 48_000.0                     # control loop rate [Hz]
F_SHAFT = 20.0                    # shaft speed [Hz]
ANGLE_BITS = 18                   # binary angle word width
HARMONICS = list(range(1, MAX_HARMONIC + 1))   # [i] = harmonic i+1, same as the RTL
TEST_H = 3
AMP = 0.8                         # relative to the largest harmonic (1.0 = full scale)
PHASE_DEG = 60.0
MU = 0.01
LEAKAGE = 0.02                     # leakage biases the amplitude low; tested separately
NOISE = 0.01
T_END = float(os.getenv("WH_T_END", "0.6"))
SEED = 1
CLK_NS = 10
CLKS_PER_SAMPLE = 16              # compressed (real: 100 MHz / 48 kHz = 2083.3); must exceed update latency
HERE = Path(__file__).resolve().parent
PLOT_DIR = HERE / "plots"
RTL = Path(os.getenv("WH_RTL", HERE.parent / "hdl" / "widrow_hoff_coeff_gen.sv"))


# ---------------- fixed-point helpers ----------------
def to_fix(x, frac, width=DATA_WIDTH):
    """Round to signed fixed point with `frac` fractional bits and saturate to `width` bits."""
    lo, hi = -(1 << (width - 1)), (1 << (width - 1)) - 1
    return np.clip(np.round(np.asarray(x, dtype=float) * 2.0 ** frac), lo, hi).astype(np.int64)


def pack(vals, w=DATA_WIDTH):
    word = 0
    for i, v in enumerate(vals):
        word |= (int(v) & ((1 << w) - 1)) << (i * w)
    return word


def unpack(word, n=MAX_HARMONIC, w=DATA_WIDTH):
    out = np.empty(n, dtype=np.int64)
    for i in range(n):
        v = (word >> (i * w)) & ((1 << w) - 1)
        out[i] = v - (1 << w) if v >> (w - 1) else v
    return out


def read_uint(sig):
    v = sig.value
    return v.to_unsigned() if hasattr(v, "to_unsigned") else v.integer   # cocotb 2.x / 1.x


class WidrowHoffModel:
    """Integer mirror of the RTL datapath (Python >> on ints is arithmetic, like >>>)."""
    U_SH = MU_FRAC + 2 * DATA_FRAC - W_FRAC        # 19
    L_SH = MU_FRAC                                 # 20
    O_SH = W_FRAC - DATA_FRAC                      # 16
    W_MAX = (1 << (W_WIDTH - 1)) - 1               # same expressions as the RTL
    W_MIN = -(1 << (W_WIDTH - 1))
    O_MAX = (1 << DATA_FRAC) - 1
    O_MIN = -(1 << DATA_FRAC)

    def __init__(self, n=MAX_HARMONIC):
        assert min(self.U_SH, self.L_SH, self.O_SH) > 0, "all shifts must be > 0"
        self.a, self.b = [0] * n, [0] * n

    @staticmethod
    def _rnd(x, sh):
        return (x + (1 << (sh - 1))) >> sh

    def update(self, mu, leak, err, sin, cos):
        for i in range(len(self.a)):
            a, b = self.a[i], self.b[i]
            a = a - self._rnd(leak * a, self.L_SH) + self._rnd(mu * err * int(sin[i]), self.U_SH)  # a <-> sin
            b = b - self._rnd(leak * b, self.L_SH) + self._rnd(mu * err * int(cos[i]), self.U_SH)  # b <-> cos
            self.a[i] = min(max(a, self.W_MIN), self.W_MAX)
            self.b[i] = min(max(b, self.W_MIN), self.W_MAX)

    def outputs(self):
        f = lambda w: min(max(self._rnd(w, self.O_SH), self.O_MIN), self.O_MAX)
        return (np.array([f(w) for w in self.a], dtype=np.int64),
                np.array([f(w) for w in self.b], dtype=np.int64))


# ---------------- analysis ----------------
def estimates(r):
    a, b = r["a"][:, r["k"]], r["b"][:, r["k"]]
    return np.hypot(a, b), np.degrees(np.arctan2(b, a))


def wrap180(x):
    return (x + 180.0) % 360.0 - 180.0


def settle_time_ms(r, tol=0.02):
    err = np.hypot(r["a"][:, r["k"]] - r["a_t"], r["b"][:, r["k"]] - r["b_t"])
    bad = np.where(err > tol * r["amp"])[0]
    return (bad[-1] + 1) / FS * 1e3 if len(bad) else 0.0


def checks(r):
    """Pass/fail on the final 20 % of the run."""
    n0 = int(0.8 * len(r["t"]))
    k = r["k"]
    a_f, b_f = r["a"][n0:].mean(0), r["b"][n0:].mean(0)
    others = [i for i in range(len(HARMONICS)) if i != k]
    per = int(FS / r["f_eff"]) * 3                                  # last 3 shaft periods
    recon = r["y"][-per:] - r["d_clean"][-per:]
    out = {
        "a error": (a_f[k] - r["a_t"], 0.02),
        "b error": (b_f[k] - r["b_t"], 0.02),
        "other harmonics, max |coef|": (max(np.hypot(a_f[others], b_f[others])), 0.02),
        "remodulated vs input, rms": (float(np.sqrt(np.mean(recon ** 2))), 0.05 * r["amp"]),
    }
    ok = all(abs(v) <= tol for v, tol in out.values())
    return out, ok


# ---------------- plots ----------------
def plot_main(r, save=True, name="widrow_hoff.png"):
    import matplotlib.pyplot as plt
    t_ms = r["t"] * 1e3
    k = r["k"]
    a, b = r["a"][:, k], r["b"][:, k]
    amp_est, ph_est = estimates(r)
    fig = plt.figure(figsize=(13, 12), constrained_layout=True)
    gs = fig.add_gridspec(3, 2)
    ax1, ax2, ax3, ax4, ax5 = (fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 0]),
                               fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[2, :]))

    ax1.plot(t_ms, a, label=f"a{r['test_h']}  (sin coef, an_out)")
    ax1.plot(t_ms, b, label=f"b{r['test_h']}  (cos coef, bn_out)")
    ax1.axhline(r["a_t"], color="C0", ls="--", lw=1, label="a target = A cos(phi)")
    ax1.axhline(r["b_t"], color="C1", ls="--", lw=1, label="b target = A sin(phi)")
    ax1.set_title(f"1) a, b of harmonic {r['test_h']} settle to the targets (dashed)", fontsize=10)
    ax1.set_xlabel("time (ms)")
    ax1.set_ylabel("coefficient (fraction of full scale)")
    ax1.legend(fontsize=8, loc="center right")

    ax2.plot(t_ms, amp_est, "C2", label="amplitude")
    ax2.axhline(r["amp"], color="C2", ls="--", lw=1)
    ax2.set_ylabel("amplitude", color="C2")
    ax2.set_xlabel("time (ms)")
    tw = ax2.twinx()
    ph_plot = np.where(amp_est > 0.1 * r["amp"], ph_est, np.nan)      # phase meaningless while a, b ~ 0
    tw.plot(t_ms, ph_plot, "C3", label="phase")
    tw.axhline(wrap180(r["phase"]), color="C3", ls="--", lw=1)
    tw.set_ylabel("phase = atan2(b, a) (deg)", color="C3")
    ax2.set_title("2) Same coefficients as amplitude and phase (dashed = applied)", fontsize=10)

    w = int(3 * FS / r["f_eff"])
    sl = slice(len(t_ms) - w, None)
    ax3.plot(t_ms[sl], r["d"][sl], color="0.6", lw=1.5, label="input test vector")
    ax3.plot(t_ms[sl], r["y"][sl], "r", lw=1, label="remodulated: a sin + b cos")
    ax3.set_title("3) Last 3 revolutions: remodulated output matches the input", fontsize=10)
    ax3.set_xlabel("time (ms)")
    ax3.set_ylabel("signal (fraction of full scale)")
    ax3.legend(fontsize=8, loc="upper right")

    win = int(FS / r["f_eff"])
    rms = np.sqrt(np.convolve(r["e"] ** 2, np.ones(win) / win, mode="same"))
    ax4.semilogy(t_ms[win:-win], rms[win:-win], "k")
    if r["noise"] > 0:
        ax4.axhline(r["noise"], color="gray", ls=":", label="input noise floor")
        ax4.legend(fontsize=8)
    ax4.set_title("4) Error (input - remodulated), rolling rms: decays to noise floor", fontsize=10)
    ax4.set_xlabel("time (ms)")
    ax4.set_ylabel("error rms")

    n0 = int(0.8 * len(r["t"]))
    mags = np.hypot(r["a"][n0:].mean(0), r["b"][n0:].mean(0))
    cols = ["C2" if h == r["test_h"] else "0.7" for h in HARMONICS]
    ax5.bar([str(h) for h in HARMONICS], mags, color=cols)
    ax5.axhline(r["amp"], color="C2", ls="--", lw=1, label="applied amplitude")
    ax5.set_title("5) Final amplitude per harmonic: only the excited one should be non-zero", fontsize=10)
    ax5.set_xlabel("harmonic")
    ax5.set_ylabel("sqrt(a^2 + b^2)")
    ax5.legend(fontsize=8)
    for ax in (ax1, ax2, ax3, ax4, ax5):
        ax.grid(True, alpha=0.3)
    fig.suptitle(f"Widrow-Hoff RTL: input = {r['amp']} * sin({r['test_h']}*theta + {r['phase']:g} deg), "
                 f"mu = {r['mu']}, leakage = {r['leakage']}, update every {DECIM} samples "
                 f"({FS / DECIM / 1e3:g} kHz)")
    if save:
        PLOT_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(PLOT_DIR / name, dpi=110)
    plt.close(fig)


def plot_phase_sweep(runs, save=True):
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6), constrained_layout=True)
    amp = runs[0]["amp"]
    ang = np.linspace(0, 2 * math.pi, 400)
    ax1.plot(amp * np.cos(ang), amp * np.sin(ang), color="0.7", ls="--", label=f"circle of radius A = {amp}")
    est = []
    for i, r in enumerate(runs):
        k, p = r["k"], r["phase"]
        ax1.plot(r["a"][::DECIM, k], r["b"][::DECIM, k], color=f"C{i}", lw=1)
        ax1.plot(r["a_t"], r["b_t"], "x", color=f"C{i}", ms=10, mew=2)
        ax1.annotate(f"{p:g} deg", (r["a_t"], r["b_t"]), textcoords="offset points", xytext=(6, 6), color=f"C{i}")
        n0 = int(0.8 * len(r["t"]))
        a_f, b_f = r["a"][n0:, k].mean(), r["b"][n0:, k].mean()
        est.append((p, math.degrees(math.atan2(b_f, a_f)), math.hypot(a_f, b_f)))
    ax1.set_aspect("equal")
    ax1.set_xlabel("a (sin coef)")
    ax1.set_ylabel("b (cos coef)")
    ax1.set_title("1) RTL (a, b) path for six input phases; x = target (A cos(phi), A sin(phi))", fontsize=10)
    ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.3)
    xs = [wrap180(p) for p, _, _ in est]
    ax2.plot([-180, 180], [-180, 180], color="0.7", ls="--", label="ideal")
    ax2.plot(xs, [ph for _, ph, _ in est], "ro", label="estimated phase")
    for x, (_, ph, m) in zip(xs, est):
        ax2.annotate(f"A={m:.3f}", (x, ph), textcoords="offset points", xytext=(6, -12), fontsize=8)
    ax2.set_xlabel("applied phase (deg)")
    ax2.set_ylabel("estimated phase (deg)")
    ax2.set_title("2) Estimated vs applied phase (final amplitude next to each point)", fontsize=10)
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3)
    fig.suptitle("Widrow-Hoff RTL phase sweep: every phase lands on the same circle, at the angle +phi")
    if save:
        PLOT_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(PLOT_DIR / "widrow_hoff_phase_sweep.png", dpi=110)
    plt.close(fig)
    return est


# ---------------- DUT driving ----------------
async def monitor_updates(dut, events):
    """Record (time, an_out, bn_out) for every data_valid_out pulse."""
    while True:
        await RisingEdge(dut.data_valid_out)
        await FallingEdge(dut.clk)                       # outputs are stable mid-cycle
        events.append((get_sim_time("ns"), read_uint(dut.an_out), read_uint(dut.bn_out)))


def setup(dut):
    cocotb.start_soon(Clock(dut.clk, CLK_NS, "ns").start())
    events = []
    cocotb.start_soon(monitor_updates(dut, events))
    return events


async def reset(dut):
    dut.rst.value = 1
    for s in (dut.data_valid_in, dut.mu, dut.leakage, dut.resid_pos_err,
              dut.angle, dut.sin_arr_in, dut.cos_arr_in):
        s.value = 0
    for _ in range(4):
        await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)                           # drive on falling edges -> no races
    dut.rst.value = 0


def _diff(tag, an_r, bn_r, ma, mb):
    return f"{tag}: RTL an={an_r.tolist()} bn={bn_r.tolist()} | model an={ma.tolist()} bn={mb.tolist()}"


async def run_dut(dut, events, phase_deg=PHASE_DEG, mu=MU, leakage=LEAKAGE, test_h=TEST_H,
                  noise=NOISE, amp=AMP, t_end=T_END, seed=SEED):
    assert 0 <= mu < 2.0 ** (DATA_WIDTH - 1 - MU_FRAC), "mu does not fit the mu port"
    H = len(HARMONICS)
    n_samp = int(t_end * FS)
    inc = round(F_SHAFT / FS * 2 ** ANGLE_BITS)
    angle = (inc * np.arange(n_samp, dtype=np.int64)) % 2 ** ANGLE_BITS
    f_eff = inc * FS / 2 ** ANGLE_BITS

    def theta(h):                                        # h*theta as a binary angle
        return 2 * np.pi * ((h * angle) % 2 ** ANGLE_BITS) / 2 ** ANGLE_BITS

    th = np.array([theta(h) for h in HARMONICS])         # (H, N)
    Sq, Cq = to_fix(np.sin(th), DATA_FRAC), to_fix(np.cos(th), DATA_FRAC)
    sin_words = [pack(Sq[:, n]) for n in range(n_samp)]
    cos_words = [pack(Cq[:, n]) for n in range(n_samp)]
    ang_words = (angle >> max(ANGLE_BITS - DATA_WIDTH, 0)) & MASK

    phi = math.radians(phase_deg)
    d_clean = amp * np.sin(theta(test_h) + phi)          # sine test vector
    d = d_clean + noise * np.random.default_rng(seed).standard_normal(n_samp)
    dq = to_fix(d, DATA_FRAC)
    mu_i, leak_i = int(to_fix(mu, MU_FRAC)), int(to_fix(leakage, MU_FRAC))

    lsb, half = 2.0 ** -DATA_FRAC, 1 << (DATA_FRAC - 1)
    lo, hi = -(1 << DATA_FRAC), (1 << DATA_FRAC) - 1
    a_hist, b_hist = np.zeros((n_samp, H)), np.zeros((n_samp, H))
    y, e = np.zeros(n_samp), np.zeros(n_samp)
    eq = np.zeros(n_samp, dtype=np.int64)

    # ---- bit-exact reference, fed from the data_valid_out events ----
    st = dict(model=WidrowHoffModel(H), offset=None, mismatch=None, done=0, upd=[])

    def model_step(mdl, m):
        mdl.update(mu_i, leak_i, int(eq[m]), Sq[:, m], Cq[:, m])
        return mdl.outputs()

    def process_events():
        while st["done"] < len(events):
            t_ns, a_word, b_word = events[st["done"]]
            st["done"] += 1
            k = round((t_ns - t0) / CLK_NS)              # rising edge that raised data_valid_out
            m0 = (k - 1) // CLKS_PER_SAMPLE              # control sample on the bus at that edge
            an_r, bn_r = unpack(a_word), unpack(b_word)
            if st["offset"] is None:
                # First update: the DUT latched either this sample (data_valid_in-driven) or the previous
                # one (free-running counter that fires on the last clock of a sample). Find out which.
                for off in (0, 1):
                    if m0 - off < 0:
                        continue
                    trial = copy.deepcopy(st["model"])
                    ma, mb = model_step(trial, m0 - off)
                    if np.array_equal(ma, an_r) and np.array_equal(mb, bn_r):
                        st["model"], st["offset"] = trial, off
                        break
                else:
                    st["offset"] = 0
                    ma, mb = model_step(st["model"], m0)
                    st["mismatch"] = _diff(f"first update matches neither sample {m0} nor {m0 - 1}",
                                           an_r, bn_r, ma, mb)
            else:
                m = m0 - st["offset"]
                if m >= n_samp:
                    break
                ma, mb = model_step(st["model"], m)
                if st["mismatch"] is None and not (np.array_equal(ma, an_r) and np.array_equal(mb, bn_r)):
                    st["mismatch"] = _diff(f"update #{len(st['upd']) + 1} (sample {m})", an_r, bn_r, ma, mb)
            st["upd"].append(m0 - st["offset"])

    await reset(dut)
    dut.mu.value = mu_i & MASK
    dut.leakage.value = leak_i & MASK
    events.clear()
    t0 = get_sim_time("ns")

    for n in range(n_samp):
        process_events()
        an, bn = unpack(read_uint(dut.an_out)), unpack(read_uint(dut.bn_out))
        # remodulator (outside the DUT): y = a sin + b cos, Q1.15 rounded; e = d - y saturated
        yi = (int(an @ Sq[:, n]) + int(bn @ Cq[:, n]) + half) >> DATA_FRAC
        ei = min(max(int(dq[n]) - yi, lo), hi)
        eq[n] = ei
        y[n], e[n] = yi * lsb, ei * lsb
        a_hist[n], b_hist[n] = an * lsb, bn * lsb

        dut.resid_pos_err.value = ei & MASK
        dut.sin_arr_in.value = sin_words[n]
        dut.cos_arr_in.value = cos_words[n]
        dut.angle.value = int(ang_words[n])
        dut.data_valid_in.value = 1
        await Timer(CLK_NS, "ns")
        dut.data_valid_in.value = 0
        await Timer((CLKS_PER_SAMPLE - 1) * CLK_NS, "ns")
    process_events()

    return dict(t=np.arange(n_samp) / FS, d=d, d_clean=d_clean, y=y, e=e, a=a_hist, b=b_hist,
                k=HARMONICS.index(test_h), a_t=amp * math.cos(phi), b_t=amp * math.sin(phi),
                amp=amp, phase=phase_deg, mu=mu, leakage=leakage, test_h=test_h, f_eff=f_eff,
                noise=noise, upd=np.array(st["upd"]), mismatch=st["mismatch"], latch_offset=st["offset"])


def verify(dut, r, tag, converge=True):
    assert r["mismatch"] is None, f"{tag}: RTL != bit-accurate model -> {r['mismatch']}"
    upd = r["upd"]
    expect = len(r["t"]) // DECIM
    assert len(upd) >= expect - 2, f"{tag}: only {len(upd)} updates, expected ~{expect}"
    gaps = np.diff(upd)
    assert np.all(gaps == DECIM), f"{tag}: update spacing {sorted(set(gaps.tolist()))} samples, expected {DECIM}"
    dut._log.info(f"{tag}: {len(upd)} updates, all bit-exact, every {DECIM} samples "
                  f"(DUT latches the {'same' if r['latch_offset'] == 0 else 'previous'} sample)")
    if converge:
        res, ok = checks(r)
        for name, (v, tol) in res.items():
            dut._log.info(f"{tag} [{'PASS' if abs(v) <= tol else 'FAIL'}] {name}: {v:+.4f} (limit {tol:.4f})")
        assert ok, f"{tag}: convergence checks failed"


# ---------------- tests ----------------
@cocotb.test()
async def test_single_tone(dut):
    events = setup(dut)
    r = await run_dut(dut, events)
    plot_main(r)
    tau = 2.0 / MU                                       # (1 - mu/2) per update
    dut._log.info(f"harmonic {TEST_H} at {TEST_H * r['f_eff']:.1f} Hz, "
                  f"{FS / DECIM / (TEST_H * r['f_eff']):.1f} updates per cycle")
    dut._log.info(f"expected time constant ~ {tau:.0f} updates = {tau * DECIM / FS * 1e3:.0f} ms; "
                  f"measured settle to 2% of A: {settle_time_ms(r):.0f} ms")
    verify(dut, r, "single tone")


@cocotb.test()
async def test_phase_sweep(dut):
    events = setup(dut)
    runs = [await run_dut(dut, events, phase_deg=p) for p in (0, 60, 120, 180, 240, 300)]
    est = plot_phase_sweep(runs)                         # plot first so a failure still leaves a picture
    for r, (p, ph, m) in zip(runs, est):
        verify(dut, r, f"phase {p:g}")
        dut._log.info(f"phase {p:g}: estimated {ph:+.2f} deg, A = {m:.4f}")
        assert abs(wrap180(ph - p)) < 2.0, f"phase {p}: estimate {ph:.2f} deg"
        assert abs(m - AMP) < 0.02, f"phase {p}: amplitude {m:.4f}"


@cocotb.test()
async def test_each_harmonic(dut):
    """Excite each harmonic in turn: only its own (a, b) pair may move."""
    events = setup(dut)
    for h in HARMONICS:
        r = await run_dut(dut, events, test_h=h, t_end=min(T_END, 0.3))
        verify(dut, r, f"h={h}")


@cocotb.test()
async def test_leakage_bias(dut):
    """Leakage shrinks the estimate by (mu/2) / (mu/2 + leak); the phase is unaffected."""
    events = setup(dut)
    leak = MU / 20
    r = await run_dut(dut, events, leakage=leak)
    verify(dut, r, "leakage", converge=False)
    mu_q, lk_q = (round(x * 2 ** MU_FRAC) / 2 ** MU_FRAC for x in (MU, leak))
    expect = AMP * (mu_q / 2) / (mu_q / 2 + lk_q)
    n0, k = int(0.8 * len(r["t"])), r["k"]
    a_f, b_f = r["a"][n0:, k].mean(), r["b"][n0:, k].mean()
    m, ph = math.hypot(a_f, b_f), math.degrees(math.atan2(b_f, a_f))
    dut._log.info(f"leakage {leak:g}: A = {m:.4f} (predicted {expect:.4f}), phase {ph:+.2f} deg")
    assert abs(m - expect) < 0.01, f"leakage: amplitude {m:.4f}, predicted {expect:.4f}"
    assert abs(wrap180(ph - PHASE_DEG)) < 2.0, f"leakage: phase {ph:.2f} deg"


# ---------------- runner ----------------
def wh_runner():
    try:
        from cocotb_tools.runner import get_runner       # cocotb >= 2.0
    except ImportError:
        from cocotb.runner import get_runner             # cocotb 1.8 / 1.9
    sim = os.getenv("SIM", "verilator")
    params = dict(MAX_HARMONIC=MAX_HARMONIC, DATA_WIDTH=DATA_WIDTH, MU_FRAC=MU_FRAC,
                  W_WIDTH=W_WIDTH, W_FRAC=W_FRAC)
    proj_path = Path(__file__).resolve().parent.parent
    sources = [proj_path / "hdl" / "widrow_hoff_v2.sv"]
    build_test_args = ["--Wall", "-Wno-fatal", "--timing", "--trace", "--public-flat-rw"]
    parameters = params
    sys.path.append(str(proj_path / "sim"))
    hdl_toplevel = "widrow_hoff_coeff_gen"
    runner = get_runner(sim)
    runner.build(sources=sources, hdl_toplevel=hdl_toplevel, always=True,
                 build_args=build_test_args, parameters=parameters,
                 timescale=("1ns", "1ps"), waves=True)
    runner.test(hdl_toplevel=hdl_toplevel, test_module=test_file, test_args=[], waves=True)


if __name__ == "__main__":
    wh_runner()
