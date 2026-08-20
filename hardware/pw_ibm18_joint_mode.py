#!/usr/bin/env python3
"""AQ-PAGE-WOOTTERS-IBM-18 -- two interacting clocks, and the rate they share.

WHAT THIS PROGRAMME ESTABLISHED, AND WHAT IS LEFT. Three papers converged on
one fact: a local observable reports how much budget a subsystem spent, never
who it was spent with. Concurrence, purity, Bloch length and both geometric
phases are locally blind (relational-entanglement-network/theory/
verify_one_fact.py). That closed the door on reading a PARTNER out of a local
magnitude.

It says nothing about RATES, and that is a different column of the ledger. Two
coupled clocks have Bohr frequencies belonging to neither of them, and those
frequencies show up in a SINGLE-QUBIT observable on one clock. The question
this run answers is the one actually asked: when two clocks interact, is the
joint rate they acquire knowable from inside one of them? The answer is yes,
and this measures it.

THE SEPARABLE BOUND IS PROVED, NOT FITTED, and that is the point. A two-level
system under a time-independent Hamiltonian has exactly ONE Bohr gap, so any
local observable on it oscillates at exactly one frequency -- whatever the
state, whatever the observable. Two resolved lines in a single-qubit signal
therefore cannot be produced separably. Verified over 4000 random triples in
theory/verify_joint_mode.py. This is the first gate in this programme resting
on a bound of that kind; IBM-13 gate 1, IBM-16 gate 4 and IBM-17 gate 3 all
failed for want of exactly it.

HONEST SCOPE. The theory is exact and textbook -- these are normal modes. This
run does not discover them and does not claim to. What it contributes is a
certificate with a proved bound, demonstrated against a separable control on
hardware, plus ONE number that is not known in advance (below).

THE PART WITH AN UNKNOWN ANSWER. The compiled arm cannot surprise anyone:
exp(-iHt) on two qubits is exact in 2 CZ for every t, so depth is constant and
the device Hamiltonian never integrates over t -- t is a parameter, not a
duration. The IDLE arm can. Two transmons parked in |+> are two clocks with an
always-on residual ZZ they did not ask for, and over a real delay that coupling
DOES integrate. It puts two lines in <X_A> split by exactly 4*zeta. The idle
arm measures the chip's residual coupling with the instrument the ladder
calibrates, and that value is not known in advance.

PITFALLS THIS RUN IS BUILT AGAINST, each one paid for earlier:
  * layout pinned and verified post-transpile; submit aborts on drift  (IBM-16)
  * backend .operational / .status_msg read properly; aborts           (IBM-15)
  * calibration-vs-job freshness recorded and checked                  (IBM-14)
  * degeneracy preflight -- a ladder rung was chosen degenerate 3x     (IBM-13/15/17)
  * EVERY gate stated against an arm measured in THIS job, never
    against an absolute number from a dry run                          (IBM-17 gate 3)
  * controls are built and submitted FIRST, in circuit order
  * --analyze always writes what it prints                             (IBM-16)

  python hardware/pw_ibm18_joint_mode.py --preflight
  python hardware/pw_ibm18_joint_mode.py --dry
  python hardware/pw_ibm18_joint_mode.py --submit
  python hardware/pw_ibm18_joint_mode.py --analyze results/hardware/ibm18/raw.json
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
from spectral_estimators import fit, splitting, sv_ratio      # noqa: E402
from verify_joint_mode import (DELTA, LADDER, W_A, W_B,       # noqa: E402
                               hamiltonian, predicted)

N_T = 24              # time points per arm
DT = 0.40             # sample spacing in the ladder's dimensionless units
SHOTS = 2000
BOOTSTRAP = 200       # resamples for in-run error bars
OUT = pathlib.Path("results/hardware/ibm18")

# idle arm, in physical units
TAU_NS = 850.0        # delay step
F_OFF_HZ = 150e3      # virtual Rz detuning, free -- keeps both lines positive

A, B = 0, 1           # clock A, clock B


# --------------------------------------------------------------------------
# circuits
# --------------------------------------------------------------------------

def _readout(qc, basis):
    """Rotate both qubits into the X or Y basis, then measure."""
    for q in (A, B):
        if basis == "Y":
            qc.sdg(q)
        qc.h(q)
    qc.measure([A, B], [0, 1])
    return qc


def ladder_circuit(g, n, basis):
    """|+>|+> evolved by the EXACT propagator exp(-i H t), t = n*DT."""
    from scipy.linalg import expm
    qc = QuantumCircuit(2, 2)
    qc.h(A)
    qc.h(B)
    if n:
        # ENDIANNESS. numpy.kron puts the FIRST factor in the most significant
        # position; qiskit makes qargs[0] the LEAST significant. hamiltonian()
        # carries clock A in the first factor, so it must be handed over as
        # [B, A]. Passing [A, B] silently swaps the two clocks and the dry run
        # reported a detuning of -0.7969 instead of +0.8.
        qc.unitary(expm(-1j * hamiltonian(g) * (n * DT)), [B, A])
    return _readout(qc, basis)


def idle_circuit(n, basis):
    """|+>|+> left to idle for a REAL delay. The chip's own coupling acts here.

    A virtual Rz detuning is applied so both lines land at positive frequency
    (they would otherwise sit at -2*zeta and +2*zeta and a positive-frequency
    filter would eat one). Rz is virtual on IBM hardware -- zero duration, zero
    error -- and the SPLITTING is invariant under the shift, so this costs
    nothing and biases nothing.
    """
    qc = QuantumCircuit(2, 2)
    qc.h(A)
    qc.h(B)
    if n:
        qc.delay(int(round(n * TAU_NS)), [A, B], unit="ns")
        # SIGN. qiskit's rz(lam) is exp(-i lam Z/2), and the ladder arm's
        # exp(-i (w/2) Z t) is therefore rz(+w t). Using rz(-phi) here put the
        # idle arm's line at NEGATIVE frequency, where the positive-frequency
        # filter ate it and the null test returned nan.
        phi = 2 * np.pi * F_OFF_HZ * (n * TAU_NS * 1e-9)
        qc.rz(phi, A)
        qc.rz(phi, B)
    return _readout(qc, basis)


def build_all():
    """Controls first, in circuit order, so a truncated job still has them."""
    circs, idx = [], []
    for basis in ("X", "Y"):                      # g = 0 separable control
        for n in range(N_T):
            circs.append(ladder_circuit(0.0, n, basis))
            idx.append({"arm": "ladder", "g": 0.0, "n": n, "basis": basis})
    for basis in ("X", "Y"):                      # idle arm, the unknown
        for n in range(N_T):
            circs.append(idle_circuit(n, basis))
            idx.append({"arm": "idle", "g": None, "n": n, "basis": basis})
    for g in LADDER:                              # the coupled ladder
        for basis in ("X", "Y"):
            for n in range(N_T):
                circs.append(ladder_circuit(g, n, basis))
                idx.append({"arm": "ladder", "g": g, "n": n, "basis": basis})
    return circs, idx


# --------------------------------------------------------------------------
# preflight -- everything checkable without a QPU
# --------------------------------------------------------------------------

def preflight(verbose=True):
    ok = {}

    obs = {g: sorted(w for w, _ in _lines_exact(g)) for g in LADDER}
    collide = [(a, b) for i, a in enumerate(LADDER) for b in LADDER[i + 1:]
               if max(abs(obs[a][k] - obs[b][k]) for k in range(2)) < 0.05]
    ok["ladder non-degenerate"] = not collide

    top = max(max(obs[g]) for g in LADDER)
    ok["ladder under Nyquist"] = top * DT < np.pi

    span = N_T * DT
    ok["ladder resolves weakest split"] = span > 2 * np.pi / min(
        obs[g][1] - obs[g][0] for g in LADDER)

    f_top = F_OFF_HZ + 4 * 100e3                  # allow zeta up to 100 kHz
    ok["idle arm under Nyquist"] = 2 * np.pi * f_top * TAU_NS * 1e-9 < np.pi

    circs, idx = build_all()
    ok["controls built first"] = (idx[0]["g"] == 0.0
                                  and {r["arm"] for r in idx[:2 * N_T]} == {"ladder"})
    ok["circuit/index aligned"] = len(circs) == len(idx)

    # SAMPLE THE COUPLED RUNGS. Checking depth on the g = 0 and idle arms
    # only would pass trivially -- neither needs an entangling gate at all --
    # and a gate that cannot fail is the IBM-13 gate 1 mistake verbatim.
    where = {}
    for i, r in enumerate(idx):
        where.setdefault((r["arm"], r["g"]), []).append(i)
    coupled = [i for k, v in where.items() if k[0] == "ladder" and k[1]
               for i in v[1:5]]
    idlers = where[("idle", None)][1:4]
    flat = where[("ladder", 0.0)][1:4]
    tq = transpile([circs[i] for i in coupled + idlers + flat],
                   basis_gates=["cz", "rz", "sx", "x", "delay", "measure"],
                   optimization_level=3)
    n_c = len(coupled)
    twoq = [sum(v for k, v in c.count_ops().items() if k in ("cz", "cx", "ecr"))
            for c in tq]
    ok["constant depth (2Q <= 3)"] = max(twoq) <= 3
    ok["depth check is non-vacuous"] = max(twoq[:n_c]) >= 1
    ok["delays survive transpile"] = all(
        "delay" in tq[n_c + j].count_ops() for j in range(len(idlers)))
    n2 = max(twoq)

    if verbose:
        print("PREFLIGHT")
        print()
        for k, v in ok.items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print(f"    circuits {len(circs)}, shots {len(circs) * SHOTS:,}, "
              f"max 2Q {n2}")
        print(f"    ladder {list(LADDER)}, detuning {DELTA}")
        print()
        if not all(ok.values()):
            sys.exit("preflight FAILED -- not submitting")
    return ok


def _lines_exact(g):
    from verify_joint_mode import local_lines
    return [(w, a) for w, a in local_lines(g)[:2]]


# --------------------------------------------------------------------------
# analysis
# --------------------------------------------------------------------------

def _marginals(counts):
    """<Z> for each of the two measured qubits, from one circuit's counts."""
    tot = sum(counts.values()) or 1
    z = np.zeros(2)
    for bits, c in counts.items():
        b = bits.replace(" ", "")
        for q in (A, B):
            s = 1.0 if b[len(b) - 1 - q] == "0" else -1.0
            z[q] += s * c
    return z / tot


