#!/usr/bin/env python3
"""AQ-PAGE-WOOTTERS-IBM-19 -- is the rate certificate SILENT on entanglement?

IBM-18 showed the certificate fires when two clocks are coupled: two resolved
lines in a single-qubit signal, which no separable evolution can produce. That
is half an instrument. The other half is that it must NOT fire on a state that
is entangled but not coupled -- otherwise it is an entanglement detector
wearing a rate costume, and this programme has already proved no local
observable can be one.

Closed form settles it exactly: after decoupling, clock A shows ONE line at
exactly w_A even at concurrence 0.80, while WHILE COUPLED at C = 0.06 it shows
two hybrid lines at 0.6794 and 2.6492. The certificate tracks present coupling
and ignores accumulated entanglement.

On hardware it is not automatic. Residual ZZ, coherent leakage, correlated
readout and drift can all manufacture a second peak, and IBM-18's separable arm
already ran four times noisier than simulated. THAT is the device-level unknown
this run buys.

TWO CONTROLS MAKE THE NULL MEAN SOMETHING, and without them it is worthless:

  * A POSITIVE CONTROL on the same pair in the same job. A dead instrument
    reads silent on everything and would sail through a false-positive test.
    The coupled arm must FIRE.
  * TOMOGRAPHY establishing C > 0 at the same depth. Otherwise "one line" is
    equally well explained by the entanglement having already decohered, and
    the run proves nothing at all.

WHAT IBM-18 GOT WRONG AND THIS FIXES. IBM-18 submitted its time points in
order, so slow device drift mapped straight onto the signal's time axis and
appeared as a spurious line at omega = 0.20. Here submission order is
RANDOMISED, so drift lands on every arm alike instead of on one arm's frequency
axis -- and because every gate is a COMPARISON BETWEEN ARMS measured in the same
job, common-mode drift cancels in the comparison. Its size is reported from
repeated identical reference circuits.

Regressing drift out of each arm was tried and REJECTED: against a random
position vector the fit removes a projection of order 1/sqrt(N), about a fifth
of the signal at N = 20, and it does so unequally between arms. On a noiseless
simulator, where the two arms' reduced states are provably identical, the
"correction" manufactured a 35.4% false positive that vanished to 0.4% when it
was dropped.

  python hardware/pw_ibm19_silent_on_entanglement.py --preflight
  python hardware/pw_ibm19_silent_on_entanglement.py --dry
  python hardware/pw_ibm19_silent_on_entanglement.py --submit
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

import numpy as np
from qiskit import QuantumCircuit, transpile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "theory"))
from spectral_estimators import fit, sv_ratio                 # noqa: E402
from verify_joint_mode import W_A, W_B, hamiltonian           # noqa: E402

N_T = 20
DT = 0.40
SHOTS = 2000
BOOTSTRAP = 200
N_NULL = 300
C_TARGET = 0.80
G_POS = 0.90                 # positive control: IBM-18's top rung
TAU_NS = 850.0
F_OFF_HZ = 150e3
ORDER_SEED = 19              # fixed, so the shuffle is reproducible
N_REF = 12                   # repeated identical drift references
OUT = pathlib.Path("results/hardware/ibm19")

A, B = 0, 1
PAULIS = ("X", "Y", "Z")


# --------------------------------------------------------------------------
# circuits
# --------------------------------------------------------------------------

def _basis(qc, basis, q):
    if basis == "Y":
        qc.sdg(q)
    if basis in ("X", "Y"):
        qc.h(q)
    return qc


def _prep(qc, kind, sub=0):
    """ENT: cos|00> + sin|11> then a local H on each qubit.

    The local H is not cosmetic. Without it clock A's reduced state is diagonal,
    Z_A commutes with H_A, and <X_A> is identically zero -- no signal at all.
    Being local it leaves the concurrence untouched.

    MIX: the same reduced state for clock A, with NO entanglement. The entangled
    prep leaves rho_A = diag(0.8, 0.2) exactly, and a classical mixture of |0>
    and |1> at those weights reproduces it to 1.7e-16. This is the
    verify_one_fact construction realised on hardware: two states that differ by
    everything globally and by nothing locally.

    It is the reference the gates are stated against, because it has been
    through the same device, the same gates and the same readout as the arm it
    is compared with. No noise model has to be trusted -- which matters, since
    the parametric null underestimated the real device floor by roughly
    threefold.
    """
    if kind == "ent":
        qc.ry(float(np.arcsin(C_TARGET)), A)
        qc.cx(A, B)
    elif kind == "mix":
        # GATE-MATCHED, not merely Bloch-matched. The control carries the SAME
        # cx as the entangled arm -- same gate count, same depth, same error
        # budget -- but clock A enters it in a COMPUTATIONAL state, so the cx
        # copies classically and creates no entanglement at all.
        #
        # Without this the control had one two-qubit gate fewer, and the
        # comparison charged entanglement for what was really an extra cx:
        # the gap came out at 42% of a genuine second frequency.
        if sub == 1:
            qc.x(A)
        qc.cx(A, B)
    qc.h(A)
    qc.h(B)
    return qc


def sweep_circuit(kind, arm, n, basis, sub=0):
    qc = QuantumCircuit(2, 2)
    _prep(qc, kind, sub)
    t = n * DT
    if arm == "coupled":
        from scipy.linalg import expm
        if n:
            # ENDIANNESS: numpy.kron is big-endian, qiskit qargs[0] is least
            # significant, so hamiltonian()'s clock A must be handed over last.
            qc.unitary(expm(-1j * hamiltonian(G_POS) * t), [B, A])
    elif arm == "idle":
        if n:
            qc.delay(int(round(n * TAU_NS)), [A, B], unit="ns")
            phi = 2 * np.pi * F_OFF_HZ * (n * TAU_NS * 1e-9)
            qc.rz(phi, A)
            qc.rz(phi, B)
    else:                                    # decoupled, evolution is VIRTUAL
        # exp(-i H_0 t) with H_0 = H_A + H_B is diagonal, so it compiles to two
        # rz gates -- virtual on IBM hardware, zero duration and zero error.
        # The whole decoupled sweep therefore costs nothing beyond preparation.
        if n:
            qc.rz(W_A * t, A)
            qc.rz(W_B * t, B)
    _basis(qc, basis, A)
    _basis(qc, basis, B)
    qc.measure([A, B], [0, 1])
    return qc


def tomo_circuit(kind, sa, sb, delayed=False, sub=0):
    qc = QuantumCircuit(2, 2)
    _prep(qc, kind, sub)
    if delayed:
        qc.delay(int(round((N_T - 1) * TAU_NS)), [A, B], unit="ns")
    _basis(qc, sa, A)
    _basis(qc, sb, B)
    qc.measure([A, B], [0, 1])
    return qc


MIX_W = (0.80, 0.20)             # mixture weights: rho_A = diag(0.8, 0.2)
MIX_SHOTS = (1600, 400)          # w*SHOTS each -> variance of ONE 2000-shot run

ARMS = (("ent", "virtual"),      # the test
        ("mix", "virtual"),      # BLOCH-MATCHED separable control, C = 0
        ("prod", "coupled"),     # POSITIVE CONTROL -- must fire
        ("ent", "idle"))         # reported, not gated: does idling couple?


def build_all():
    """Randomised submission order, fixed seed, position recorded per circuit."""
    circs, idx = [], []
    for kind, arm in ARMS:
        subs = (0, 1) if kind == "mix" else (0,)
        for sub in subs:
            sh = MIX_SHOTS[sub] if kind == "mix" else SHOTS
            for basis in ("X", "Y"):
                for n in range(N_T):
                    circs.append(sweep_circuit(kind, arm, n, basis, sub))
                    idx.append({"role": "sweep", "kind": kind, "arm": arm,
                                "n": n, "basis": basis, "sub": sub,
                                "shots": sh})
    for kind, delayed in (("ent", False), ("ent", True), ("mix", False)):
        subs = (0, 1) if kind == "mix" else (0,)
        for sub in subs:
            sh = MIX_SHOTS[sub] if kind == "mix" else SHOTS
            for sa in PAULIS:
                for sb in PAULIS:
                    circs.append(tomo_circuit(kind, sa, sb, delayed, sub))
                    idx.append({"role": "tomo", "kind": kind,
                                "delayed": delayed, "sa": sa, "sb": sb,
                                "sub": sub, "shots": sh})
    # IDENTICAL circuits scattered through the job. Drift has to be measured
    # against something with no time index and no type-to-type variation of its
    # own; regressing the heterogeneous tomography set against position
    # reported 6.6% drift on a simulator that has none.
    for _ in range(N_REF):
        circs.append(sweep_circuit("prod", "virtual", 0, "X"))
        idx.append({"role": "ref", "shots": SHOTS})
    # READOUT CALIBRATION. Every circuit within an arm is physically identical
    # apart from virtual rz phases, so readout bias lands as a CONSTANT offset
    # -- and a constant is a Hankel pole at zero frequency. Measured on the
    # simulator at 0.11 against a signal rms of 0.52, and it moved the arms by
    # different amounts, failing gate 2 at ~40% of span. The separable bound
    # counts BOHR frequencies, and a DC term is not one. Correcting it at
    # source beats subtracting the sample mean, which over a non-integer number
    # of cycles removes real signal too.
    for b in ("00", "01", "10", "11"):
        qc = QuantumCircuit(2, 2)
        if b[1] == "1":
            qc.x(A)
        if b[0] == "1":
            qc.x(B)
        qc.measure([A, B], [0, 1])
        circs.append(qc)
        idx.append({"role": "cal", "bits": b, "shots": SHOTS})
    perm = np.random.default_rng(ORDER_SEED).permutation(len(circs))
    circs = [circs[i] for i in perm]
    idx = [dict(idx[i], pos=int(p)) for p, i in enumerate(perm)]
    return circs, idx


# --------------------------------------------------------------------------
# analysis
# --------------------------------------------------------------------------

def readout_matrix(raw):
    """4x4 confusion matrix from the calibration circuits, or None."""
    cols = {}
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") != "cal":
            continue
        tot = sum(c.values()) or 1
        v = np.zeros(4)
        for bits, n in c.items():
            v[int(bits.replace(" ", "")[-2:], 2)] += n
        cols[int(rec["bits"], 2)] = v / tot
    if len(cols) != 4:
        return None
    return np.column_stack([cols[j] for j in range(4)])


def mitigate(counts, Minv):
    """Apply readout correction to one circuit's counts."""
    if Minv is None:
        return counts
    tot = sum(counts.values()) or 1
    v = np.zeros(4)
    for bits, n in counts.items():
        v[int(bits.replace(" ", "")[-2:], 2)] += n
    q = Minv @ (v / tot)
    q = np.clip(q, 0.0, None)
    q = q / max(q.sum(), 1e-12)
    return {format(j, "02b"): q[j] * tot for j in range(4)}


