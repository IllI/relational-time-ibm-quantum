#!/usr/bin/env python3
"""FEASIBILITY. Do the two lines survive shot noise at a buyable shot count?

verify_joint_mode.py showed the lines exist and that two lines in a
single-qubit signal cannot be produced separably. That is worthless if the
lines cannot be resolved from a few hundred thousand shots. This decides the
run parameters BEFORE any QPU time is spent, and it decides them honestly:
the numbers here choose the ladder and the estimator, and the GATES are stated
as ratios against arms measured in the same job. Copying an absolute threshold
out of a dry run is what killed IBM-17 gate 3 and it is not repeated here.

THE FIRST PASS SAID NO, and the reason was mine, not the device's: detection
ran at 42-51% on two rungs with a -0.09 to -0.21 bias on the splitting. Both
came from the estimator, not the physics -- exact-order fitting with a hard
gamma > 0 acceptance cut. Over-modelling by one and allowing the damping
estimate to scatter negative fixed both, on identical data. See
spectral_estimators.fit.

ONE STRUCTURAL ADVANTAGE, and it is why this design is buyable. The propagator
exp(-i H t) for a TWO-QUBIT H is exact in at most three CX via the KAK
decomposition, for EVERY t. Circuit depth is CONSTANT across the whole time
sweep. Decoherence enters as a fixed contrast factor multiplying the signal,
and a constant amplitude scaling does not move a frequency. Contrast loss
costs signal-to-noise; it does not bias the estimate.

    python theory/verify_joint_mode_estimation.py
"""

from __future__ import annotations

import numpy as np

from spectral_estimators import fit, splitting, sv_ratio
from verify_joint_mode import (DELTA, LADDER, PLUS, I2, X, Y, hamiltonian,
                               predicted)

N_T = 24          # time points
DT = 0.40         # spacing; highest line 2.58 -> 1.03 rad/sample, under pi
SHOTS = 2000
CONTRAST = 0.85   # fixed 3-CX + readout contrast, constant in t
TRIALS = 300


def trajectory(g, n_t=N_T, dt=DT):
    """Exact <X_A>(t) and <Y_A>(t) for the coupled pair."""
    H = hamiltonian(g)
    E, V = np.linalg.eigh(H)
    psi0 = np.kron(PLUS, PLUS)
    XA, YA = np.kron(X, I2), np.kron(Y, I2)
    xs, ys = [], []
    for n in range(n_t):
        ph = np.exp(-1j * E * n * dt)
        psi = V @ (ph * (V.conj().T @ psi0))
        xs.append(float(np.real(psi.conj() @ XA @ psi)))
        ys.append(float(np.real(psi.conj() @ YA @ psi)))
    return np.array(xs), np.array(ys)


def sample(g, rng, shots=SHOTS, contrast=CONTRAST, n_t=N_T, dt=DT):
    """One shot-noisy realisation of the complex signal, as hardware gives it."""
    xs, ys = trajectory(g, n_t, dt)
    out = []
    for v in (xs, ys):
        v = contrast * v
        p = np.clip((1.0 + v) / 2.0, 0.0, 1.0)
        out.append(2.0 * (rng.binomial(shots, p) / shots) - 1.0)
    return (out[0] + 1j * out[1]) / contrast     # contrast divides out


def check_recovery(verbose=True):
    """Splitting recovery, and the significance of level repulsion per rung."""
    rng = np.random.default_rng(180)
    if verbose:
        print(f"1. LINE RECOVERY  ({N_T} points, dt = {DT}, {SHOTS} shots/point,")
        print(f"   contrast {CONTRAST}, {TRIALS} trials per setting)")
        print()
        print("      g    true    recovered (mean +- sd)    bias     excess"
              "   excess/sd   det")
    ok = True
    stats = {}
    for g in LADDER:
        pm, pp = predicted(g)
        true = pp - pm
        got = [x for x in (splitting(sample(g, rng), DT) for _ in range(TRIALS))
               if x is not None]
        arr = np.array(got)
        m, sd = float(arr.mean()), float(arr.std())
        rate = len(got) / TRIALS
        sig = (true - DELTA) / max(sd, 1e-9)
        good = rate > 0.98 and abs(m - true) < 0.05 and sig > 5.0
        ok &= good
        stats[g] = (true, m, sd, rate, sig)
        if verbose:
            print(f"    {g:.2f}  {true:.4f}   {m:.4f} +- {sd:.4f}    "
                  f"{m - true:+.4f}   {true - DELTA:+.4f}    {sig:6.1f}    "
                  f"{rate:.0%}")
    if verbose:
        print()
        print(f"   every rung resolved at >= 5 sd on level repulsion -> {ok}")
        print("   'excess' is splitting minus the bare detuning: the amount by")
        print("   which the coupling pushes the two rates apart. On hardware")
        print("   the detuning is MEASURED from the g = 0 arm in the same job,")
        print("   and the sd from that arm's own repeats -- neither is taken")
        print("   from this file.")
        print()
    return ok, stats