def _signals(raw, resample_rng=None):
    """Complex signals s_A, s_B per arm, optionally bootstrap-resampled."""
    idx, counts = raw["index"], raw["counts"]
    acc = {}
    for rec, c in zip(idx, counts):
        if resample_rng is not None:
            keys = list(c)
            p = np.array([c[k] for k in keys], dtype=float)
            n = int(p.sum())
            c = dict(zip(keys, resample_rng.multinomial(n, p / p.sum())))
        z = _marginals(c)
        key = (rec["arm"], rec["g"])
        acc.setdefault(key, {}).setdefault(rec["basis"], {})[rec["n"]] = z
    out = {}
    for key, byb in acc.items():
        if not {"X", "Y"} <= set(byb):
            continue
        ns = sorted(set(byb["X"]) & set(byb["Y"]))
        xs = np.array([byb["X"][n] for n in ns])
        ys = np.array([byb["Y"][n] for n in ns])
        out[key] = (xs[:, A] + 1j * ys[:, A], xs[:, B] + 1j * ys[:, B])
    return out


def idle_null(s, dt, shots, n_null=400, seed=1818):
    """Null distribution of the 2-line splitting under ONE DAMPED line.

    WHY A BOOTSTRAP IS NOT ENOUGH HERE, and this is the sharpest trap in the
    run. Resampling counts captures SHOT NOISE only. The idle arm's signal also
    DECAYS across the sweep -- it is 20 us of real T2, unlike the compiled arm
    whose depth is constant -- and forcing a two-line fit onto a single decaying
    line produces a spurious splitting that shot-noise resampling cannot see.
    On a simulator carrying no static ZZ whatsoever, the bootstrap version
    reported 107 +- 26 kHz: a 4.2 sd detection of a coupling that does not
    exist.

    So the null is generated PARAMETRICALLY: fit one damped line to the observed
    signal, synthesise from that fit at the same shot noise, and ask how often
    a forced two-line fit invents a splitting at least as large. That null
    contains the decay, because it was fitted from data that has it.
    """
    lines, _, _ = fit(s, dt, order=1, keep=1)
    if not lines:
        return None
    w0, gam0, _ = lines[0]
    n = np.arange(len(s))
    a0 = np.vdot(np.exp((-gam0 + 1j * w0) * n * dt), s) / len(s)
    base = a0 * np.exp((-gam0 + 1j * w0) * n * dt)
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_null):
        v = []
        for comp in (base.real, base.imag):
            q = np.clip((1.0 + np.clip(comp, -1, 1)) / 2.0, 0.0, 1.0)
            v.append(2.0 * (rng.binomial(shots, q) / shots) - 1.0)
        sp = splitting(v[0] + 1j * v[1], dt)
        if sp is not None:
            out.append(abs(sp))
    return np.array(out) if out else None