def _marg(counts):
    tot = sum(counts.values()) or 1
    z = np.zeros(2)
    for bits, c in counts.items():
        b = bits.replace(" ", "")
        for q in (A, B):
            z[q] += (1.0 if b[len(b) - 1 - q] == "0" else -1.0) * c
    return z / tot


def _corr(counts):
    tot = sum(counts.values()) or 1
    v = 0.0
    for bits, c in counts.items():
        b = bits.replace(" ", "")
        s = 1.0
        for q in (A, B):
            s *= (1.0 if b[len(b) - 1 - q] == "0" else -1.0)
        v += s * c
    return v / tot


def detrend(s, order):
    """DELIBERATELY A NO-OP. Kept so the reasoning survives.

    Regressing the signal against submission position looked like the obvious
    way to remove drift, and it is wrong here. For a RANDOM position vector the
    projection of a length-N signal onto it is of order 1/sqrt(N) -- about 22%
    at N = 20 -- so the fit removes a fifth of the real signal and replaces it
    with a random-direction artefact.

    Worse, it did so UNEQUALLY. The mixture control is built from two sub-preps
    with opposite signal sign, submitted at different positions, so its
    artefacts partially cancel; the entangled arm ate its own whole. Measured
    on a NOISELESS simulator, where the two arms' reduced states are provably
    identical: with the detrend the gap was 35.4% of a real coupling signal,
    without it 0.4%. The entire apparent false-positive was the correction.

    Randomisation is kept, but as INSURANCE rather than a fix, and the
    measurement says so plainly: ordered and randomised give nearly the same
    arm-vs-arm gap (3.2% vs 3.6% at zero drift, 38.9% vs 37.6% at 5%), because
    an ordered ramp adds a spurious low-frequency line to every arm at once and
    largely cancels in a ratio. What it does buy is protection against the
    IBM-18 failure mode, where one arm's drift landed squarely on its own
    frequency axis. The binding constraint is the ABSOLUTE drift, which this
    run measures from repeated identical reference circuits and reports.
    """
    return s, 0.0


