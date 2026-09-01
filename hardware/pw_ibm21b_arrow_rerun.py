#!/usr/bin/env python3
"""AQ-PAGE-WOOTTERS-IBM-21B -- the arrow re-run, with the right monotone.

WHY THIS EXISTS. IBM-21 surveyed 20 independent qubits and asked whether every
one GAINED entropy between the first and last delay. It failed, 18 of 20, and
the cause was a design error rather than a coding error. At millikelvin the
equilibrium state of a qubit is the GROUND state, and the ground state is PURE.
So entropy rises during relaxation and then FALLS back toward zero. Two
short-T1 qubits completed that round trip before the first sample and read as
flat. Every qubit in that run shows rise-then-fall; the eighteen that passed
did so only because the window ended while they were still climbing.

WHAT CHANGED. The monotone. Trace distance to the ground state cannot increase
under any completely positive trace-preserving map, so it is monotone in
exactly the process being measured. On the IBM-21 data it decreases for 20 of
20 -- but that reading was found AFTER seeing which gate broke, so it is
post-hoc and does not count. This run pre-registers it. The delays are also
log-spaced so fast-T1 qubits are caught mid-flight instead of inferred.

GATES, pre-registered. Let T[d][q] be trace distance to ground for qubit q at
delay d, readout-corrected. Let sd[q] be the bootstrap standard deviation of
T[last][q] - T[first][q] over 200 multinomial resamples.

  Gate 1  every step non-increasing: for every q and every consecutive pair,
          T[d_next][q] <= T[d][q] + 3*sd[q]
  Gate 2  every qubit clearly closer at the end:
          T[first][q] - T[last][q] > 5*sd[q]
  Gate 3  sign holds WITHOUT mitigation: gate 2 recomputed unmitigated
  Gate 4  drift across the job < 0.05

Gate 3 is the one that matters. A direction that appears only after readout
correction is a direction the correction produced.

DIAGNOSTIC, NOT GATED. Entropy at every delay, its peak, its endpoint, and
whether it returned. Most or all qubits are expected to return. This is
reported so the rise-and-fall is on the record; it is not a pass condition.

INTERPRETATION, FIXED IN ADVANCE. Passing means every surveyed qubit moves
monotonically toward the ground state and the direction is present before
readout correction. That is a shared arrow supplied by the refrigerator. It is
NOT gravity: no metric, potential or gravitational constant enters. It is NOT
the Page-Wootters arrow: those history states are exactly reversible, and what
is measured here lives in the apparatus. It is NOT evidence of entanglement
with any laboratory clock. Failing means the survey is not consistent with
monotone relaxation for at least one qubit, which must be reported, not
explained away.

  python hardware/pw_ibm21b_arrow_rerun.py --preflight
  python hardware/pw_ibm21b_arrow_rerun.py --dry
  python hardware/pw_ibm21b_arrow_rerun.py --submit
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

import numpy as np
from qiskit import QuantumCircuit, transpile

N_QUBITS = 20                      # surveyed in parallel; cost is flat in this
DELAYS_US = (0.0, 5.0, 10.0, 20.0, 40.0, 80.0, 160.0)
SETTINGS = ("X", "Y", "Z")
SHOTS = 4000
N_REF = 4
BOOTSTRAP = 200
ORDER_SEED = 21
OUT = pathlib.Path("results/hardware/ibm21b")


def entropy_from_bloch(r):
    """Von Neumann entropy, in bits, of a single qubit with Bloch length r."""
    r = float(np.clip(r, 0.0, 1.0))
    p = np.clip(np.array([(1 + r) / 2, (1 - r) / 2]), 1e-15, 1.0)
    return float(-(p * np.log2(p)).sum())


# --------------------------------------------------------------------------
# circuits
# --------------------------------------------------------------------------

def survey_circuit(n, delay_us, setting):
    """All n qubits in |+>, idle, then read in one Pauli basis."""
    qc = QuantumCircuit(n, n)
    qc.h(range(n))
    if delay_us > 0:
        qc.delay(int(round(delay_us * 1000)), range(n), unit="ns")
    if setting == "X":
        qc.h(range(n))
    elif setting == "Y":
        qc.sdg(range(n))
        qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def cal_circuit(n, excited):
    qc = QuantumCircuit(n, n)
    if excited:
        qc.x(range(n))
    qc.measure(range(n), range(n))
    return qc


def build_all(n=N_QUBITS):
    circs, idx = [], []
    for d in DELAYS_US:
        for s in SETTINGS:
            circs.append(survey_circuit(n, d, s))
            idx.append({"role": "survey", "delay": d, "setting": s})
    for ex in (False, True):
        circs.append(cal_circuit(n, ex))
        idx.append({"role": "cal", "excited": ex})
    for _ in range(N_REF):
        circs.append(survey_circuit(n, DELAYS_US[0], "X"))
        idx.append({"role": "ref"})
    perm = np.random.default_rng(ORDER_SEED).permutation(len(circs))
    circs = [circs[i] for i in perm]
    idx = [dict(idx[i], pos=int(p)) for p, i in enumerate(perm)]
    return circs, idx


# --------------------------------------------------------------------------
# analysis
# --------------------------------------------------------------------------

def marginals(counts, n):
    """<Z> for each qubit from one circuit's counts."""
    tot = sum(counts.values()) or 1
    z = np.zeros(n)
    for bits, c in counts.items():
        b = bits.replace(" ", "")
        for q in range(n):
            if q < len(b):
                z[q] += (1.0 if b[len(b) - 1 - q] == "0" else -1.0) * c
    return z / tot


