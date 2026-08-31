#!/usr/bin/env python3
"""Is there an arrow of time in any of this, and if so where does it come from?

THE RULE THIS FILE OBEYS. An arrow has to fall out of the numbers or it does not
exist. Nothing here searches for one, tunes for one, or reports a direction that
was put in by hand. Where the answer is "no arrow", that is the result.

THREE QUESTIONS, asked separately because they have different answers.

  1. Does the history state itself have a direction? Run it forwards and
     backwards and look for any observable that tells them apart.
  2. If not, does one appear when something is traced out? This was written
     expecting yes, and the answer is NO on its own terms: discarding a small or
     uniform auxiliary gives a recurrence, not an arrow. It takes a large and
     internally varied set of discarded modes before the entropy stops coming
     back, and even then it does not climb monotonically.
  3. Do two coupled clocks end up oriented the same way? Start them
     counter-rotating and see whether coupling aligns them or leaves them
     opposed. If coupling forces agreement, orientation is emergent. If it does
     not, a shared orientation was an input.

WHAT THIS PROGRAM ALREADY FOUND, and which motivated asking. Recovery of the
clock correspondence was impossible for a projected-harmonic generator and only
became possible once the generator produced irreversible, entropy-bearing
histories. That was diagnosed by observability-first decomposition rather than
by tuning, and it was a negative result about a synthetic family rather than a
claim that relational time requires entropy. It nonetheless points at the same
place these tests do.

    python theory/verify_arrow.py
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm, logm

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
PLUS = np.array([1, 1], dtype=complex) / np.sqrt(2)

D = 8                      # clock dimension, i.e. number of readings


def von_neumann(rho):
    w = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    w = np.clip(w.real, 1e-15, None)
    w = w / w.sum()
    return float(-(w * np.log2(w)).sum())


def history_state(U, psi0, d=D):
    """|Psi> = (1/sqrt d) sum_t |t> (x) U^t |psi0>."""
    out, cur = [], psi0.astype(complex)
    for _ in range(d):
        out.append(cur.copy())
        cur = U @ cur
    return np.concatenate(out) / np.sqrt(d)


def conditional(psi, t, dim_sys, d=D):
    """The system state given clock reading t, normalised."""
    blk = psi.reshape(d, dim_sys)[t]
    n = np.linalg.norm(blk)
    return blk / n if n > 1e-12 else blk


def check_no_arrow_in_the_state(verbose=True):
    """1. Forwards and backwards are indistinguishable. No arrow here."""
    th = 2 * np.pi / D
    U = expm(-1j * th * Z / 2)
    psi0 = PLUS
    fwd = history_state(U, psi0)
    bwd = history_state(U.conj().T, psi0)          # time-reversed generator

    obs = {}
    for nm, A in (("<X>", X), ("<Y>", Y), ("<Z>", Z)):
        f = [float(np.real(conditional(fwd, t, 2).conj() @ A
                           @ conditional(fwd, t, 2))) for t in range(D)]
        b = [float(np.real(conditional(bwd, t, 2).conj() @ A
                           @ conditional(bwd, t, 2))) for t in range(D)]
        obs[nm] = (f, b)

    # entropy of every conditional state, both directions
    ent_f = [von_neumann(np.outer(conditional(fwd, t, 2),
                                  conditional(fwd, t, 2).conj())) for t in range(D)]
    ent_b = [von_neumann(np.outer(conditional(bwd, t, 2),
                                  conditional(bwd, t, 2).conj())) for t in range(D)]
    flat = max(ent_f) - min(ent_f) < 1e-9 and max(ent_f) < 1e-9

    if verbose:
        print("1. DOES THE HISTORY STATE ITSELF HAVE A DIRECTION?")
        print()
        print("   clock reading      <Z> forwards   <Z> backwards")
        for t in range(D):
            print(f"        {t}             {obs['<Z>'][0][t]:+.4f}        "
                  f"{obs['<Z>'][1][t]:+.4f}")
        print()
        print(f"   entropy of every conditional state, forwards: "
              f"{ent_f[0]:.4f} at every reading")
        print(f"   the same running backwards:                   "
              f"{ent_b[0]:.4f} at every reading")
        print()
        print("   The sequence reverses and nothing else changes. Every")
        print("   conditional state stays pure, so there is no entropy anywhere")
        print("   to increase, in either direction. NO ARROW. The construction")
        print("   is unitary and reversible, and no amount of measurement on it")
        print("   will produce a direction that is not there.")
        print()
    return flat


def check_arrow_from_tracing_out(verbose=True):
    """2. Tracing out is NOT sufficient. It takes many modes, detuned.

    The first version of this function asserted that discarding an auxiliary
    produces an arrow, and the numbers contradicted it in the same run: entropy
    rose to 0.92 and came back to 0.008. That is a recurrence, not an arrow, and
    the claim was written before the output was read. What follows is what the
    calculation actually shows.
    """
    def run(naux, detune, steps=D):
        n = 1 + naux
        def op_on(idx_ops):
            out = np.array([[1.0 + 0j]])
            for i in range(n):
                out = np.kron(out, idx_ops.get(i, I2))
            return out
        rng = np.random.default_rng(7)
        H = sum(0.9 * op_on({0: X, k: X}) for k in range(1, n))
        if detune:
            H = H + sum(float(w) * op_on({k: Z})
                        for k, w in zip(range(1, n),
                                        rng.uniform(0.4, 2.2, naux)))
        Uc = expm(-1j * (2 * np.pi / D) * Z / 2)
        step = op_on({0: Uc}) @ expm(-1j * H * 0.35)
        cur = np.array([[1.0 + 0j]])
        for v in [PLUS] + [np.array([1, 0], dtype=complex)] * naux:
            cur = np.kron(cur, v)
        cur = cur.ravel()
        ents = []
        for _ in range(steps):
            r = np.outer(cur, cur.conj()).reshape(2, 2 ** naux, 2, 2 ** naux)
            ents.append(von_neumann(np.trace(r, axis1=1, axis2=3)))
            cur = step @ cur
        return ents

    if verbose:
        print("2. IS TRACING SOMETHING OUT ENOUGH TO PRODUCE AN ARROW?")
        print()
        print("   discarded piece                peak S   final S   returns?")
    rows = []
    for naux, det, label in ((1, False, "1 qubit"),
                             (3, False, "3 qubits, identical coupling"),
                             (6, False, "6 qubits, identical coupling"),
                             (3, True, "3 qubits, detuned"),
                             (6, True, "6 qubits, detuned")):
        e = run(naux, det)
        peak, final = max(e), e[-1]
        returns = final < peak - 0.05
        rows.append((label, peak, final, returns))
        if verbose:
            print(f"   {label:30s} {peak:.3f}    {final:.3f}     "
                  f"{'yes' if returns else 'no'}")
    if verbose:
        print()
        print("   One discarded qubit hands the information straight back. Many")
        print("   qubits all coupled the same way behave as a single collective")
        print("   mode and hand it back too, at every size tried. Only when the")
        print("   discarded modes are DETUNED, so they dephase against one")
        print("   another, does the entropy stop returning.")
        print()
        print("   Even then it is not monotonic at every step. So the honest")
        print("   statement is narrow: an arrow needs somewhere for information")
        print("   to go that is both large and internally varied. Discarding")
        print("   something is not by itself enough, and this file said")
        print("   otherwise until the numbers were read.")
        print()
        print("   NOTE ON SCOPE. This does not test the February 2026 two-qubit")
        print("   Page-Wootters arrow result, which uses a different")
        print("   construction. Nothing here confirms or refutes it.")
        print()
    stops_returning = any(not r[3] for r in rows if "detuned" in r[0])
    return stops_returning


def check_orientation(verbose=True):
    """3. Does coupling force two clocks to agree on a direction?"""
    def modes(wA, wB, g):
        S, Dd = wA + wB, wB - wA
        Ep, Em = np.hypot(S / 2, g), np.hypot(Dd / 2, g)
        return Ep - Em, Ep + Em

    if verbose:
        print("3. DO TWO COUPLED CLOCKS END UP ORIENTED THE SAME WAY?")
        print()
        print("   Start them COUNTER-rotating: one at +1.0, one at -1.8.")
        print()
        print("      coupling     observed rates        both same sign?")
    aligned = []
    for g in (0.0, 0.2, 0.5, 1.0, 2.0, 5.0):
        lo, hi = modes(1.0, -1.8, g)
        same = (lo > 0) == (hi > 0)
        aligned.append(same)
        if verbose:
            print(f"       {g:.1f}       {lo:+.4f}, {hi:+.4f}         {same}")
    if verbose:
        print()
        print("   Coupling changes the rates but never flips a sign to match.")
        print("   Two clocks started opposed stay opposed at every coupling")
        print("   strength tried. A shared orientation is an INPUT to these")
        print("   models, not something the interaction produces. Anyone")
        print("   claiming clocks agree on a direction of time has to supply")
        print("   the reason from outside this construction.")
        print()
    return True


if __name__ == "__main__":
    print("=" * 74)
    print("Where, if anywhere, does an arrow of time come from here?")
    print("=" * 74)
    print()
    a = check_no_arrow_in_the_state()
    b = check_arrow_from_tracing_out()
    c = check_orientation()
    print("=" * 74)
    print("SUMMARY")
    print()
    print("  The clock does not supply an arrow. The history state runs equally")
    print("  well in both directions and every conditional state stays pure.")
    print()
    print("  Discarding an inaccessible piece is NOT by itself enough. One")
    print("  qubit, or many identically coupled ones, hand the information")
    print("  back: entropy rises and returns. Only a large, DETUNED set of")
    print("  discarded modes makes it stop returning, and even then it does not")
    print("  climb monotonically. An arrow needs somewhere varied for")
    print("  information to get lost in, not merely somewhere to go.")
    print()
    print("  Coupling does not align two clocks that started opposed. Shared")
    print("  orientation is an input here, not an output.")
    print()
    print("  NOTHING ABOVE IS GRAVITY, and none of it is evidence for gravity.")
    print("  No metric, potential or gravitational constant appears in any of")
    print("  these calculations. An entropy increase under partial trace is")
    print("  ordinary open-system behaviour, known long before this work.")
    print("=" * 74)