def _signals(raw, rng=None):
    """Per-arm complex signals for clock A, detrended, mixture combined.

    Each sub-prep is detrended against its OWN submission positions before the
    weighted sum: the two sub-preps were submitted at different moments, so a
    single position vector would be wrong for one of them.
    """
    Minv = raw.get("_Minv")
    acc = {}
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec["role"] != "sweep":
            continue
        c = mitigate(c, Minv)
        if rng is not None:
            k = list(c)
            pr = np.array([c[x] for x in k], dtype=float)
            c = dict(zip(k, rng.multinomial(int(pr.sum()), pr / pr.sum())))
        key = (rec["kind"], rec["arm"], rec.get("sub", 0))
        acc.setdefault(key, {}).setdefault(rec["basis"], {})[rec["n"]] = (
            _marg(c), rec.get("pos", rec["n"]))
    per_sub = {}
    for key, byb in acc.items():
        if not {"X", "Y"} <= set(byb):
            continue
        ns = sorted(set(byb["X"]) & set(byb["Y"]))
        xs = np.array([byb["X"][n][0][A] for n in ns])
        ys = np.array([byb["Y"][n][0][A] for n in ns])
        px = np.array([byb["X"][n][1] for n in ns], dtype=float)
        py = np.array([byb["Y"][n][1] for n in ns], dtype=float)
        sig, slope = detrend(xs + 1j * ys, (px, py))
        per_sub[key] = (sig, slope)
    out = {}
    for (kind, arm, sub), (sig, slope) in per_sub.items():
        key = (kind, arm)
        if kind == "mix":
            if key in out:
                continue
            parts = [per_sub.get((kind, arm, k)) for k in (0, 1)]
            if any(p is None for p in parts):
                continue
            comb = sum(MIX_W[k] * parts[k][0] for k in (0, 1))
            out[key] = (comb, max(parts[k][1] for k in (0, 1)))
        else:
            out[key] = (sig, slope)
    return out