def readout_rates(raw, n):
    """Per-qubit (P(0->1), P(1->0)) from the two calibration circuits."""
    up = dn = None
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") != "cal":
            continue
        m = marginals(c, n)
        if rec.get("excited"):
            dn = (1.0 - (-m)) / 2.0          # prepared 1, fraction read as 0
        else:
            up = (1.0 - m) / 2.0             # prepared 0, fraction read as 1
    return up, dn


def bloch_vector(raw, n, delay, mitigate=True, rng=None):
    """3 x n array of (X, Y, Z) expectations, optionally readout-corrected."""
    comp = {}
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") != "survey" or rec.get("delay") != delay:
            continue
        if rng is not None:
            k = list(c)
            pr = np.array([c[x] for x in k], dtype=float)
            c = dict(zip(k, rng.multinomial(int(pr.sum()), pr / pr.sum())))
        comp[rec["setting"]] = marginals(c, n)
    if not {"X", "Y", "Z"} <= set(comp):
        return None
    v = np.vstack([comp[s] for s in ("X", "Y", "Z")])
    if mitigate:
        up, dn = readout_rates(raw, n)
        if up is not None and dn is not None:
            # a measured <P> is scaled by (1 - up - dn) and offset by (dn - up)
            scale = np.clip(1.0 - up - dn, 1e-3, None)
            v = (v - (dn - up)[None, :]) / scale[None, :]
    return np.clip(v, -1.5, 1.5)


def bloch(raw, n, delay, mitigate=True, rng=None):
    """Bloch length per qubit at one delay."""
    v = bloch_vector(raw, n, delay, mitigate=mitigate, rng=rng)
    return None if v is None else np.linalg.norm(v, axis=0)


def trace_distance_to_ground(raw, n, delay, mitigate=True, rng=None):
    """Per-qubit trace distance to |0>, Bloch (0,0,1). Monotone under CPTP."""
    v = bloch_vector(raw, n, delay, mitigate=mitigate, rng=rng)
    if v is None:
        return None
    return np.linalg.norm(v - np.array([0.0, 0.0, 1.0])[:, None], axis=0) / 2.0


