#!/usr/bin/env python3
"""AQ-PAGE-WOOTTERS-IBM-21 -- does every clock's entropy run the same way?

THE QUESTION, AND WHY IT IS NOT ALREADY ANSWERED. The archive contains exactly
one clean measurement of entropy increasing: one prepared state, tomographed
before and after a 20 microsecond idle, purity falling 0.9369 to 0.5890. That is
the arrow, measured, and it is a single data point. The plentiful alternative,
readout asymmetry, cannot carry the claim because it mixes relaxation toward the
ground state, which is directional, with discrimination error, which is
symmetric by construction. One qubit in the archive is symmetric to four decimal
places and there is no way to tell from that measure whether it is relaxing.

So the question "does every clock's entropy run the same way" is open, and it is
open for want of a survey rather than for want of an idea.

WHAT THIS RUN DOES. Prepares many independent qubits in the same superposition,
lets them idle for a series of real delays, and reconstructs each one's state at
every delay. That gives an entropy trajectory per qubit, measured separately,
all in the same job under the same calibration.

WHY IT IS CHEAP. The qubits are independent, so one circuit measures all of them
at once. Three measurement settings times a handful of delays is the whole
experiment. The cost does not grow with the number of qubits surveyed, which is
what makes a distribution affordable where the archive has a single point.

WHAT "SAME DIRECTION" MEANS HERE, stated precisely because the loose version is
not measurable. Entropy is a scalar. It has no direction in state space, no
angle, and nothing to be perpendicular to. What is comparable between two clocks
is the SIGN OF ITS RATE. Every qubit gaining entropy means every clock's arrow
points the same way, and that is a well-posed question with a number attached.

WHAT A NULL WOULD LOOK LIKE, so that passing means something. If some qubits
gained entropy and others lost it over the same interval, there would be no
shared arrow. If all gained, there is one, and its size is the distribution this
run produces.

WHAT IT IS NOT. Not gravity. No metric, potential or gravitational constant
enters, and the direction measured is set by a refrigerator colder than the
qubit splitting. Not the Page-Wootters arrow either: the history-state
construction in the other runs is exactly reversible, and what is measured here
lives in the apparatus. This run says whether the apparatus agrees with itself.

  python hardware/pw_ibm21_entropy_arrow.py --preflight
  python hardware/pw_ibm21_entropy_arrow.py --dry
  python hardware/pw_ibm21_entropy_arrow.py --submit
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
DELAYS_US = (0.0, 25.0, 50.0, 100.0, 175.0)
SETTINGS = ("X", "Y", "Z")
SHOTS = 4000
N_REF = 4
BOOTSTRAP = 200
ORDER_SEED = 21
OUT = pathlib.Path("results/hardware/ibm21")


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


def bloch(raw, n, delay, mitigate=True, rng=None):
    """Bloch length per qubit at one delay, optionally readout-corrected."""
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
    return np.linalg.norm(np.clip(v, -1.5, 1.5), axis=0)


def analyze(raw, verbose=True):
    n = raw.get("n_qubits", N_QUBITS)
    layout = raw.get("layout") or list(range(n))
    rng = np.random.default_rng(21)

    curves, curves_raw = {}, {}
    for d in DELAYS_US:
        b = bloch(raw, n, d, mitigate=True)
        br = bloch(raw, n, d, mitigate=False)
        if b is None:
            continue
        curves[d] = np.array([entropy_from_bloch(x) for x in b])
        curves_raw[d] = np.array([entropy_from_bloch(x) for x in br])

    ds = sorted(curves)
    first, last = ds[0], ds[-1]
    dS = curves[last] - curves[first]
    dS_raw = curves_raw[last] - curves_raw[first]

    boots = []
    for _ in range(BOOTSTRAP):
        a = bloch(raw, n, first, mitigate=True, rng=rng)
        b = bloch(raw, n, last, mitigate=True, rng=rng)
        if a is None or b is None:
            continue
        boots.append(np.array([entropy_from_bloch(x) for x in b])
                     - np.array([entropy_from_bloch(x) for x in a]))
    sd = np.std(np.vstack(boots), axis=0) if boots else np.full(n, np.nan)

    out = {"backend": raw.get("backend"), "layout": layout,
           "job_ids": raw.get("job_ids"), "shots": raw.get("shots"),
           "dry": raw.get("dry", False), "delays_us": list(ds),
           "qubits": {}}
    for q in range(n):
        out["qubits"][str(layout[q] if q < len(layout) else q)] = {
            "S_first": float(curves[first][q]), "S_last": float(curves[last][q]),
            "dS": float(dS[q]), "dS_sd": float(sd[q]),
            "dS_raw": float(dS_raw[q]),
            "sigma": float(dS[q] / sd[q]) if sd[q] > 0 else float("nan")}

    if verbose:
        print(f"  {raw.get('backend')}  {len(raw['counts'])} circuits  "
              f"{n} qubits surveyed in parallel")
        print()
        print(f"  entropy at {first:.0f} us versus {last:.0f} us, per qubit")
        print()
        print("   qubit    S first   S last    dS       sigma   raw dS   agree?")
        for q in range(n):
            phys = layout[q] if q < len(layout) else q
            agree = (dS[q] > 0) == (dS_raw[q] > 0)
            print(f"    {phys:>4}    {curves[first][q]:.4f}   "
                  f"{curves[last][q]:.4f}  {dS[q]:+.4f}  {out['qubits'][str(phys)]['sigma']:7.1f}"
                  f"  {dS_raw[q]:+.4f}   {'yes' if agree else 'NO'}")

    rising = int(np.sum(dS > 0))
    sig = int(np.sum((dS > 0) & (dS > 5 * sd)))
    agree = int(np.sum((dS > 0) == (dS_raw > 0)))
    drift = ref_drift(raw, n)

    out["summary"] = {"n": n, "rising": rising, "significant": sig,
                      "sign_agrees_unmitigated": agree, "drift": drift}
    g1 = rising == n
    g2 = sig == n
    g3 = agree == n
    g4 = bool(drift < 0.05)
    out["gates"] = {
        "1 every qubit gains entropy": bool(g1),
        "2 every gain exceeds 5 sd": bool(g2),
        "3 sign holds without mitigation": bool(g3),
        "4 drift below 5 percent": g4,
    }
    out["all_gates_pass"] = all(out["gates"].values())

    if verbose:
        print()
        print(f"  gaining entropy:            {rising} of {n}")
        print(f"  gaining by more than 5 sd:  {sig} of {n}")
        print(f"  same sign without readout correction: {agree} of {n}")
        print(f"  drift across the job:       {drift:.4f}")
        print()
        print("  GATES")
        for k, v in out["gates"].items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print("  Gate 3 is the one that matters most. If the direction only")
        print("  appears after readout correction, the correction is producing")
        print("  it. The archive already showed readout asymmetry is a")
        print("  contaminated measure, so the raw sign has to stand on its own.")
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
    d = pathlib.Path(f"results/hardware/ibm21{label}")
    d.mkdir(parents=True, exist_ok=True)
    clean = {k: v for k, v in raw.items() if not k.startswith("_")}
    d.joinpath("raw.json").write_text(
        json.dumps(clean, indent=1, default=_jsonable))
    d.joinpath("ibm21_results.json").write_text(
        json.dumps(out, indent=1, default=_jsonable))
    print(f"\nwrote {d}/raw.json and ibm21_results.json")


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
    d = pathlib.Path(f"results/hardware/ibm21{label}")
    d.mkdir(parents=True, exist_ok=True)
    (d / "ibm21_provenance.json").write_text(json.dumps(rec, indent=1))
    print(f"wrote {d}/ibm21_provenance.json")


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
        dest = pathlib.Path(a.analyze).parent / "ibm21_results.json"
        dest.write_text(json.dumps(out, indent=1, default=_jsonable))
        print(f"\nwrote {dest}")
    else:
        ap.print_help()