def parametric_null(s, order, dt, shots, n_null=N_NULL, seed=19):
    # DIAGNOSTIC ONLY -- no gate rests on this. On the fake backend it sat
    # about threefold below the observed floor, because it models shot noise
    # and nothing else: no readout error, no coherent leakage, no decoherence.
    # The gates are stated against the Bloch-matched control instead, which
    # went through the same device and needs no model at all.
    """sigma2/sigma1 under ONE damped line, passed through the SAME detrend.

    Judging every arm against its own null is what keeps the comparison fair:
    entanglement costs contrast (a pure state's local Bloch length is
    sqrt(1 - C^2), so C = 0.80 leaves 0.60), and a quieter arm has a wider null
    automatically instead of being penalised for the signal it gave up.

    The null is detrended too. Detrending the data against an untouched null
    inflated the spurious-fire rate to 94% at ZERO drift -- the transform
    removes real signal as well, and only a reference that suffers the same
    removal is honest.
    """
    lines, _, _ = fit(s, dt, order=1, keep=1)
    if not lines:
        return None
    w0, gam0, _ = lines[0]
    n = np.arange(len(s))
    # ONE POLE, not two. An earlier version added a mirror pole at -w on the
    # theory that quadrature imbalance splits a rotation into counter-rotating
    # halves. Measured: the noiseless sigma_2/sigma_1 of both single-line arms
    # is EXACTLY 0.000000 -- a single-frequency complex signal r e^{i(wt+phi)}
    # is exactly rank one however it is truncated, so there is no mirror to
    # model. The mirror term instead absorbed the coupled arm's real second
    # frequency and nearly silenced the positive control.
    basis = np.exp((-gam0 + 1j * w0) * n * dt)
    base = (np.vdot(basis, s) / len(s)) * basis
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_null):
        v = []
        for comp in (base.real, base.imag):
            q = np.clip((1.0 + np.clip(comp, -1, 1)) / 2.0, 0.0, 1.0)
            v.append(2.0 * (rng.binomial(shots, q) / shots) - 1.0)
        out.append(sv_ratio(v[0] + 1j * v[1]))
    return np.array(out)


def _rho(raw, kind, delayed, rng=None):
    """Linear inversion from the 9 settings, projected back to physical."""
    P = {"X": np.array([[0, 1], [1, 0]], dtype=complex),
         "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
         "Z": np.diag([1, -1]).astype(complex)}
    I2 = np.eye(2, dtype=complex)
    acc = np.zeros((4, 4), dtype=complex)
    seen = 0
    for rec, c in zip(raw["index"], raw["counts"]):
        if (rec["role"] != "tomo" or rec["kind"] != kind
                or bool(rec.get("delayed")) != delayed):
            continue
        w = MIX_W[rec.get("sub", 0)] if kind == "mix" else 1.0
        c = mitigate(c, raw.get("_Minv"))
        if rng is not None:
            k = list(c)
            pr = np.array([c[x] for x in k], dtype=float)
            c = dict(zip(k, rng.multinomial(int(pr.sum()), pr / pr.sum())))
        m, sa, sb = _marg(c), rec["sa"], rec["sb"]
        acc = acc + w * _corr(c) * np.kron(P[sa], P[sb])
        acc = acc + w * m[A] * np.kron(P[sa], I2) / 3.0
        acc = acc + w * m[B] * np.kron(I2, P[sb]) / 3.0
        seen += 1
    if seen == 0:
        return None
    r = (np.eye(4) + acc) / 4.0
    r = (r + r.conj().T) / 2.0
    w, v = np.linalg.eigh(r)
    r = v @ np.diag(np.clip(w, 0, None)) @ v.conj().T
    return r / np.trace(r)


def concurrence(rho):
    Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
    YY = np.kron(Y, Y)
    ev = np.sqrt(np.clip(np.linalg.eigvals(rho @ YY @ rho.conj() @ YY).real,
                         0, None))
    ev = np.sort(ev)[::-1]
    return float(max(0.0, ev[0] - ev[1] - ev[2] - ev[3]))


def measured_drift(raw):
    """Device drift from the TOMOGRAPHY circuits, which carry no time index.

    The detrend slope is not a drift measure: submission position is random, so
    an oscillating signal has a sizeable random projection onto it and the
    fitted slope mostly reports that. Nor is the tomography set usable -- its
    circuits differ from each other by construction, and regressing that
    variation against random positions reported 6.6% drift on a drift-free
    simulator. These are N_REF copies of ONE circuit, so any trend in them is
    the device changing and nothing else.
    """
    pts = [(r["pos"], float(np.mean((1 - _marg(c)) / 2)))
           for r, c in zip(raw["index"], raw["counts"]) if r["role"] == "ref"]
    if len(pts) < 4:
        return float("nan")
    x = np.array([p for p, _ in pts], dtype=float)
    y = np.array([v for _, v in pts], dtype=float)
    x = (x - x.mean()) / max(x.std(), 1e-12)
    return abs(float(np.polyfit(x, y, 1)[0])) * 2.0     # full-span excursion