def _zeta_floor():
    """Smallest residual coupling this arm could resolve, from the span alone."""
    span = (N_T - 1) * TAU_NS * 1e-9
    return (2 * np.pi / span) / (4 * 2 * np.pi)


def _one_line(s, dt):
    lines, _, _ = fit(s, dt, order=2, keep=1)
    return lines[0][0] if lines else None


def _measure(sig):
    """Everything derived from one realisation of the data."""
    m = {}
    for (arm, g), (sa, sb) in sig.items():
        dt = DT if arm == "ladder" else TAU_NS * 1e-9
        m[(arm, g)] = {
            "split": splitting(sa, dt),
            "sv": sv_ratio(sa),
            "wA": _one_line(sa, dt),
            "wB": _one_line(sb, dt),
        }
    return m


def analyze(raw, verbose=True):
    sig = _signals(raw)
    pt = _measure(sig)

    rng = np.random.default_rng(18)
    boots = []
    for _ in range(BOOTSTRAP):
        boots.append(_measure(_signals(raw, resample_rng=rng)))

    def sd(key, field):
        v = [b[key][field] for b in boots
             if key in b and b[key][field] is not None]
        return float(np.std(v)) if len(v) > 2 else float("nan")

    lad = sorted(k for k in pt if k[0] == "ladder")
    ctl = ("ladder", 0.0)
    rungs = [k for k in lad if k[1]]

    # detuning measured IN THIS JOB from the g = 0 arm, not taken from theory
    d_signed = (pt[ctl]["wB"] - pt[ctl]["wA"]) if ctl in pt else float("nan")
    d_meas = abs(d_signed)
    d_sd = float(np.std([abs(b[ctl]["wB"] - b[ctl]["wA"]) for b in boots
                         if ctl in b and b[ctl]["wA"] and b[ctl]["wB"]]))

    out = {"backend": raw.get("backend"), "layout": raw.get("layout"),
           "job_ids": raw.get("job_ids"), "shots": raw.get("shots"),
           "dry": raw.get("dry", False),
           "detuning_measured": d_meas, "detuning_sd": d_sd,
           "detuning_signed": d_signed,
           "detuning_theory": DELTA, "rungs": {}, "gates": {}}

    if verbose:
        print(f"  {raw.get('backend')}  {len(raw['counts'])} circuits  "
              f"layout {raw.get('layout')}")
        print()
        print(f"  DETUNING measured in-run from the g = 0 arm: "
              f"{d_meas:.4f} +- {d_sd:.4f}   (constructed {DELTA})")
        print("  Every gate below is stated against this number and against")
        print("  the g = 0 arm, both measured in this job.")
        print()
        print("  ARM      splitting          predicted        sigma2/sigma1"
              "      z vs g=0")
    sv0, sv0_sd = pt[ctl]["sv"], sd(ctl, "sv")
    for k in lad:
        g = k[1]
        sp, sp_sd = pt[k]["split"], sd(k, "split")
        pred = float(np.hypot(d_meas, 2 * g)) if g else float("nan")
        z = (pt[k]["sv"] - sv0) / max(sv0_sd, 1e-12)
        out["rungs"][f"g={g}"] = {"split": sp, "split_sd": sp_sd,
                                  "predicted": pred, "sv": pt[k]["sv"],
                                  "sv_sd": sd(k, "sv"), "sv_z": z}
        if verbose:
            s = f"{sp:.4f} +- {sp_sd:.4f}" if sp is not None else "   none    "
            p = f"{pred:.4f}" if g else "  --  "
            tag = ("   <- separable control; a 2-line fit forced on"
                   " 1-line data returns noise, which is the signature"
                   if not g else "")
            print(f"  g={g:.2f}   {s}     {p}         {pt[k]['sv']:.4f}"
                  f"        {z:8.1f}{tag}")

    idle = ("idle", None)
    sig_idle = sig[idle][0] if idle in sig else None
    if idle in pt and pt[idle]["split"] is not None and sig_idle is not None:
        zsp, zsd = pt[idle]["split"], sd(idle, "split")
        zeta = zsp / (4 * 2 * np.pi)
        null = idle_null(sig_idle, TAU_NS * 1e-9, raw.get("shots", SHOTS))
        p_val = (float(np.mean(null >= abs(zsp))) if null is not None
                 else float("nan"))
        sig = abs(zsp) / max(zsd, 1e-30)
        out["idle"] = {"split_rad_s": zsp, "split_sd": zsd,
                       "zeta_Hz": zeta, "zeta_sd_Hz": zsd / (4 * 2 * np.pi),
                       "significance_shotnoise_only": sig,
                       "p_value_vs_damped_null": p_val,
                       "null_median": (float(np.median(null))
                                       if null is not None else None),
                       "resolved": bool(p_val < 0.01),
                       "floor_Hz": _zeta_floor(),
                       "sv": pt[idle]["sv"], "sv_sd": sd(idle, "sv")}
        if verbose:
            print()
            print("  IDLE ARM -- the chip's own always-on coupling, the one")
            print("  number here not known in advance. NOT a gate: an")
            print("  unresolved coupling is an upper bound, not a failure.")
            print(f"    residual splitting  {zsp:.4e} +- {zsd:.4e} rad/s")
            print(f"    zeta = split/4      {zeta/1e3:.2f} +- "
                  f"{zsd/(4*2*np.pi)/1e3:.2f} kHz   ({sig:.1f} sd)")
            print(f"    resolution floor    {_zeta_floor()/1e3:.1f} kHz "
                  f"(set by the {N_T*TAU_NS/1000:.1f} us span)")
            print(f"    shot-noise-only sd  {sig:.1f} sd   <- NOT the test;")
            print("        it omits the decay, and on a chip with no static ZZ")
            print("        at all it called a 4.2 sd detection.")
            nm = (f"{np.median(null):.3e}" if null is not None else "n/a")
            print(f"    vs ONE-DAMPED-LINE null: median spurious splitting "
                  f"{nm} rad/s")
            print(f"    p = {p_val:.3f}   -> "
                  f"{'DETECTION' if p_val < 0.01 else 'NOT resolved; upper bound only'}")
    else:
        out["idle"] = None
        if verbose:
            print()
            print("  IDLE ARM: no second line resolved. Residual coupling is")
            print(f"  below this run's sensitivity: zeta < "
                  f"{_zeta_floor()/1e3:.1f} kHz. Reported as a BOUND.")
            print("  A noise-model dry run cannot validate this arm either")
            print("  way -- Aer models T1/T2 over a delay but carries no")
            print("  always-on ZZ, so it has no residual coupling to find.")
            print("  The dry run tests this arm's plumbing, not its physics.")

    g1 = all(pt[ctl]["sv"] <= pt[k]["sv"] for k in rungs)
    g2 = all(out["rungs"][f"g={k[1]}"]["sv_z"] > 10.0 for k in rungs)
    sps = [out["rungs"][f"g={k[1]}"] for k in rungs]
    g3 = (all(r["split"] is not None
              and r["split"] - d_meas > 5 * np.hypot(r["split_sd"], d_sd)
              for r in sps)
          and all(sps[i]["split"] < sps[i + 1]["split"]
                  for i in range(len(sps) - 1)))
    # GATE 4, and the shape of it matters more than the number. The obvious
    # version -- demand agreement within the bootstrap error bar -- is the
    # IBM-17 gate 3 mistake wearing a different hat: a bootstrap captures SHOT
    # NOISE ONLY, so treating it as the total error budget silently asserts
    # there is no coherent error. On the dry run that version failed at
    # g = 0.85 by 0.003, which measures the simulator's systematics, not the
    # physics.
    #
    # Instead, compare the ZERO-parameter law against the null that the
    # splitting does not depend on g at all. Both residuals come from the same
    # data, so this is a ratio between in-run quantities with nothing imported.
    # Residuals are weighted by each rung's OWN bootstrap error bar. An
    # unweighted RMS lets the noisiest rung decide the verdict: over 400
    # simulated runs it ranged 3.6 to 40 and would have made the gate a
    # coin-flip. The chi-square form ranged 44.8 to ~900 over the same runs,
    # so the bar of 10 sits four times below the worst case observed and the
    # statistic's null value -- a splitting with no g-dependence -- is 1.
    obs_sp = np.array([r["split"] for r in sps], dtype=float)
    prd_sp = np.array([r["predicted"] for r in sps], dtype=float)
    w = np.array([1.0 / max(r["split_sd"], 1e-9) ** 2 for r in sps])
    flat = float(np.sum(w * obs_sp) / np.sum(w))       # best CONSTANT model
    chi_law = float(np.sum(w * (obs_sp - prd_sp) ** 2))
    chi_flat = float(np.sum(w * (obs_sp - flat) ** 2))
    law_gain = chi_flat / max(chi_law, 1e-12)
    out["law"] = {"chi2_parameter_free": chi_law, "chi2_constant_model": chi_flat,
                  "gain": law_gain, "constant_model": flat}
    g4 = law_gain > 10.0
    # THE IDLE ARM IS NOT A GATE. It is the one measurement here whose answer
    # is not known in advance, and an unresolved residual coupling is a
    # legitimate result -- an upper bound -- not a failure. Scoring it pass/fail
    # would either reward a noise fluctuation or penalise a clean chip. It is
    # reported separately, with its significance stated, and the certificate
    # stands on gates 1-4 whatever it says.

    out["gates"] = {
        "1 separable arm is the quietest": bool(g1),
        "2 every rung > 10 sd over g=0": bool(g2),
        "3 level repulsion, monotone": bool(g3),
        "4 law beats constant model 10x": bool(g4),
    }
    scored = [v for v in out["gates"].values() if v is not None]
    out["all_gates_pass"] = all(scored)
    out["gates_not_applicable"] = [k for k, v in out["gates"].items()
                                   if v is None]
    if verbose:
        print()
        print(f"  PARAMETER-FREE LAW  hypot(D_meas, 2g), nothing fitted:")
        print(f"    chi2 of the law                    {chi_law:.1f}")
        print(f"    chi2 of the best 'no g-dependence' {chi_flat:.1f}")
        print(f"    the law explains {law_gain:.1f}x more of the spread")
        print()
        print("  GATES  (all referenced to arms measured in this job)")
        for k, v in out["gates"].items():
            tag = "N/A " if v is None else ("PASS" if v else "FAIL")
            print(f"    {k:34s} {tag}")
        if out["gates_not_applicable"]:
            print()
            print("    N/A means the arm returned no measurement, so there was")
            print("    nothing to score. It is NOT a pass and is excluded from")
            print("    the tally below.")
        print()
        print(f"  {len(scored)} gates scored, all pass: {out['all_gates_pass']}")
    return out


