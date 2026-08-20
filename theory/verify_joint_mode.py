#!/usr/bin/env python3
"""Can two interacting clocks be seen, FROM ONE OF THEM, to share a rate?

THE QUESTION. Papers 1-3 established one fact: a local observable reports how
much budget a subsystem spent, never who it was spent with (see
relational-entanglement-network/theory/verify_one_fact.py). Concurrence,
purity, Bloch length and both geometric phases are all locally blind.

That fact is about MAGNITUDES. It says nothing about RATES, and a rate is a
different kind of quantity: the Bohr frequencies of a coupled pair are
properties of the joint Hamiltonian, and a local observable on one clock can
carry them. This asks whether that is true, and whether it survives a separable
bound -- which is where three earlier gates in this programme died.

WHAT IS BEING TESTED, each falsifiable here before any hardware:

  1. Coupling two clocks produces rates belonging to NEITHER, following a
     parameter-free formula.
  2. A SINGLE-QUBIT observable on clock A carries BOTH of them.
  3. No separable evolution can do that: one qubit under a fixed local
     Hamiltonian has exactly ONE Bohr frequency in any local observable, for
     any state and any observable. Two resolved lines in a single-qubit signal
     is therefore a certificate, proved rather than fitted.
  4. The SPLITTING is monotone in g so the reading inverts uniquely. The line
     WEIGHTS are not -- checked, and rejected as the observable.
  5. Degeneracy preflight, because three earlier runs picked a setting where
     the thing being compared was equal by construction.

    python theory/verify_joint_mode.py
"""

from __future__ import annotations

import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)

W_A, W_B = 1.0, 1.8                     # clock rates; detuning Delta = 0.8
DELTA = W_B - W_A
SIGMA = W_A + W_B
PLUS = np.array([1, 1], dtype=complex) / np.sqrt(2)

# Every rung clears level repulsion by >10 sd. An earlier ladder started at
# g = 0.30, which the feasibility study put at exactly 5.1 sd against a 5 sd
# gate -- so the gate rode its own threshold and failed on a third of simulated
# runs through nothing but scatter. Designing a gate to sit at its own boundary
# is the IBM-17 gate 3 error in a different place, and the fix is margin, not a
# lower bar.
LADDER = (0.40, 0.55, 0.70, 0.90)


def hamiltonian(g, wa=W_A, wb=W_B):
    return (0.5 * wa * np.kron(Z, I2)
            + 0.5 * wb * np.kron(I2, Z)
            + g * np.kron(X, X))


def local_lines(g, op=None, psi0=None, tol=1e-9):
    """Exact (frequency, amplitude) content of <op>(t) for a local op on A."""
    op = np.kron(X, I2) if op is None else op
    psi0 = np.kron(PLUS, PLUS) if psi0 is None else psi0
    E, V = np.linalg.eigh(hamiltonian(g))
    c = V.conj().T @ psi0
    comp = {}
    for m in range(4):
        for n in range(4):
            w = float(E[n] - E[m])
            if w <= tol:
                continue
            a = abs(np.conj(c[m]) * c[n] * (V[:, m].conj() @ op @ V[:, n]))
            if a > tol:
                comp[round(w, 9)] = comp.get(round(w, 9), 0.0) + float(a)
    return sorted(comp.items(), key=lambda kv: -kv[1])


def predicted(g):
    """The two rates, with no free parameters.

    XX couples BOTH parity sectors, not only the single-excitation one:
      even {|00>,|11>}: diagonal -+Sigma/2, off-diagonal g -> Ep = hypot(Sigma/2, g)
      odd  {|01>,|10>}: diagonal -+Delta/2, off-diagonal g -> Em = hypot(Delta/2, g)
    X_A flips A, so it connects even to odd and the visible Bohr lines are

        omega_lo = Ep - Em          omega_hi = Ep + Em

    At g = 0 these are exactly w_A and w_B, and the high line's AMPLITUDE
    vanishes -- clock A sees one rate, its own, as it must.
    """
    ep = np.hypot(SIGMA / 2.0, g)
    em = np.hypot(DELTA / 2.0, g)
    return ep - em, ep + em