def analyze(raw, verbose=True):
    M = readout_matrix(raw)
    try:
        raw["_Minv"] = np.linalg.inv(M) if M is not None else None
    except np.linalg.LinAlgError:
        raw["_Minv"] = None
    sig = _signals(raw)
    shots = raw.get("shots", SHOTS)
    out = {"backend": raw.get("backend"), "layout": raw.get("layout"),
           "job_ids": raw.get("job_ids"), "shots": shots,
           "dry": raw.get("dry", False), "arms": {}, "gates": {}}

    if verbose:
        print(f"  {raw.get('backend')}  {len(raw['counts'])} circuits  "
              f"layout {raw.get('layout')}")
        print()
        print("  arm                 line(s)            sigma2/sigma1"
              "   own null 95%   verdict")

    for kind, arm in ARMS:
        key = (kind, arm)
        if key not in sig:
            continue
        s, slope = sig[key]
        dt = DT if arm != "idle" else TAU_NS * 1e-9
        null = parametric_null(s, None, dt, shots)
        p95 = float(np.percentile(null, 95)) if null is not None else float("nan")
        sv = sv_ratio(s)
        L, _, _ = fit(s, dt, keep=2)
        ws = sorted(w for w, _, _ in L)
        fires = bool(sv > p95)
        out["arms"][f"{kind}/{arm}"] = {
            "sv": sv, "null_p95": p95, "fires": fires,
            "lines": ws, "drift_slope": slope,
            "null_median": (float(np.median(null)) if null is not None else None)}
        if verbose:
            txt = ", ".join(f"{w:.4f}" for w in ws[:2]) or "none"
            print(f"  {kind:4s}/{arm:8s}   [{txt:<18}]   {sv:.4f}"
                  f"        {p95:.4f}      {'FIRES' if fires else 'silent'}")

    # tomography
    rng = np.random.default_rng(19)
    for kind, delayed in (("ent", False), ("ent", True), ("mix", False)):
        r = _rho(raw, kind, delayed)
        if r is None:
            continue
        boot = []
        for _ in range(BOOTSTRAP):
            rb = _rho(raw, kind, delayed, rng=rng)
            if rb is not None:
                boot.append(concurrence(rb))
        lo = float(np.percentile(boot, 5)) if boot else float("nan")
        tag = f"{kind}{'+delay' if delayed else ''}"
        out.setdefault("tomography", {})[tag] = {
            "C": concurrence(r), "C_lo95": lo,
            "purity": float(np.real(np.trace(r @ r)))}
    if verbose and "tomography" in out:
        print()
        print("  TOMOGRAPHY -- closes the 'it just decohered' loophole")
        for k, v in out["tomography"].items():
            print(f"    {k:12s} C = {v['C']:.4f}   95% lower {v['C_lo95']:.4f}"
                  f"   purity {v['purity']:.4f}")

    a = out["arms"]
    tom = out.get("tomography", {})

    # bootstrap sd of each arm's sigma2/sigma1, from the counts themselves
    rb = np.random.default_rng(191)
    bsv = {}
    for _ in range(60):
        sb_ = _signals(raw, rng=rb)
        for k, (sx, _sl) in sb_.items():
            bsv.setdefault(f"{k[0]}/{k[1]}", []).append(sv_ratio(sx))
    for k, v in bsv.items():
        if k in a:
            a[k]["sv_sd"] = float(np.std(v))

    sv_e = a.get("ent/virtual", {}).get("sv")
    sv_m = a.get("mix/virtual", {}).get("sv")
    sv_c = a.get("prod/coupled", {}).get("sv")
    sd_m = a.get("mix/virtual", {}).get("sv_sd", float("nan"))
    span = (sv_c - sv_m) if (sv_c is not None and sv_m is not None) else float("nan")
    gap = abs(sv_e - sv_m) if (sv_e is not None and sv_m is not None) else float("nan")
    out["scale"] = {"sv_entangled": sv_e, "sv_matched_control": sv_m,
                    "sv_coupled": sv_c, "control_sd": sd_m,
                    "coupled_span": span, "entangled_gap": gap,
                    "gap_over_span": (gap / span) if span else None}

    # EVERY gate is a ratio between arms measured in THIS job. Nothing is
    # imported from a simulator, which is what killed IBM-17 gate 3.
    sd_e = a.get("ent/virtual", {}).get("sv_sd", float("nan"))
    comb = float(np.hypot(sd_e, sd_m))
    # GATE 2 IS A CONSISTENCY TEST, NOT A FIXED FRACTION. The claim is that no
    # difference is DETECTABLE, so the honest statement is that the two arms
    # agree within their own error bars, with the sensitivity reported
    # alongside. A fixed "under 10% of span" bar ran at a median of 3.7% and a
    # maximum of 8.0% over eleven dry runs -- passing, but riding its own
    # threshold, which is the mistake IBM-17 gate 3 and IBM-18's first ladder
    # both made.
    g1 = bool(span > 10 * sd_m)                      # instrument demonstrably alive
    g2 = bool(gap < 3.0 * comb)                      # silent within measurement
    out["scale"]["combined_sd"] = comb
    out["scale"]["gap_in_sd"] = gap / comb if comb else None
    # what this run could have SEEN: the 3-sigma upper bound on any
    # entanglement contribution, as a fraction of a real coupling signal
    out["scale"]["sensitivity_frac_of_span"] = (
        (gap + 3.0 * comb) / span if span else None)
    g3 = bool(tom.get("ent", {}).get("C_lo95", 0.0) > 0.30)
    g4 = bool(tom.get("mix", {}).get("C", 1.0) < 0.15)
    lv = a.get("ent/virtual", {}).get("lines", [])
    lm = a.get("mix/virtual", {}).get("lines", [])
    g5 = bool(lv and lm and abs(lv[0] - lm[0]) < 0.10)

    out["gates"] = {
        "1 positive control FIRES": g1,
        "2 entangled = control within 3 sd": g2,
        "3 tomographic C_lo95 > 0.30": g3,
        "4 matched control is separable": g4,
        "5 entangled line = native rate": g5,
    }
    out["all_gates_pass"] = all(out["gates"].values())
    out["measured_drift"] = measured_drift(raw)
    out["max_detrend_slope"] = max(
        (v["drift_slope"] for v in a.values()), default=0.0)

    if verbose:
        print()
        print("  THE COMPARISON, all three arms measured in this job")
        print(f"    matched separable control (C = 0)   sigma2/sigma1 "
              f"{sv_m:.4f} +- {sd_m:.4f}")
        print(f"    entangled, decoupled (C ~ {C_TARGET})     sigma2/sigma1 "
              f"{sv_e:.4f}")
        print(f"    coupled positive control            sigma2/sigma1 "
              f"{sv_c:.4f}")
        print()
        print(f"    what a real second frequency is worth: {span:.4f}")
        print(f"    what entanglement is worth:            {gap:.4f}"
              f" +- {comb:.4f}   ({gap/comb:.1f} sd)")
        print()
        print(f"    3-sigma upper bound on any entanglement contribution:")
        print(f"      {(gap + 3*comb)/span:.1%} of a real coupling signal")
        print("      -- that is this run's SENSITIVITY, and the honest limit of")
        print("      the claim. Silence is only as good as the bound on it.")
        print()
        print("    The control has clock A in EXACTLY the entangled arm's")
        print("    reduced state, diag(0.8, 0.2), with C = 0 -- identical")
        print("    locally, different by everything globally.")

    if verbose:
        idle = a.get("ent/idle")
        if idle:
            print()
            print("  IDLE ARM -- reported, NOT gated. Two entangled qubits left")
            print("  to sit are still weakly coupled by residual ZZ, so a second")
            print("  line here is a true positive of that coupling, not a false")
            print("  positive of entanglement.")
            print(f"    verdict: {'FIRES' if idle['fires'] else 'silent'}"
                  f"   (sv {idle['sv']:.4f} vs null 95% {idle['null_p95']:.4f})")
        print()
        print(f"  device drift across the job, from the tomography circuits:"
              f" {out['measured_drift']:.4f}")
        print("    The arm comparison degrades from 3% to 11% to 38% of span")
        print("    as drift goes 0 -> 2% -> 5%, whichever order is used. Gate 2")
        print("    fails safe: drift moves the gap without widening the")
        print("    bootstrap bar, so a drifting run breaks the 3-sigma")
        print("    agreement rather than passing quietly.")
        print()
        print("  GATES")
        for k, v in out["gates"].items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print("  Gate 2 is a NULL result and means nothing on its own -- a dead")
        print("  instrument is silent on everything. Gate 1 proves the instrument")
        print("  fires on the same pair in the same job, and gate 3 proves the")
        print("  entanglement was actually there. Gate 2 is a 3-sigma AGREEMENT")
        print("  test, so it could in principle be passed by a run whose error")
        print("  bars swallow everything -- which is why the sensitivity above")
        print("  is quoted with it, never without. Gate 1 bounds that from the")
        print("  other side: a run too noisy to mean anything cannot clear 10 sd.")
        print()
        print(f"  all gates pass: {out['all_gates_pass']}")
    return out


