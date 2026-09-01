#!/usr/bin/env python3
"""Is there one arrow shared by every qubit in every archived run?

THE QUESTION AS ASKED. Can already-collected data show that entropy forces a
direction, and that the direction is the same everywhere?

THE HONEST ANSWER IS PARTIAL, and the part that fails is worth more than the
part that succeeds.

WHAT THE ARCHIVE CLEANLY SHOWS, once. One run tomographed the same prepared
state before and after a real 20 microsecond idle. Purity fell from 0.9369 to
0.5890 and entanglement from 0.7442 to 0.3769. That is entropy increasing, in
one direction, measured on hardware, with no model in between. It is
unambiguous and it is a single data point.

WHAT IT DOES NOT SHOW. Only that one run carried before-and-after tomography,
so there is no survey here and no basis for the word "universal". Eight
qubit-instances carry readout calibration, and seven of the eight misread a
prepared 1 as 0 more often than the reverse, by factors of 2.6 to 10. The
eighth is symmetric to four decimal places.

WHY THAT EIGHTH ONE MATTERS RATHER THAN BEING AN OUTLIER TO EXPLAIN AWAY.
Readout asymmetry is not a clean arrow measure. It mixes two different things:
relaxation toward the ground state during the measurement window, which is
directional and thermodynamic, and discrimination error from overlapping signal
distributions, which is symmetric by construction. A qubit whose error is
dominated by discrimination shows no asymmetry while relaxing perfectly
normally. So seven out of eight is consistent with an arrow everywhere plus one
qubit with a noisy discriminator, and it is equally consistent with other
stories. The measure cannot separate them.

THE VERDICT. The archive supports "entropy increased, in the expected
direction, where it was cleanly measured". It does not support "all entropy
forces an arrow oriented the same direction", because the clean measurement
happened once and the plentiful measurement is contaminated.

NOTHING HERE IS GRAVITATIONAL, and no reading of it can be. No metric,
potential or gravitational constant appears in this calculation or in the data
it reads. The direction that does appear is set by a dilution refrigerator far
colder than the qubit level splitting; warm the fridge and it weakens, which
gravity would not. The Page-Wootters construction these runs implement remains
exactly reversible, so whatever arrow exists lives in the apparatus, not in the
history state being measured.

WHAT WOULD SETTLE IT. Before-and-after-delay tomography on many qubits in one
job. That is cheap, it is the same machinery the one clean measurement already
used, and it would replace a single point with a distribution.

    python theory/universal_arrow_from_archive.py
"""

from __future__ import annotations

import json
import pathlib

import numpy as np

ARCHIVE = pathlib.Path("results/hardware")
RUNS = ("ibm19", "ibm20", "ibm20b")


def load(run):
    p = ARCHIVE / run / "raw.json"
    return json.loads(p.read_text()) if p.exists() else None


def confusion(raw):
    """Columns are prepared basis states, rows are measured. None if absent."""
    cols, nq = {}, None
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") != "cal":
            continue
        bits = rec.get("bits")
        if bits is None:
            return None, None
        nq = len(bits)
        tot = sum(c.values()) or 1
        v = np.zeros(2 ** nq)
        for b, n in c.items():
            v[int(b.replace(" ", ""), 2)] += n
        cols[int(bits, 2)] = v / tot
    if not cols or len(cols) != 2 ** nq:
        return None, None
    return np.column_stack([cols[j] for j in range(2 ** nq)]), nq


def per_qubit_rates(M, nq):
    """(P(0->1), P(1->0)) for each qubit, averaged over the other qubits."""
    out = []
    for q in range(nq):
        up = [M[i ^ (1 << q), i] for i in range(2 ** nq) if not (i >> q) & 1]
        dn = [M[i ^ (1 << q), i] for i in range(2 ** nq) if (i >> q) & 1]
        out.append((float(np.mean(up)), float(np.mean(dn))))
    return out


if __name__ == "__main__":
    print("=" * 74)
    print("One arrow, shared by every qubit in the archive?")
    print("=" * 74)
    print()
    print("For each qubit: how often a prepared 0 is misread as 1, versus how")
    print("often a prepared 1 is misread as 0. Equal rates would mean no")
    print("preferred direction.")
    print()
    print("  run       qubit   P(0->1)   P(1->0)   ratio   decays toward")
    rows = []
    for run in RUNS:
        raw = load(run)
        if raw is None:
            continue
        M, nq = confusion(raw)
        if M is None:
            print(f"  {run:8s} no usable calibration")
            continue
        layout = raw.get("layout") or list(range(nq))
        for q, (up, dn) in enumerate(per_qubit_rates(M, nq)):
            phys = layout[q] if q < len(layout) else q
            ratio = dn / max(up, 1e-12)
            toward = "ground |0>" if dn > up else "excited |1>"
            rows.append((run, phys, up, dn, ratio, dn > up))
            print(f"  {run:8s}  {phys:>4}   {up:.4f}    {dn:.4f}   "
                  f"{ratio:6.1f}x   {toward}")

    print()
    if rows:
        same = [r for r in rows if r[5]]
        ratios = [r[4] for r in rows]
        print(f"  qubit-instances with calibration:      {len(rows)}")
        print(f"  showing decay toward the ground state: {len(same)} of {len(rows)}")
        print(f"  asymmetry ratio, smallest to largest:  "
              f"{min(ratios):.1f}x to {max(ratios):.1f}x")
        print()
        if len(same) < len(rows):
            odd = [r for r in rows if not r[5]]
            for r in odd:
                print(f"  NOT asymmetric: {r[0]} qubit {r[1]}, "
                      f"{r[2]:.4f} up versus {r[3]:.4f} down")
            print()
        print("  This measure cannot carry the claim. Readout asymmetry mixes")
        print("  relaxation toward the ground state, which is directional, with")
        print("  discrimination error from overlapping signal distributions,")
        print("  which is symmetric by construction. A qubit with a noisy")
        print("  discriminator reads as arrow-free while relaxing normally, so")
        print("  the symmetric case above is not evidence against an arrow and")
        print("  the asymmetric ones are not clean evidence for one.")

    print()
    print("THE ONE CLEAN MEASUREMENT IN THE ARCHIVE")
    print()
    tom = None
    for run in RUNS:
        f = ARCHIVE / run / f"{run}_results.json"
        if f.exists():
            d = json.loads(f.read_text())
            if (d.get("tomography") or {}).get("ent+delay"):
                tom = (run, d["tomography"])
                break
    if tom:
        run, t = tom
        a, b = t["ent"], t["ent+delay"]
        print(f"  {run}: the same prepared state, tomographed before and after")
        print(f"  a real 20 microsecond idle.")
        print()
        print(f"    purity        {a['purity']:.4f}  ->  {b['purity']:.4f}")
        print(f"    entanglement  {a['C']:.4f}  ->  {b['C']:.4f}")
        print()
        print("  Entropy increased, in one direction, with no model in between.")
        print("  That is the arrow, measured. It is also a single data point,")
        print("  because only this run carried before-and-after tomography.")
    else:
        print("  none found")
    print()
    print("VERDICT. Supported: entropy increased in the expected direction")
    print("where it was cleanly measured, once. NOT supported: that all entropy")
    print("forces an arrow oriented the same direction, because the clean")
    print("measurement happened once and the plentiful one is contaminated.")
    print()
    print("NOT GRAVITY. No metric, potential or gravitational constant appears")
    print("in this calculation or in the data it reads. The direction that does")
    print("appear is set by a refrigerator colder than the qubit splitting, and")
    print("warming it would weaken the arrow, which gravity would not.")
    print("=" * 74)
