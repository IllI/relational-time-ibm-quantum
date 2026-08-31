#!/usr/bin/env python3
"""Is there a laboratory-time-locked component in the archived runs?

WHAT THIS IS. A confound check on data already recorded. Nothing is submitted,
nothing is re-measured, and no new claim is available from it. It asks one
question: does a measured quantity drift or oscillate with position in the
submission queue, which is a proxy for wall-clock time, rather than with the
circuit parameter it is supposed to depend on?

WHAT IT IS NOT, stated before the numbers rather than after.

  It cannot show that the qubits were entangled with a laboratory or
  gravitational superclock. It fits correlations between quantum observables
  and classical timestamps, and a correlation with a timestamp is a correlation
  with a timestamp.

  It cannot rehabilitate earlier dilation-like or retrocausal readings. Those
  were set aside on their own merits, and a lab-time regression does not
  reinstate them.

  A successful subtraction is not a discovery. The laboratory boundary is
  already known to be classical, being power, temperature and civil time.
  Finding it in the data acknowledges a confound; it does not certify a
  quantum reference frame.

WHY THE REFERENCE CIRCUITS ARE THE RIGHT PROBE. Most circuits in a run differ
from each other by design, so regressing all of them against queue position
mixes the physics into the estimate. The later runs include N identical
circuits scattered at random through the job for exactly this purpose. Any
trend across those is the device or the environment changing, because nothing
else about them changed.

    python theory/lab_time_confound.py
"""

from __future__ import annotations

import json
import pathlib

import numpy as np

RUNS = ("ibm19", "ibm20", "ibm20b")
ARCHIVE = pathlib.Path("results/hardware")


def probs(counts):
    tot = sum(counts.values()) or 1
    out = {}
    for bits, n in counts.items():
        out[bits.replace(" ", "")] = n / tot
    return out


def p_excited(counts):
    """Fraction of shots with any qubit reading 1. A single scalar per circuit."""
    tot = sum(counts.values()) or 1
    n1 = sum(n for bits, n in counts.items() if "1" in bits.replace(" ", ""))
    return n1 / tot


def load(run):
    p = ARCHIVE / run / "raw.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def references(raw):
    """(queue position, scalar) for the identical reference circuits only."""
    out = []
    for rec, c in zip(raw["index"], raw["counts"]):
        if rec.get("role") == "ref":
            out.append((rec.get("pos", 0), p_excited(c)))
    out.sort()
    return np.array([a for a, _ in out], dtype=float), \
           np.array([b for _, b in out], dtype=float)


def analyse(run, verbose=True):
    raw = load(run)
    if raw is None:
        if verbose:
            print(f"  {run:8s} no archive found")
        return None
    x, y = references(raw)
    if len(x) < 4:
        if verbose:
            print(f"  {run:8s} only {len(x)} reference circuits, not enough")
        return None

    xn = (x - x.mean()) / max(x.std(), 1e-12)
    slope, intercept = np.polyfit(xn, y, 1)
    fit = slope * xn + intercept
    ss_tot = float(((y - y.mean()) ** 2).sum())
    ss_res = float(((y - fit) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-18 else 0.0

    # shot-noise floor: how much scatter is expected from counting alone
    shots = raw.get("shots", 4000)
    expected_sd = float(np.sqrt(max(y.mean() * (1 - y.mean()), 1e-12) / shots))
    observed_sd = float(y.std())

    # permutation test: is the trend beyond what random orderings give?
    # Permute the data, refit, and score the PERMUTED data against its OWN fit.
    # An earlier version scored the original y against a fit built from permuted
    # y, which is not a null at all: it returned p = 0.000 even for R2 = 0.006.
    rng = np.random.default_rng(21)
    null = []
    for _ in range(20000):
        yp = rng.permutation(y)
        sp = np.polyfit(xn, yp, 1)[0]
        fp = sp * xn + yp.mean()
        tot_p = float(((yp - yp.mean()) ** 2).sum())
        null.append(1.0 - float(((yp - fp) ** 2).sum()) / tot_p
                    if tot_p > 1e-18 else 0.0)
    p_val = float(np.mean(np.array(null) >= r2))

    if verbose:
        print(f"  {run:8s} n={len(x):3d}  slope={slope:+.5f}  "
              f"R2={r2:.4f}  p={p_val:.3f}  "
              f"sd obs/shot-noise = {observed_sd/expected_sd:.2f}")
    return {"run": run, "n": len(x), "slope": float(slope), "r2": float(r2),
            "p": p_val, "sd_ratio": observed_sd / expected_sd}


if __name__ == "__main__":
    print("=" * 74)
    print("Laboratory-time confound check on archived runs")
    print("=" * 74)
    print()
    print("Regressing the repeated identical reference circuits against their")
    print("position in the submission queue. Any trend is the environment,")
    print("since nothing else about those circuits differs.")
    print()
    rows = [analyse(r) for r in RUNS]
    rows = [r for r in rows if r]
    print()
    if rows:
        worst = max(rows, key=lambda r: r["r2"])
        print(f"  largest lab-time-locked fraction of variance: "
              f"{worst['r2']:.1%}  in {worst['run']}")
        sig = [r for r in rows if r["p"] < 0.05]
        print(f"  runs with a significant trend (p < 0.05): "
              f"{[r['run'] for r in sig] or 'none'}")
        print()
        print("  sd obs/shot-noise near 1 means the reference circuits scatter")
        print("  no more than counting statistics alone would produce, which")
        print("  leaves nothing for a lab-time term to explain.")
    print()
    print("INTERPRETATION, fixed in advance. Any component found here is")
    print("environmental or scheduling correlation. It is not evidence of")
    print("entanglement with laboratory time, it does not reinstate any earlier")
    print("dilation-like or retrocausal reading, and it is not grounds for a")
    print("hardware run whose primary claim is a superclock inference.")
    print("=" * 74)