def check_neither_clocks(verbose=True) -> bool:
    """1. The observed rates belong to neither clock, and match prediction."""
    if verbose:
        print("1. THE OBSERVED RATES BELONG TO NEITHER CLOCK")
        print()
        print("      g   lines   low line   high line     predicted        max err")
    ok = True
    for g in (0.0,) + LADDER:
        lines = local_lines(g)
        obs = sorted(w for w, _ in lines[:2])
        pm, pp = predicted(g)
        if g == 0.0:
            one = len(lines) == 1 and abs(lines[0][0] - W_A) < 1e-9
            ok &= one
            if verbose:
                print(f"    {g:.2f}     {len(lines)}   {obs[0]:8.4f}       --      "
                      f"({pm:.4f}, {pp:.4f})   one line = w_A: {one}")
            continue
        err = max(abs(obs[0] - pm), abs(obs[1] - pp))
        good = err < 1e-6 and len(lines) >= 2
        ok &= good
        if verbose:
            print(f"    {g:.2f}     {len(lines)}   {obs[0]:8.4f}   {obs[1]:8.4f}   "
                  f"({pm:.4f}, {pp:.4f})   {err:.1e}")
    if verbose:
        print()
        print(f"   matches the parameter-free prediction at every g -> {ok}")
        print("   At g = 0 clock A shows ONE line and it is w_A: it has no")
        print("   access to w_B at all. Any g > 0 opens a second line and")
        print("   moves both away from both bare rates, together, by an")
        print("   amount neither clock carries on its own.")
        print()
    return ok


def check_locally_visible(verbose=True) -> bool:
    """2. ONE qubit's observable carries BOTH lines, with usable weight."""
    if verbose:
        print("2. BOTH LINES APPEAR IN A SINGLE-QUBIT OBSERVABLE")
        print()
        print("      g    lines in <X_A>   weaker line's share   resolvable?")
    ok = True
    for g in LADDER:
        lines = local_lines(g)
        tot = sum(a for _, a in lines)
        share = lines[1][1] / tot if len(lines) > 1 else 0.0
        good = len(lines) >= 2 and share > 0.05
        ok &= good
        if verbose:
            print(f"    {g:.2f}         {len(lines):>2}              "
                  f"{share:.4f}            {good}")
    if verbose:
        print()
        print(f"   the partner's rate is legible from inside clock A -> {ok}")
        print("   This does NOT contradict the one-budget fact. That fact")
        print("   concerns magnitudes -- how much was spent, and with whom.")
        print("   A frequency says nothing about how much; it says at what")
        print("   rate. The two are different columns of the same ledger.")
        print()
    return ok


def check_separable_bound(verbose=True) -> bool:
    """3. THE GATE. No separable evolution puts two lines in a local signal."""
    if verbose:
        print("3. SEPARABLE BOUND -- what the certificate actually rests on")
        print()
    rng = np.random.default_rng(20260819)
    worst = 0
    for _ in range(4000):
        # arbitrary fixed single-qubit Hamiltonian, arbitrary initial state,
        # arbitrary local observable: the most general separable clock A
        h = rng.normal(size=3)
        H1 = h[0] * X + h[1] * Y + h[2] * Z
        E, V = np.linalg.eigh(H1)
        v = rng.normal(size=2) + 1j * rng.normal(size=2)
        c = V.conj().T @ (v / np.linalg.norm(v))
        o = rng.normal(size=3)
        O = o[0] * X + o[1] * Y + o[2] * Z
        n = sum(1 for m in range(2) for k in range(2)
                if E[k] - E[m] > 1e-9
                and abs(np.conj(c[m]) * c[k]
                        * (V[:, m].conj() @ O @ V[:, k])) > 1e-9)
        worst = max(worst, n)
    ok = worst <= 1
    if verbose:
        print("   4000 random (local Hamiltonian, state, observable) triples")
        print(f"   maximum number of distinct Bohr frequencies found: {worst}")
        print(f"   separable bound is ONE line -> holds: {ok}")
        print()
        print("   A two-level system under a time-independent Hamiltonian has")
        print("   exactly one Bohr gap. Any local observable on it therefore")
        print("   oscillates at exactly one frequency, whatever the state and")
        print("   whatever the observable. TWO RESOLVED LINES IN A SINGLE-QUBIT")
        print("   SIGNAL CANNOT BE PRODUCED SEPARABLY.")
        print()
        print("   This is the bound the earlier gates lacked. It is proved, it")
        print("   does not depend on a noise model, and it is not a threshold")
        print("   read off a dry run. IBM-13 gate 1, IBM-16 gate 4 and IBM-17")
        print("   gate 3 all failed for want of exactly this.")
        print()
    return ok