def check_separable_arm(verbose=True):
    """THE CONTROL. g = 0 must fail the two-line test, on real noise."""
    rng = np.random.default_rng(181)
    if verbose:
        print("2. SEPARABLE ARM -- the control that has to FAIL")
        print()
        print("      arm            sigma_2/sigma_1 (mean +- sd)   sd above null")
    rows = {}
    for g in (0.0,) + LADDER:
        r = np.array([sv_ratio(sample(g, rng)) for _ in range(TRIALS)])
        rows[g] = (float(r.mean()), float(r.std()))
    n_m, n_s = rows[0.0]
    ok = True
    for g in (0.0,) + LADDER:
        m, sd = rows[g]
        z = (m - n_m) / max(n_s, 1e-12)
        if g > 0:
            ok &= z > 10.0
        if verbose:
            tag = "  <- separable control" if g == 0.0 else ""
            print(f"   g = {g:.2f}            {m:.4f} +- {sd:.4f}          "
                  f"{z:7.1f}{tag}")
    if verbose:
        print()
        print("   One line makes the Hankel matrix rank one, so sigma_2 sits at")
        print("   the noise floor. A second line lifts it clear. Every coupled")
        print(f"   rung clears the separable arm by >10 sd -> {ok}")
        print()
        print("   THE GATE IS THIS SEPARATION, measured against the run's OWN")
        print("   g = 0 arm, on the same chain in the same job, with the noise")
        print("   floor taken from that arm's repeats. Not against the numbers")
        print("   printed above.")
        print()
    return ok, rows


def check_baselines(verbose=True):
    """Which classical estimator wins. This is D-LinOSS's bar, set in advance."""
    rng = np.random.default_rng(182)
    if verbose:
        print("3. CLASSICAL BASELINES -- the bar any learned model must clear")
        print()
        print("   method            mean |splitting error|   2-line rate")
    best, scores = None, {}
    for m in ("esprit", "matrix_pencil", "prony"):
        errs, hits, tot = [], 0, 0
        for g in LADDER:
            pm, pp = predicted(g)
            for _ in range(TRIALS // 3):
                tot += 1
                v = splitting(sample(g, rng), DT, method=m)
                if v is not None:
                    hits += 1
                    errs.append(abs(v - (pp - pm)))
        e = float(np.mean(errs)) if errs else 9.99
        scores[m] = (e, hits / max(tot, 1))
        if best is None or e < scores[best][0]:
            best = m
        if verbose:
            print(f"   {m:16s}          {e:.4f}              "
                  f"{hits / max(tot,1):.0%}")
    if verbose:
        print()
        print(f"   best classical estimator: {best}  "
              f"(mean error {scores[best][0]:.4f})")
        print()
        print("   PRE-REGISTERED, and this is the point of the file: D-LinOSS")
        print("   is reported against the winning classical estimator on the")
        print("   SAME archived trajectories, whatever the outcome. Every")
        print("   recorded D-LinOSS minus ridge value in this campaign was")
        print("   negative. Its role here is to REPLAY the downloaded run and")
        print("   learn the transition morphology across couplings, which is a")
        print("   different task from single-trajectory line-finding -- but it")
        print("   does not get to claim that without clearing this bar first.")
        print()
    return True, scores


def check_budget(verbose=True):
    """What the run actually costs."""
    n_g = len(LADDER) + 1
    circuits = n_g * N_T * 2
    shots = circuits * SHOTS
    if verbose:
        print("4. RUN BUDGET")
        print()
        print(f"   couplings (incl. g = 0 control):  {n_g}")
        print(f"   time points per coupling:         {N_T}")
        print("   basis settings:                   2  (XX and YY; the four")
        print("                                        marginals give <X_A>,")
        print("                                        <Y_A>, <X_B>, <Y_B>)")
        print(f"   circuits:                         {circuits}")
        print(f"   shots:                            {shots:,}")
        print()
        print("   IBM-17 ran 113 circuits at 4 000 shots (452 000) in ~122 s.")
        print(f"   This is {shots:,} shots, so roughly "
              f"{122 * shots / 452000:.0f} s of QPU time.")
        print()
        print("   Depth is CONSTANT across the sweep: exp(-iHt) on two qubits")
        print("   is exact in <= 3 CX for every t, so there is no Trotter error")
        print("   and no t-dependent gate count. That is what makes the")
        print("   frequency estimate robust to contrast loss.")
        print()
    return True


if __name__ == "__main__":
    print("=" * 74)
    print("IBM-18 feasibility: can the joint rates be read at a buyable cost?")
    print("=" * 74)
    print()
    a, _ = check_recovery()
    b, _ = check_separable_arm()
    c, _ = check_baselines()
    d = check_budget()
    print("=" * 74)
    print(f"feasible as specified: {all((a, b, c, d))}")
    print("=" * 74)