# --------------------------------------------------------------------------
# preflight + runners
# --------------------------------------------------------------------------

def preflight(verbose=True):
    circs, idx = build_all()
    ok = {}
    ok["circuit/index aligned"] = len(circs) == len(idx)
    n_sweep = sum(1 for r in idx if r["role"] == "sweep")
    n_tomo = sum(1 for r in idx if r["role"] == "tomo")
    ok["all four arms present"] = len(
        {(r["kind"], r["arm"]) for r in idx if r["role"] == "sweep"}) == 4
    ok["positive control present"] = any(
        r["role"] == "sweep" and r["arm"] == "coupled" for r in idx)
    ok["tomography present"] = n_tomo == 36
    ok["drift references present"] = sum(
        1 for r in idx if r["role"] == "ref") == N_REF
    ok["readout calibration present"] = sum(
        1 for r in idx if r["role"] == "cal") == 4
    pos = [r["pos"] for r in idx]
    ok["submission order randomised"] = sorted(pos) == list(range(len(idx)))
    ok["matched control present"] = any(
        r["role"] == "sweep" and r["kind"] == "mix" for r in idx)
    ok["control shots match variance"] = abs(
        sum(MIX_W[k] ** 2 / MIX_SHOTS[k] for k in (0, 1)) - 1.0 / SHOTS) < 1e-12
    sweep = [(r["pos"], r["n"]) for r in idx
             if r["role"] == "sweep" and r["kind"] == "ent" and r["arm"] == "virtual"
             and r["basis"] == "X"]
    p, n = np.array([x[0] for x in sweep]), np.array([x[1] for x in sweep])
    rho = abs(float(np.corrcoef(p, n)[0, 1]))
    ok["order decorrelated from time"] = rho < 0.5

    tq = transpile(circs[:40], basis_gates=["cz", "rz", "sx", "x", "delay",
                                            "measure"], optimization_level=3)
    n2 = max(sum(v for k, v in c.count_ops().items()
                 if k in ("cz", "cx", "ecr")) for c in tq)
    ok["depth bounded (2Q <= 3)"] = n2 <= 3

    coup = [i for i, r in enumerate(idx)
            if r["role"] == "sweep" and r["arm"] == "coupled" and r["n"] > 2][:4]
    tc = transpile([circs[i] for i in coup],
                   basis_gates=["cz", "rz", "sx", "x", "delay", "measure"],
                   optimization_level=3)
    ok["depth check non-vacuous"] = max(
        sum(v for k, v in c.count_ops().items() if k in ("cz", "cx", "ecr"))
        for c in tc) >= 1

    if verbose:
        print("PREFLIGHT")
        print()
        for k, v in ok.items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print(f"    circuits {len(circs)} ({n_sweep} sweep, {n_tomo} tomography)")
        tot = sum(r["shots"] for r in idx)      # NOT len*SHOTS: the matched
        print(f"    shots {tot:,}   target C {C_TARGET}"      # control runs 1600/400
              f"   positive control g {G_POS}")
        print(f"    order/time correlation {rho:.3f} (was 1.000 in IBM-18)")
        print()
        if not all(ok.values()):
            sys.exit("preflight FAILED -- not submitting")
    return ok