def analyze(raw, verbose=True):
    n = raw.get("n_qubits", N_QUBITS)
    layout = raw.get("layout") or list(range(n))
    rng = np.random.default_rng(21)

    T, T_raw, S = {}, {}, {}
    for d in DELAYS_US:
        t = trace_distance_to_ground(raw, n, d, mitigate=True)
        if t is None:
            continue
        T[d] = t
        T_raw[d] = trace_distance_to_ground(raw, n, d, mitigate=False)
        S[d] = np.array([entropy_from_bloch(x)
                         for x in bloch(raw, n, d, mitigate=True)])

    ds = sorted(T)
    first, last = ds[0], ds[-1]

    boots = []
    for _ in range(BOOTSTRAP):
        a = trace_distance_to_ground(raw, n, first, mitigate=True, rng=rng)
        b = trace_distance_to_ground(raw, n, last, mitigate=True, rng=rng)
        if a is None or b is None:
            continue
        boots.append(b - a)
    sd = np.std(np.vstack(boots), axis=0) if boots else np.full(n, np.nan)

    drop = T[first] - T[last]
    drop_raw = T_raw[first] - T_raw[last]

    steps_ok = np.ones(n, dtype=bool)
    for i in range(len(ds) - 1):
        steps_ok &= (T[ds[i + 1]] <= T[ds[i]] + 3 * sd)

    closer = drop > 5 * sd
    closer_raw = drop_raw > 5 * sd

    # diagnostic only: entropy rises and returns
    peak = np.max(np.vstack([S[d] for d in ds]), axis=0)
    returned = S[last] < peak - 0.02

    out = {"backend": raw.get("backend"), "layout": layout,
           "job_ids": raw.get("job_ids"), "shots": raw.get("shots"),
           "dry": raw.get("dry", False), "delays_us": list(ds),
           "monotone": "trace distance to ground state", "qubits": {}}
    for q in range(n):
        phys = layout[q] if q < len(layout) else q
        out["qubits"][str(phys)] = {
            "T": [float(T[d][q]) for d in ds],
            "T_first": float(T[first][q]), "T_last": float(T[last][q]),
            "drop": float(drop[q]), "drop_sd": float(sd[q]),
            "drop_raw": float(drop_raw[q]),
            "sigma": float(drop[q] / sd[q]) if sd[q] > 0 else float("nan"),
            "monotone_steps": bool(steps_ok[q]),
            "S": [float(S[d][q]) for d in ds],
            "S_peak": float(peak[q]), "S_last": float(S[last][q]),
            "S_returned": bool(returned[q])}

    if verbose:
        print(f"  {raw.get('backend')}  {len(raw['counts'])} circuits  "
              f"{n} qubits surveyed in parallel")
        print()
        print("  TRACE DISTANCE TO GROUND STATE (the pre-registered monotone)")
        print()
        head = "   qubit  " + "".join(f"{d:>8.0f}" for d in ds)
        print(head + "    drop   sigma  mono  raw")
        for q in range(n):
            phys = layout[q] if q < len(layout) else q
            row = "".join(f"{T[d][q]:8.4f}" for d in ds)
            sig = out["qubits"][str(phys)]["sigma"]
            print(f"    {phys:>4}  {row}  {drop[q]:+7.4f} {sig:7.1f}"
                  f"   {'y' if steps_ok[q] else 'N'}     "
                  f"{'y' if closer_raw[q] else 'N'}")

    drift = ref_drift(raw, n)
    g1 = bool(np.all(steps_ok))
    g2 = bool(np.all(closer))
    g3 = bool(np.all(closer_raw))
    g4 = bool(drift < 0.05)

    out["summary"] = {"n": n, "monotone_steps": int(np.sum(steps_ok)),
                      "closer_at_end": int(np.sum(closer)),
                      "closer_unmitigated": int(np.sum(closer_raw)),
                      "entropy_returned": int(np.sum(returned)), "drift": drift}
    out["gates"] = {
        "1 every step non-increasing": g1,
        "2 every qubit closer by 5 sd": g2,
        "3 holds without mitigation": g3,
        "4 drift below 5 percent": g4,
    }
    out["all_gates_pass"] = all(out["gates"].values())

    if verbose:
        print()
        print("  DIAGNOSTIC, NOT GATED -- entropy rises and returns")
        print(f"    qubits whose entropy peaked and came back down: "
              f"{int(np.sum(returned))} of {n}")
        print("    This is why the IBM-21 gate was the wrong quantity. At this")
        print("    temperature the resting state is pure, so entropy is not")
        print("    monotone; distance from equilibrium is.")
        print()
        print(f"  monotone at every step:        {int(np.sum(steps_ok))} of {n}")
        print(f"  closer at the end by 5 sd:     {int(np.sum(closer))} of {n}")
        print(f"  same WITHOUT mitigation:       {int(np.sum(closer_raw))} of {n}")
        print(f"  drift across the job:          {drift:.4f}")
        print()
        print("  GATES")
        for k, v in out["gates"].items():
            print(f"    {k:32s} {'PASS' if v else 'FAIL'}")
        print()
        print(f"  all gates pass: {out['all_gates_pass']}")
    return out