def check_monotone(verbose=True) -> bool:
    """4. Splitting inverts uniquely; weight does not."""
    if verbose:
        print("4. WHICH FEATURE TO READ -- splitting, not weight")
        print()
        print("      g   splitting   hypot(D,2g)   excess over D   weak share")
    gs = list(LADDER) + [1.00, 1.50]
    splits, shares = [], []
    for g in gs:
        lines = local_lines(g)
        obs = sorted(w for w, _ in lines[:2])
        sp = obs[1] - obs[0]
        tot = sum(a for _, a in lines)
        sh = lines[1][1] / tot if len(lines) > 1 else 0.0
        splits.append(sp)
        shares.append(sh)
        if verbose:
            print(f"    {g:.2f}   {sp:9.4f}   {np.hypot(DELTA, 2 * g):9.4f}   "
                  f"{sp - DELTA:11.4f}      {sh:.4f}")
    mono_s = all(splits[i] < splits[i + 1] for i in range(len(splits) - 1))
    mono_w = all(shares[i] <= shares[i + 1] + 1e-9 for i in range(len(shares) - 1))
    if verbose:
        print()
        print(f"   splitting monotone in g: {mono_s}")
        print(f"   weight    monotone in g: {mono_w}   <- and that is why the")
        print("   weight is not the observable. It turns over near g = D/2, so")
        print("   one reading maps to two couplings. The splitting does not.")
        print("   Recorded because the weight was the first thing tried and it")
        print("   produced a non-monotone table that looked like a bug.")
        print()
        print("   LEVEL REPULSION is the signature: the two rates are pushed")
        print("   apart to hypot(Delta, 2g), strictly wider than the bare")
        print("   detuning. Neither clock can push itself.")
        print()
    return mono_s and not mono_w


def check_degeneracies(verbose=True) -> bool:
    """5. PREFLIGHT. Three runs here chose a degenerate parameter by accident."""
    if verbose:
        print("5. DEGENERACY PREFLIGHT -- the mistake made three times")
        print()
    obs = {g: sorted(w for w, _ in local_lines(g)[:2]) for g in LADDER}
    bad = [(a, b) for i, a in enumerate(LADDER) for b in LADDER[i + 1:]
           if max(abs(obs[a][k] - obs[b][k]) for k in range(2)) < 0.05]
    merged = [g for g in LADDER if obs[g][1] - obs[g][0] < 0.20]
    ok = not bad and not merged
    if verbose:
        print(f"   ladder: {list(LADDER)}")
        print(f"   settings whose line pairs collide:  {bad or 'none'}")
        print(f"   settings whose two lines merge:     {merged or 'none'}")
        print(f"   ladder is non-degenerate -> {ok}")
        print()
    return ok


if __name__ == "__main__":
    print("=" * 74)
    print("Two interacting clocks: is the joint rate visible from inside one?")
    print("=" * 74)
    print()
    res = [check_neither_clocks(), check_locally_visible(),
           check_separable_bound(), check_monotone(), check_degeneracies()]
    print("=" * 74)
    print(f"all checks pass: {all(res)}")
    print("=" * 74)