def pick_layout(backend, prefer=None):
    """Reuse IBM-18's pair when it is still available, else lowest error."""
    cmap = [tuple(e) for e in backend.coupling_map]
    if prefer and (tuple(prefer) in cmap or tuple(prefer[::-1]) in cmap):
        return list(prefer), list(prefer)
    props = backend.properties() if hasattr(backend, "properties") else None
    best = None
    for a, b in cmap:
        if a == b:
            continue
        e = 1e-2
        if props is not None:
            for g in ("cz", "ecr", "cx"):
                try:
                    e = props.gate_error(g, [a, b]); break
                except Exception:
                    continue
        e = float(e if e and e > 0 else 1e-2)
        if best is None or e < best[0]:
            best = (e, [int(a), int(b)])
    return best[1], best[1]


def _service(instance=None):
    from qiskit_ibm_runtime import QiskitRuntimeService
    kw = {"channel": "ibm_quantum_platform"}
    if instance or os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = instance or os.environ["QISKIT_IBM_INSTANCE"]
    if os.environ.get("QISKIT_IBM_TOKEN"):
        kw["token"] = os.environ["QISKIT_IBM_TOKEN"]
    return QiskitRuntimeService(**kw)


def _pinned(tq, chain):
    seen = set()
    for c in tq:
        try:
            seen.update(c.layout.final_index_layout()[:2])
        except Exception:
            pass
    return sorted(seen) == sorted(chain), sorted(seen)