def ref_drift(raw, n):
    pts = [(r["pos"], float(np.mean(marginals(c, n))))
           for r, c in zip(raw["index"], raw["counts"]) if r.get("role") == "ref"]
    if len(pts) < 3:
        return float("nan")
    x = np.array([a for a, _ in pts], dtype=float)
    y = np.array([b for _, b in pts], dtype=float)
    x = (x - x.mean()) / max(x.std(), 1e-12)
    return abs(float(np.polyfit(x, y, 1)[0])) * 2.0


# --------------------------------------------------------------------------
# preflight + runners
# --------------------------------------------------------------------------

def preflight(verbose=True):
    circs, idx = build_all()
    ok = {}
    ok["circuit/index aligned"] = len(circs) == len(idx)
    ok["all three settings present"] = len(
        {r["setting"] for r in idx if r["role"] == "survey"}) == 3
    ok["delays span a decoherence time"] = max(DELAYS_US) >= 100.0
    ok["zero-delay reference present"] = 0.0 in DELAYS_US
    ok["calibration present"] = sum(1 for r in idx if r["role"] == "cal") == 2
    ok["drift references present"] = sum(
        1 for r in idx if r["role"] == "ref") == N_REF
    ok["order randomised"] = sorted(r["pos"] for r in idx) == list(range(len(idx)))
    ok["survey is single-qubit only"] = all(
        not any(g in c.count_ops() for g in ("cx", "cz", "ecr"))
        for c in circs)
    ok["cost flat in qubit count"] = len(circs) == (
        len(DELAYS_US) * len(SETTINGS) + 2 + N_REF)

    if verbose:
        print("PREFLIGHT")
        print()
        for k, v in ok.items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print(f"    circuits {len(circs)}, shots {len(circs) * SHOTS:,}, "
              f"qubits surveyed {N_QUBITS}")
        print(f"    delays (us): {list(DELAYS_US)}")
        print()
        if not all(ok.values()):
            sys.exit("preflight FAILED -- not submitting")
    return ok


def pick_qubits(backend, n=N_QUBITS):
    """The n qubits with the lowest readout error. No connectivity needed."""
    props = backend.properties() if hasattr(backend, "properties") else None
    nq = backend.num_qubits if hasattr(backend, "num_qubits") else 127
    scored = []
    for q in range(nq):
        e = 1e-2
        if props is not None:
            try:
                e = float(props.readout_error(q))
            except Exception:
                pass
        scored.append((e, q))
    scored.sort()
    return [q for _, q in scored[:n]]


def _service(instance=None):
    from qiskit_ibm_runtime import QiskitRuntimeService
    kw = {"channel": "ibm_quantum_platform"}
    if instance or os.environ.get("QISKIT_IBM_INSTANCE"):
        kw["instance"] = instance or os.environ["QISKIT_IBM_INSTANCE"]
    if os.environ.get("QISKIT_IBM_TOKEN"):
        kw["token"] = os.environ["QISKIT_IBM_TOKEN"]
    return QiskitRuntimeService(**kw)


