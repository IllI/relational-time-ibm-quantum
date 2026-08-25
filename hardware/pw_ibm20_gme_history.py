#!/usr/bin/env python3
"""AQ-PAGE-WOOTTERS-IBM-20 -- is the history state genuinely tripartite?

WHY THIS RUN AND NOT ANOTHER. The program's negative result is complete for
correlation MAGNITUDES: pairwise concurrence, purity, Bloch length, the
clock-marginal witness and both geometric phases sit on one conserved budget,
and the 3-tangle cannot escape it because the 3-tangle IS that budget's
remainder. Asking for a new shared magnitude is malformed and was retired.

This asks a different kind of question. Not "does some quantity escape the
budget" but "which class of physical states can reproduce the data at all".
Those are different boundaries. A laptop simulates a Bell pair's statistics
perfectly and the pair is still not separable; efficient simulability is a
statement about computational complexity, separability is a statement about
physical-state identifiability. This run measures the second.

THE CLAIM. A Page-Wootters history state couples a clock to a system whose two
halves interact with each other. If that state is genuinely tripartite
entangled, the temporal correlation CANNOT be split off from the system's
internal entanglement -- there is no clock-versus-system split, and no other
split, that reproduces it. The history state is one object rather than a clock
attached to a separately entangled pair.

THE CEILING IS A THEOREM, NOT A FITTED NUMBER. For a pure target |psi>, every
biseparable state obeys

    <psi| rho |psi>  <=  max over bipartitions M of lambda_max(rho_M)

(Bourennane et al., PRL 92, 087902, 2004; Guhne & Toth, Phys. Rep. 474, 1,
2009). IBM-4 and IBM-10 used this with two parties; here the parties go from
two to three and nothing else changes. Checked adversarially over 40 000 random
biseparable states in theory/verify_gme_history.py: none beat the ceiling.

THE LADDER CARRIES ITS OWN NEGATIVE CONTROL. The ceiling moves with the
coupling angle, and at theta = pi the evolution is exp(-i pi Z_A Z_B) = -I, so
the history state collapses to a product, the ceiling rises to exactly 1, and
certification becomes impossible BY CONSTRUCTION. A run that "certifies" there
has a broken analysis, not a discovery. A second control -- clock in a product
with a Bell pair -- carries real entanglement and must also refuse, which is
what separates "detects genuine tripartite entanglement" from merely
"detects entanglement".

  python hardware/pw_ibm20_gme_history.py --preflight
  python hardware/pw_ibm20_gme_history.py --dry
  python hardware/pw_ibm20_gme_history.py --submit
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import pathlib
import sys

import numpy as np
from qiskit import QuantumCircuit, transpile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "theory"))
from verify_gme_history import (bisep_bound, history_state,      # noqa: E402
                                pauli_decomposition)

SHOTS = 4000
LADDER = (0.25, 0.50, 0.75, 1.00)     # theta / pi
BOOTSTRAP = 200
N_REF = 10
ORDER_SEED = 20
OUT = pathlib.Path("results/hardware/ibm20")

# Wire map. The Pauli labels are written clock-first, and qiskit's bitstring
# reads q2 q1 q0 left to right, so putting the clock on the HIGHEST-index wire
# makes label position i address bitstring position i with no reindexing.
# Getting this backwards gave an overlap of 0.25 instead of 1.0 in design.
CLK, SYS_A, SYS_B = 2, 1, 0


def target(theta_over_pi):
    return history_state("ZZ", theta_over_pi * np.pi, d=2)


def ceiling(theta_over_pi):
    return bisep_bound(target(theta_over_pi), (2, 2, 2))[0]


def settings_for(theta_over_pi):
    return pauli_decomposition(target(theta_over_pi))


# --------------------------------------------------------------------------
# circuits
# --------------------------------------------------------------------------

def prep_history(qc, theta):
    """|Psi> = (|0>_C |++> + |1>_C exp(-i theta Z_A Z_B)|++>) / sqrt 2.

    CX(A,B) conjugates Z_B into Z_A Z_B, so a controlled-Rz(2 theta) on B
    between two CX gates is exactly controlled-exp(-i theta Z_A Z_B). No phase
    correction is needed -- adding one in the design draft put a spurious
    relative phase of theta between the branches and drove the overlap to
    cos^2(theta/2).
    """
    qc.h(CLK)
    qc.h(SYS_A)
    qc.h(SYS_B)
    qc.cx(SYS_A, SYS_B)
    qc.rz(theta, SYS_B)
    qc.cx(CLK, SYS_B)
    qc.rz(-theta, SYS_B)
    qc.cx(CLK, SYS_B)
    qc.cx(SYS_A, SYS_B)
    return qc


def prep_bell_control(qc):
    """Clock in a PRODUCT with a Bell pair: biseparable by construction.

    It carries a full ebit, so it is the control that distinguishes a genuine
    tripartite certificate from something that merely notices entanglement.
    """
    qc.h(CLK)
    qc.h(SYS_A)
    qc.cx(SYS_A, SYS_B)
    return qc


def add_readout(qc, setting):
    """Rotate into the measurement setting. Label index i -> wire 2 - i."""
    for i, letter in enumerate(setting):
        q = 2 - i
        if letter == "X":
            qc.h(q)
        elif letter == "Y":
            qc.sdg(q)
            qc.h(q)
    qc.measure([0, 1, 2], [0, 1, 2])
    return qc


def build_all():
    circs, idx = [], []
    for frac in LADDER:                       # the ladder
        _, settings = settings_for(frac)
        for s in settings:
            qc = QuantumCircuit(3, 3)
            prep_history(qc, frac * np.pi)
            add_readout(qc, s)
            circs.append(qc)
            idx.append({"role": "ladder", "theta": frac, "setting": s})
    _, settings_half = settings_for(0.50)     # Bell control, pi/2 settings
    for s in settings_half:
        qc = QuantumCircuit(3, 3)
        prep_bell_control(qc)
        add_readout(qc, s)
        circs.append(qc)
        idx.append({"role": "bell", "theta": 0.50, "setting": s})
    for b in itertools.product("01", repeat=3):   # readout calibration
        bits = "".join(b)
        qc = QuantumCircuit(3, 3)
        for i, ch in enumerate(bits):
            if ch == "1":
                qc.x(2 - i)
        qc.measure([0, 1, 2], [0, 1, 2])
        circs.append(qc)
        idx.append({"role": "cal", "bits": bits})
    ref = settings_half[0]
    for _ in range(N_REF):                    # identical drift references
        qc = QuantumCircuit(3, 3)
        prep_history(qc, 0.50 * np.pi)
        add_readout(qc, ref)
        circs.append(qc)
        idx.append({"role": "ref", "setting": ref})
    perm = np.random.default_rng(ORDER_SEED).permutation(len(circs))
    circs = [circs[i] for i in perm]
    idx = [dict(idx[i], pos=int(p)) for p, i in enumerate(perm)]
    return circs, idx


# --------------------------------------------------------------------------
# analysis
# --------------------------------------------------------------------------

def _probs(counts):
    tot = sum(counts.values()) or 1
    p = np.zeros(8)
    for bits, n in counts.items():
        p[int(bits.replace(" ", ""), 2)] += n
    return p / tot


def readout_matrix(raw):
    cols = {}
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") == "cal":
            cols[int(rec["bits"], 2)] = _probs(c)
    if len(cols) != 8:
        return None
    return np.column_stack([cols[j] for j in range(8)])


def mitigate(p, Minv):
    if Minv is None:
        return p
    q = np.clip(Minv @ p, 0.0, None)
    return q / max(q.sum(), 1e-12)


def fidelity(raw, role, frac, Minv, rng=None):
    """Assemble F from the sampled settings. Returns None if incomplete."""
    terms, settings = settings_for(frac)
    got = {}
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") != role or rec.get("theta") != frac:
            continue
        p = _probs(c)
        if rng is not None:
            n = int(sum(c.values()))
            p = rng.multinomial(n, p) / n
        got[rec["setting"]] = mitigate(p, Minv)
    if len(got) < len(settings):
        return None
    F = terms.get("III", 0.0)
    for lab, coef in terms.items():
        if lab == "III":
            continue
        for s, p in got.items():
            if all(a == b or a == "I" for a, b in zip(lab, s)):
                v = 0.0
                for o in range(8):
                    bits = [(o >> (2 - k)) & 1 for k in range(3)]
                    par = sum(b for ch, b in zip(lab, bits) if ch != "I") % 2
                    v += (1 - 2 * par) * p[o]
                F += coef * v
                break
    return float(F)


def measured_drift(raw):
    """Drift from the repeated identical circuits, which have no theta axis."""
    pts = [(r["pos"], float(_probs(c)[0]))
           for r, c in zip(raw["index"], raw["counts"]) if r.get("role") == "ref"]
    if len(pts) < 4:
        return float("nan")
    x = np.array([a for a, _ in pts], dtype=float)
    y = np.array([b for _, b in pts], dtype=float)
    x = (x - x.mean()) / max(x.std(), 1e-12)
    return abs(float(np.polyfit(x, y, 1)[0])) * 2.0


def analyze(raw, verbose=True):
    M = readout_matrix(raw)
    Minv = None
    if M is not None:
        try:
            Minv = np.linalg.inv(M)
        except np.linalg.LinAlgError:
            Minv = None

    rng = np.random.default_rng(20)
    out = {"backend": raw.get("backend"), "layout": raw.get("layout"),
           "job_ids": raw.get("job_ids"), "shots": raw.get("shots"),
           "dry": raw.get("dry", False), "readout_mitigated": Minv is not None,
           "rungs": {}, "gates": {}}

    if verbose:
        print(f"  {raw.get('backend')}  {len(raw['counts'])} circuits  "
              f"layout {raw.get('layout')}")
        print()
        print("  theta/pi   ceiling    F (raw)             margin     sigma"
              "   certifies?  F(mitig)")

    for frac in LADDER:
        # GATE ON THE RAW NUMBER. Unconstrained matrix-inversion mitigation can
        # overshoot -- a dry run returned F = 1.0045, which is unphysical -- and
        # a certificate that needs mitigation to clear its ceiling is leaning on
        # a correction rather than on the device. The mitigated value is
        # reported alongside as a cross-check, never as the basis of a gate.
        F = fidelity(raw, "ladder", frac, None)
        Fm = fidelity(raw, "ladder", frac, Minv)
        if F is None:
            continue
        boots = [fidelity(raw, "ladder", frac, None, rng=rng)
                 for _ in range(BOOTSTRAP)]
        boots = [b for b in boots if b is not None]
        sd = float(np.std(boots)) if boots else float("nan")
        cap = ceiling(frac)
        sig = (F - cap) / max(sd, 1e-12)
        cert = bool(sig > 5.0)
        out["rungs"][f"{frac}"] = {"ceiling": cap, "F": F, "sd": sd,
                                   "sigma": sig, "certifies": cert,
                                   "F_mitigated": Fm,
                                   "unphysical": bool(Fm is not None and Fm > 1.0)}
        if verbose:
            tag = ("   <- product by construction, MUST refuse"
                   if cap > 0.999 else "")
            flag = " (!)" if Fm is not None and Fm > 1.0 else "    "
            print(f"    {frac:.2f}      {cap:.4f}   {F:.4f} +- {sd:.4f}"
                  f"   {F - cap:+.4f}  {sig:8.1f}   {str(cert):5s}"
                  f"  {Fm:.4f}{flag}{tag}")

    Fb = fidelity(raw, "bell", 0.50, None)
    if Fb is not None:
        boots = [fidelity(raw, "bell", 0.50, None, rng=rng)
                 for _ in range(BOOTSTRAP)]
        boots = [b for b in boots if b is not None]
        sdb = float(np.std(boots)) if boots else float("nan")
        cap = ceiling(0.50)
        out["bell_control"] = {"F": Fb, "sd": sdb, "ceiling": cap,
                               "refuses": bool(Fb + 3 * sdb < cap)}
        if verbose:
            print()
            print("  BELL CONTROL -- clock in a product with a Bell pair.")
            print("  Biseparable by construction, but carrying a full ebit, so")
            print("  it is what separates a genuine tripartite certificate from")
            print("  one that merely notices entanglement.")
            print(f"    F = {Fb:.4f} +- {sdb:.4f}   against ceiling {cap:.4f}"
                  f"   refuses: {out['bell_control']['refuses']}")

    out["measured_drift"] = measured_drift(raw)
    out["any_unphysical_mitigated"] = any(
        v.get("unphysical") for v in out["rungs"].values())

    r = out["rungs"]
    g1 = r.get("0.5", {}).get("certifies", False)
    g2 = (out.get("bell_control", {}).get("refuses", False))
    g3 = not r.get("1.0", {}).get("certifies", True)
    g4 = all(r.get(k, {}).get("certifies", False) for k in ("0.25", "0.75"))
    # the ceiling's theta-dependence is a parameter-free prediction: margins
    # must order as the theorem says, largest at pi/2 and negative at pi
    margins = [(f, r[f]["F"] - r[f]["ceiling"]) for f in r]
    g5 = (len(margins) == 4
          and max(margins, key=lambda x: x[1])[0] == "0.5"
          and min(margins, key=lambda x: x[1])[0] == "1.0")

    out["gates"] = {
        "1 pi/2 rung certifies (>5 sd)": bool(g1),
        "2 Bell control refuses": bool(g2),
        "3 product rung refuses": bool(g3),
        "4 off-centre rungs certify": bool(g4),
        "5 margins order as predicted": bool(g5),
    }
    out["all_gates_pass"] = all(out["gates"].values())

    if verbose:
        print()
        print(f"  drift across the job, from repeated references: "
              f"{out['measured_drift']:.4f}")
        print(f"  readout calibration measured: {out['readout_mitigated']}"
              f"   (cross-check only -- gates use the RAW column)")
        if out["any_unphysical_mitigated"]:
            print("  NOTE: a mitigated fidelity exceeded 1, which is")
            print("  unphysical and is why the gates do not use that column.")
        print()
        print("  GATES")
        for k, v in out["gates"].items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print("  Gates 2 and 3 are refusals, and they are what make gate 1")
        print("  mean anything. A broken analysis that inflates F would pass")
        print("  gate 1 and fail both of these; the product rung cannot be")
        print("  certified by any correct analysis, since its ceiling is 1.")
        print()
        print(f"  all gates pass: {out['all_gates_pass']}")
    return out


# --------------------------------------------------------------------------
# preflight + runners
# --------------------------------------------------------------------------

def preflight(verbose=True):
    from qiskit.quantum_info import Statevector
    circs, idx = build_all()
    ok = {}
    ok["circuit/index aligned"] = len(circs) == len(idx)

    worst = 0.0
    for frac in LADDER:
        qc = QuantumCircuit(3)
        prep_history(qc, frac * np.pi)
        ov = abs(np.vdot(target(frac), Statevector(qc).data)) ** 2
        worst = max(worst, abs(1.0 - ov))
    ok["circuits match the targets"] = worst < 1e-9

    caps = {f: ceiling(f) for f in LADDER}
    ok["pi/2 ceiling is 1/2"] = abs(caps[0.50] - 0.5) < 1e-9
    ok["product rung ceiling is 1"] = abs(caps[1.00] - 1.0) < 1e-9
    ok["ladder spans the ceiling"] = (max(caps.values()) - min(caps.values())) > 0.4

    ok["readout calibration present"] = sum(
        1 for r in idx if r["role"] == "cal") == 8
    ok["drift references present"] = sum(
        1 for r in idx if r["role"] == "ref") == N_REF
    ok["bell control present"] = any(r["role"] == "bell" for r in idx)
    pos = [r["pos"] for r in idx]
    ok["submission order randomised"] = sorted(pos) == list(range(len(idx)))

    tq = transpile([c for c, r in zip(circs, idx) if r["role"] == "ladder"][:6],
                   basis_gates=["cz", "rz", "sx", "x", "measure"],
                   optimization_level=3)
    n2 = max(sum(v for k, v in c.count_ops().items()
                 if k in ("cz", "cx", "ecr")) for c in tq)
    ok["depth bounded"] = n2 <= 6
    ok["depth check non-vacuous"] = n2 >= 1

    if verbose:
        print("PREFLIGHT")
        print()
        for k, v in ok.items():
            print(f"    {k:34s} {'PASS' if v else 'FAIL'}")
        print()
        print(f"    circuits {len(circs)}, shots {len(circs) * SHOTS:,}, "
              f"max 2Q {n2}")
        print("    ceilings: " + ", ".join(
            f"{f:.2f}pi -> {caps[f]:.4f}" for f in LADDER))
        print()
        if not all(ok.values()):
            sys.exit("preflight FAILED -- not submitting")
    return ok


def pick_layout(backend):
    """A 3-qubit path with the MIDDLE qubit adjacent to both others.

    The construction needs CX(A,B) and CX(C,B), so SYS_B must neighbour both
    SYS_A and CLK. Returned as initial_layout indexed by circuit wire.

    SCORES READOUT ERROR, NOT ONLY 2Q GATE ERROR. The first version scored
    candidate triples on CX error alone. On ibm_fez it landed on physical
    qubit 131 for SYS_B, whose two-qubit gates were fine but whose readout
    carried a 23.1% |1>-> |0> error -- ten to twenty times the other two
    qubits on the same triple (0.5-1.4%). That one defect alone accounted for
    the entire shortfall on the two low-headroom rungs (ceiling 0.8536): gate
    4 failed on the pre-registered raw-fidelity analysis, and a targeted
    single-qubit correction of exactly that qubit recovered all three
    entangled rungs with margin while correctly leaving the product control
    refused. The bound itself was never in doubt; the layout picker was blind
    to the metric that mattered here.
    """
    adj = {}
    for a, b in backend.coupling_map:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    props = backend.properties() if hasattr(backend, "properties") else None

    def err(a, b):
        if props is None:
            return 1e-2
        for g in ("cz", "ecr", "cx"):
            try:
                return float(props.gate_error(g, [a, b]))
            except Exception:
                continue
        return 1e-2

    def readout_err(q):
        if props is None:
            return 1e-2
        try:
            return float(props.readout_error(q))
        except Exception:
            return 1e-2

    best = None
    for mid, nbrs in adj.items():
        for a, c in itertools.combinations(sorted(nbrs), 2):
            cost = (err(mid, a) + err(mid, c)
                    + 3.0 * (readout_err(mid) + readout_err(a) + readout_err(c)))
            if best is None or cost < best[0]:
                best = (cost, [int(mid), int(a), int(c)])   # wire0=B, 1=A, 2=C
    if best is None:
        raise SystemExit("no 3-qubit path found")
    return best[1], best[1]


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


def _write(raw, out):
    OUT.mkdir(parents=True, exist_ok=True)
    clean = {k: v for k, v in raw.items() if not k.startswith("_")}
    OUT.joinpath("raw.json").write_text(
        json.dumps(clean, indent=1, default=_jsonable))
    OUT.joinpath("ibm20_results.json").write_text(
        json.dumps(out, indent=1, default=_jsonable))
    print(f"\nwrote {OUT}/raw.json and ibm20_results.json")


def run_dry(shots=SHOTS):
    from qiskit_aer import AerSimulator
    from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
    preflight()
    fake = FakeMarrakesh()
    lay, chain = pick_layout(fake)
    circs, idx = build_all()
    tq = transpile(circs, backend=fake, optimization_level=3,
                   seed_transpiler=20, initial_layout=lay)
    print(f"DRY RUN  triple {chain} (wire order B, A, clock)")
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
        operational=True, simulator=False, min_num_qubits=3)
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
                   seed_transpiler=20, initial_layout=lay)
    seen = set()
    for c in tq:
        try:
            seen.update(c.layout.final_index_layout()[:3])
        except Exception:
            pass
    if sorted(seen) != sorted(chain):
        sys.exit(f"layout not pinned: touched {sorted(seen)} vs {sorted(chain)}")
    print(f"  {len(circs)} circuits on {be.name}, triple {chain} PINNED, "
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
            lay.update(c.layout.final_index_layout()[:3])
    except Exception:
        pass
    bk = getattr(job, "backend", None)
    raw = {"index": idx, "counts": counts, "shots": shots,
           "backend": bk().name if callable(bk) else str(bk),
           "job_ids": [job.job_id()], "layout": sorted(lay)}
    print(f"  recovered {len(counts)} pubs, layout {sorted(lay)}")
    _write(raw, analyze(raw))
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
    (OUT / "ibm20_provenance.json").write_text(json.dumps(rec, indent=1))
    print(f"wrote {OUT}/ibm20_provenance.json")
    print("check it with:")
    print(f"  python hardware/pw_drift_monitor.py --freshness "
          f"{OUT}/ibm20_provenance.json")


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
    ap.add_argument("--label", default="",
                     help="suffix for the results directory, e.g. 'b' for a "
                          "re-run -> results/hardware/ibm20b. Follows the "
                          "ibm16/ibm16b precedent in this repo. Without it, "
                          "--submit on an existing run WOULD OVERWRITE the "
                          "original raw.json.")
    a = ap.parse_args()
    if a.label:
        OUT = pathlib.Path(f"results/hardware/ibm20{a.label}")
        if OUT.exists() and any(OUT.iterdir()):
            sys.exit(f"refusing to run: {OUT} already exists and is not "
                     f"empty -- pick a different --label")
        print(f"writing to {OUT} (original results/hardware/ibm20 untouched)")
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
        dest = pathlib.Path(a.analyze).parent / "ibm20_results.json"
        dest.write_text(json.dumps(out, indent=1, default=_jsonable))
        print(f"\nwrote {dest}")
    else:
        ap.print_help()