def _jsonable(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    raise TypeError(f"not JSON serialisable: {type(o).__name__}")


def _write(raw, out):
    OUT.mkdir(parents=True, exist_ok=True)
    # STRIP PRIVATE KEYS. analyze() stashes the readout-correction matrix on
    # `raw` as _Minv, and that ndarray killed json.dumps AFTER a completed job
    # had already printed all five gates as passing -- 252 circuits of QPU time
    # one exception away from being lost. Nothing starting with "_" is data.
    clean = {k: v for k, v in raw.items() if not k.startswith("_")}
    OUT.joinpath("raw.json").write_text(
        json.dumps(clean, indent=1, default=_jsonable))
    OUT.joinpath("ibm19_results.json").write_text(
        json.dumps(out, indent=1, default=_jsonable))
    print(f"\nwrote {OUT}/raw.json and ibm19_results.json")


def run_dry(shots=SHOTS):
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    preflight()
    fake = FakeMarrakesh()
    lay, chain = pick_layout(fake, prefer=[135, 139])
    circs, idx = build_all()
    tq = transpile(circs, backend=fake, optimization_level=3,
                   seed_transpiler=19, initial_layout=lay)
    okp, seen = _pinned(tq, chain)
    print(f"DRY RUN  pair {chain}  pinned {okp} (touched {seen})")
    print(f"  {len(circs)} circuits, {len(circs)*shots:,} shots")
    print()
    sim = AerSimulator.from_backend(fake)
    counts = [None] * len(tq)
    for sh in sorted({r["shots"] for r in idx}):     # per-pub shot counts
        sel = [i for i, r in enumerate(idx) if r["shots"] == sh]
        res = sim.run([tq[i] for i in sel], shots=sh).result()
        for j, i in enumerate(sel):
            counts[i] = res.get_counts(j)
    analyze({"index": idx, "counts": counts, "shots": shots,
             "backend": f"{fake.name} (noise)",
             "layout": sorted(chain), "dry": True})


def run_submit(shots=SHOTS, backend_name=None, instance=None, force=False):
    from qiskit_ibm_runtime import SamplerV2
    if not os.environ.get("QISKIT_IBM_TOKEN"):
        sys.exit("QISKIT_IBM_TOKEN not set")
    preflight()
    svc = _service(instance)
    be = svc.backend(backend_name) if backend_name else svc.least_busy(
        operational=True, simulator=False, min_num_qubits=2)
    try:
        st = be.status()
        op = bool(getattr(st, "operational", True))
        msg = str(getattr(st, "status_msg", ""))
    except Exception as exc:
        op, msg = True, f"status query failed: {exc}"
    print(f"  {be.name}: operational={op} status={msg!r}")
    if (not op) or ("maintenance" in msg.lower()):
        if not force:
            sys.exit("ABORTING: backend not operational. Pass --force to override.")
        print("  --force: submitting anyway.")

    lay, chain = pick_layout(be, prefer=[135, 139])
    circs, idx = build_all()
    tq = transpile(circs, backend=be, optimization_level=3,
                   seed_transpiler=19, initial_layout=lay)
    okp, seen = _pinned(tq, chain)
    if not okp:
        sys.exit(f"layout not pinned: touched {seen} vs pair {chain}")
    # Qubit INDICES matching IBM-18 means nothing on a different chip. The
    # first version printed "same as IBM-18" for pair [135, 139] on ibm_fez,
    # which is a different device entirely.
    same = (chain == [135, 139] and be.name == "ibm_marrakesh")
    print(f"  {len(circs)} circuits, pair {chain} PINNED on {be.name} "
          f"({'same pair AND backend as IBM-18' if same else 'NOT IBM-18 hardware'})"
          f", {sum(r['shots'] for r in idx):,} shots")
    pubs = [(c, None, r["shots"]) for c, r in zip(tq, idx)]
    job = SamplerV2(mode=be).run(pubs)
    print(f"  job {job.job_id()} submitted")
    res = job.result()
    raw = {"index": idx, "counts": [r.data.c.get_counts() for r in res],
           "shots": shots, "backend": be.name, "job_ids": [job.job_id()],
           "layout": sorted(chain), "layout_pinned": True}
    _write(raw, analyze(raw))
    _provenance(be, [job])


def run_recover(job_id, instance=None, shots=SHOTS):
    svc = _service(instance)
    _, idx = build_all()
    if str(job_id).lower() in ("latest", "last"):
        job = None
        for j in svc.jobs(limit=25, descending=True):
            try:
                if str(j.status()).upper().endswith("DONE") and len(j.result()) == len(idx):
                    job = j; break
            except Exception:
                continue
        if job is None:
            sys.exit(f"no recent completed job with {len(idx)} pubs")
        print(f"  resolved latest matching job: {job.job_id()}")
    else:
        job = svc.job(job_id)
    counts = []
    for pub in job.result():
        d = pub.data
        reg = getattr(d, "c", None)
        if reg is None:
            reg = getattr(d, [n for n in dir(d) if not n.startswith("_")][0])
        counts.append(reg.get_counts())
    if len(idx) != len(counts):
        sys.exit(f"index/pub mismatch: {len(idx)} vs {len(counts)}")
    lay = set()
    try:
        for pub in (job.inputs.get("pubs") or []):
            c = pub[0] if isinstance(pub, (list, tuple)) else pub
            lay.update(c.layout.final_index_layout()[:2])
    except Exception:
        pass
    if not lay:
        sys.exit("no layout recoverable -- refusing to archive a run whose "
                 "qubits are unknown")
    bk = getattr(job, "backend", None)
    raw = {"index": idx, "counts": counts, "shots": shots,
           "backend": bk().name if callable(bk) else str(bk),
           "job_ids": [job.job_id()], "layout": sorted(lay)}
    print(f"  recovered {len(counts)} pubs, layout {sorted(lay)}")
    _write(raw, analyze(raw))
    # The submit path writes provenance only AFTER _write, so a crash there
    # loses it. Recovery has to be able to rebuild it from the job alone.
    try:
        bobj = bk() if callable(bk) else None
        if bobj is not None:
            _provenance(bobj, [job])
    except Exception as exc:
        print(f"  (provenance unavailable on recovery: {exc})")


def _provenance(backend, jobs):
    rec = {"backend": backend.name, "jobs": [], "calibration": {}}
    try:
        rec["calibration"] = {
            "last_update_date": str(backend.properties().last_update_date)}
    except Exception as exc:
        rec["calibration"] = {"error": str(exc)}
    for j in jobs:
        try:
            m = j.metrics()
        except Exception:
            m = {}
        rec["jobs"].append({"job_id": j.job_id(), "metrics": m})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ibm19_provenance.json").write_text(json.dumps(rec, indent=1))
    print(f"wrote {OUT}/ibm19_provenance.json")
    print("check it with:")
    print(f"  python hardware/pw_drift_monitor.py --freshness "
          f"{OUT}/ibm19_provenance.json")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--analyze")
    ap.add_argument("--recover")
    ap.add_argument("--instance")
    ap.add_argument("--backend")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--shots", type=int, default=SHOTS)
    a = ap.parse_args()
    if a.preflight:
        preflight()
    elif a.dry:
        run_dry(a.shots)
    elif a.submit:
        run_submit(a.shots, a.backend, a.instance, a.force)
    elif a.recover:
        run_recover(a.recover, a.instance, a.shots)
    elif a.analyze:
        raw = json.loads(pathlib.Path(a.analyze).read_text())
        out = analyze(raw)
        dest = pathlib.Path(a.analyze).parent / "ibm19_results.json"
        dest.write_text(json.dumps(out, indent=1))
        print(f"\nwrote {dest}")
    else:
        ap.print_help()