def _jsonable(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    raise TypeError(f"not JSON serialisable: {type(o).__name__}")


def _write(raw, out, label=""):
    d = pathlib.Path(f"results/hardware/ibm21b{label}")
    d.mkdir(parents=True, exist_ok=True)
    clean = {k: v for k, v in raw.items() if not k.startswith("_")}
    d.joinpath("raw.json").write_text(
        json.dumps(clean, indent=1, default=_jsonable))
    d.joinpath("ibm21b_results.json").write_text(
        json.dumps(out, indent=1, default=_jsonable))
    print(f"\nwrote {d}/raw.json and ibm21b_results.json")


def run_dry(shots=SHOTS, n=None):
    """Validate the logic on few qubits; it does not depend on how many.

    Aer simulates the full register even though these circuits never entangle
    anything, so 20 qubits means a million amplitudes per shot and the dry run
    never finishes. Hardware has no such cost: the circuits are single-qubit
    throughout and the analysis is per-qubit and independent, so nothing about
    the logic changes with the count. The dry run therefore uses a handful and
    the submitted run uses the full survey.
    """
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    preflight()
    n = n or 5
    fake = FakeMarrakesh()
    qubits = pick_qubits(fake, n)
    circs, idx = build_all(n)
    tq = transpile(circs, backend=fake, optimization_level=1,
                   seed_transpiler=21, initial_layout=qubits)
    print(f"DRY RUN  {n} qubits (logic check; hardware uses "
          f"{N_QUBITS}): {qubits}")
    print(f"  {len(circs)} circuits, {len(circs)*shots:,} shots")
    print()
    res = AerSimulator.from_backend(fake).run(tq, shots=shots).result()
    analyze({"index": idx, "counts": [res.get_counts(i) for i in range(len(tq))],
             "shots": shots, "backend": f"{fake.name} (noise)",
             "layout": qubits, "n_qubits": n, "dry": True})


def run_submit(shots=SHOTS, backend_name=None, instance=None, force=False,
               label=""):
    from qiskit_ibm_runtime import SamplerV2
    d = pathlib.Path(f"results/hardware/ibm21b{label}")
    if d.exists() and any(d.iterdir()):
        sys.exit(f"refusing to overwrite a non-empty {d}")
    if not os.environ.get("QISKIT_IBM_TOKEN"):
        sys.exit("QISKIT_IBM_TOKEN not set")
    preflight()
    svc = _service(instance)
    be = svc.backend(backend_name) if backend_name else svc.least_busy(
        operational=True, simulator=False, min_num_qubits=N_QUBITS)
    try:
        st = be.status()
        op, msg = bool(getattr(st, "operational", True)), str(
            getattr(st, "status_msg", ""))
    except Exception as exc:
        op, msg = True, f"status query failed: {exc}"
    print(f"  {be.name}: operational={op} status={msg!r}")
    if (not op) or ("maintenance" in msg.lower()):
        if not force:
            sys.exit("ABORTING: backend not operational. Pass --force to override.")
        print("  --force: submitting anyway.")

    qubits = pick_qubits(be)
    circs, idx = build_all()
    tq = transpile(circs, backend=be, optimization_level=1,
                   seed_transpiler=21, initial_layout=qubits)
    print(f"  {len(circs)} circuits on {be.name}, {N_QUBITS} qubits "
          f"{qubits[:8]}..., {len(circs)*shots:,} shots")
    job = SamplerV2(mode=be).run(tq, shots=shots)
    print(f"  job {job.job_id()} submitted")
    res = job.result()
    raw = {"index": idx, "counts": [r.data.c.get_counts() for r in res],
           "shots": shots, "backend": be.name, "job_ids": [job.job_id()],
           "layout": qubits, "n_qubits": N_QUBITS}
    _write(raw, analyze(raw), label)
    _provenance(be, [job], label)


def _provenance(backend, jobs, label=""):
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
    d = pathlib.Path(f"results/hardware/ibm21b{label}")
    d.mkdir(parents=True, exist_ok=True)
    (d / "ibm21b_provenance.json").write_text(json.dumps(rec, indent=1))
    print(f"wrote {d}/ibm21b_provenance.json")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--analyze")
    ap.add_argument("--instance")
    ap.add_argument("--backend")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--label", default="")
    ap.add_argument("--shots", type=int, default=SHOTS)
    ap.add_argument("--qubits", type=int, default=None,
                    help="dry-run qubit count; hardware always uses N_QUBITS")
    a = ap.parse_args()
    if a.preflight:
        preflight()
    elif a.dry:
        run_dry(a.shots, a.qubits)
    elif a.submit:
        run_submit(a.shots, a.backend, a.instance, a.force, a.label)
    elif a.analyze:
        raw = json.loads(pathlib.Path(a.analyze).read_text())
        out = analyze(raw)
        dest = pathlib.Path(a.analyze).parent / "ibm21b_results.json"
        dest.write_text(json.dumps(out, indent=1, default=_jsonable))
        print(f"\nwrote {dest}")
    else:
        ap.print_help()