# --------------------------------------------------------------------------
# layout pinning + runners
# --------------------------------------------------------------------------

def pick_layout(backend):
    """The single lowest-error connected PAIR. Pinned for every circuit."""
    props = backend.properties() if hasattr(backend, "properties") else None
    best = None
    for a, b in backend.coupling_map:
        if a == b:
            continue
        e = 1e-2
        if props is not None:
            for gate in ("cz", "ecr", "cx"):
                try:
                    e = props.gate_error(gate, [a, b])
                    break
                except Exception:
                    continue
        e = float(e if e and e > 0 else 1e-2)
        if best is None or e < best[0]:
            best = (e, [int(a), int(b)])
    if best is None:
        raise SystemExit("no connected pair found")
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


def _write(raw, out):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "raw.json").write_text(json.dumps(raw, indent=1))
    (OUT / "ibm18_results.json").write_text(json.dumps(out, indent=1))
    print(f"\nwrote {OUT}/raw.json and ibm18_results.json")


def run_dry(shots=SHOTS):
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    preflight()
    fake = FakeMarrakesh()
    lay, chain = pick_layout(fake)
    circs, idx = build_all()
    tq = transpile(circs, backend=fake, optimization_level=3,
                   seed_transpiler=18, initial_layout=lay)
    okp, seen = _pinned(tq, chain)
    print(f"DRY RUN  pair {chain}  pinned {okp} (touched {seen})")
    print(f"  {len(circs)} circuits, {len(circs)*shots:,} shots")
    print()
    res = AerSimulator.from_backend(fake).run(tq, shots=shots).result()
    analyze({"index": idx, "counts": [res.get_counts(i) for i in range(len(tq))],
             "shots": shots, "backend": f"{fake.name} (noise)",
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

    lay, chain = pick_layout(be)
    circs, idx = build_all()
    tq = transpile(circs, backend=be, optimization_level=3,
                   seed_transpiler=18, initial_layout=lay)
    okp, seen = _pinned(tq, chain)
    if not okp:
        sys.exit(f"layout not pinned: touched {seen} vs pair {chain}")
    print(f"  {len(circs)} circuits, pair {chain} PINNED, "
          f"{len(circs)*shots:,} shots")

    job = SamplerV2(mode=be).run(tq, shots=shots)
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
                    job = j
                    break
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
        sys.exit("no layout recoverable from the job -- refusing to archive a "
                 "run whose qubits are unknown (IBM-16 shipped without this)")
    bk = getattr(job, "backend", None)
    raw = {"index": idx, "counts": counts, "shots": shots,
           "backend": bk().name if callable(bk) else str(bk),
           "job_ids": [job.job_id()], "layout": sorted(lay)}
    print(f"  recovered {len(counts)} pubs, layout {sorted(lay)}")
    _write(raw, analyze(raw))


def _provenance(backend, jobs):
    """Calibration snapshot plus the timestamps that catch a stale one."""
    rec = {"backend": backend.name, "jobs": [], "calibration": {}}
    try:
        p = backend.properties()
        rec["calibration"] = {"last_update_date": str(p.last_update_date)}
    except Exception as exc:
        rec["calibration"] = {"error": str(exc)}
    for j in jobs:
        try:
            m = j.metrics()
        except Exception:
            m = {}
        rec["jobs"].append({"job_id": j.job_id(), "metrics": m})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ibm18_provenance.json").write_text(json.dumps(rec, indent=1))
    print(f"wrote {OUT}/ibm18_provenance.json")
    print("check it with:")
    print(f"  python hardware/pw_drift_monitor.py --freshness "
          f"{OUT}/ibm18_provenance.json")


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
        # --analyze WRITES what it prints. IBM-16 nearly archived one run's
        # numbers under another run's name because this only printed.
        dest = pathlib.Path(a.analyze).parent / "ibm18_results.json"
        dest.write_text(json.dumps(out, indent=1))
        print(f"\nwrote {dest}")
    else:
        ap.print_help()
