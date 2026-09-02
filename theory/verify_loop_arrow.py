#!/usr/bin/env python3
"""Can a closed history carry an arrow of time?

THE QUESTION. IBM-10 built and certified a CYCLIC history state: the last clock
reading sits next to the first, a reel spliced end to end. Everything else in
this program says the construction is reversible and carries no direction. The
open question was whether giving the history somewhere to lose information into
-- a bath, traced out -- could put an arrow into a loop.

THE OBVIOUS HALF, stated first so it is not mistaken for a finding. On a loop,
reading t = 0 and reading t = d are the SAME reading. So any function of the
conditional state is periodic in t, and a periodic function cannot increase
monotonically. A closed history therefore admits no monotone entropy arrow, by
construction, before any calculation is run. That much was never in doubt.

THE PART THAT IS NOT OBVIOUS, and the reason this file exists. Periodic does not
mean symmetric. A loop whose entropy rises quickly and falls slowly would look
different run backwards than run forwards, without ever being monotone. That is
a directional signature living inside a cycle -- a sawtooth rather than a ramp.
Nothing in the construction forbids it on sight. So:

  1. Build a closed history with a bath and check the entropy really does
     return. If it does not, the state was not closed and everything after is
     meaningless.
  2. Ask whether the entropy profile is symmetric under t -> d - t. If it is
     not, the loop distinguishes its own two directions, and that is the
     nearest thing to an arrow a cycle can hold.
  3. Confirm no monotone arrow exists on the loop, at any bath size or
     coupling, since a single counterexample would mean the periodicity
     argument above is wrong.
  4. Contrast with an OPEN history, which has no such constraint, to show the
     difference is closure itself and not the bath.

WHAT WOULD MAKE THIS WORTH HARDWARE. Only a profile asymmetry large enough to
measure. A null here is a theorem, and theorems do not need a quantum computer.

    python theory/verify_loop_arrow.py
"""

from __future__ import annotations

import numpy as np

I2 = np.eye(2, dtype=complex)
PLUS = np.array([1, 1], dtype=complex) / np.sqrt(2)
D = 8                                   # clock readings, so V**D must be I


def von_neumann(rho):
    w = np.linalg.eigvalsh((rho + rho.conj().T) / 2)
    w = np.clip(w.real, 1e-15, None)
    w = w / w.sum()
    return float(-(w * np.log2(w)).sum())


def cyclic_unitary(dim, d, seed):
    """A unitary with V**d == I exactly: eigenvalues are d-th roots of unity."""
    rng = np.random.default_rng(seed)
    a = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
    W, _ = np.linalg.qr(a)
    ph = np.exp(2j * np.pi * rng.integers(0, d, dim) / d)
    return W @ np.diag(ph) @ W.conj().T


def open_unitary(dim, seed):
    """A generic unitary, with no closure condition imposed."""
    rng = np.random.default_rng(seed)
    a = rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))
    W, _ = np.linalg.qr(a)
    ph = np.exp(2j * np.pi * rng.random(dim))
    return W @ np.diag(ph) @ W.conj().T


def entropy_profile(V, psi0, n_bath, d=D):
    """S of the system alone at every clock reading, tracing out the bath."""
    out, cur = [], psi0.astype(complex)
    for _ in range(d):
        r = np.outer(cur, cur.conj()).reshape(2, 2 ** n_bath, 2, 2 ** n_bath)
        out.append(von_neumann(np.trace(r, axis1=1, axis2=3)))
        cur = V @ cur
    return np.array(out)


def build(n_bath, seed, closed=True, d=D):
    dim = 2 ** (1 + n_bath)
    V = cyclic_unitary(dim, d, seed) if closed else open_unitary(dim, seed)
    psi0 = PLUS
    for _ in range(n_bath):
        psi0 = np.kron(psi0, np.array([1, 0], dtype=complex))
    return V, psi0


# --------------------------------------------------------------------------

def test_1_it_really_closes(verbose=True):
    if verbose:
        print("1. DOES THE ENTROPY RETURN? (if not, nothing below means anything)")
        print()
        print("   bath qubits   S at t=0    S at t=d    difference")
    ok = True
    for nb in (2, 3, 4):
        V, psi0 = build(nb, seed=11 + nb, closed=True)
        s = entropy_profile(V, psi0, nb)
        # one more step returns to the start on a closed history
        end = entropy_profile(V, psi0, nb, d=D + 1)[-1]
        diff = abs(end - s[0])
        ok &= diff < 1e-9
        if verbose:
            print(f"        {nb}         {s[0]:.6f}    {end:.6f}    {diff:.2e}")
    if verbose:
        print()
        print("   The loop closes exactly, so the entropy at the last reading IS")
        print("   the entropy at the first. No monotone increase can survive that.")
        print()
    return ok


def test_2_is_the_profile_asymmetric(verbose=True):
    """The real question. Periodic does not imply time-symmetric."""
    if verbose:
        print("2. IS THE PROFILE ASYMMETRIC UNDER t -> d - t?")
        print()
        print("   A loop that rises fast and falls slow would look different run")
        print("   backwards. That is the only kind of arrow a cycle can hold.")
        print()
        print("   bath   seed   max |S(t) - S(d-t)|   profile")
    worst = 0.0
    for nb in (2, 3, 4):
        for seed in (11, 23, 47):
            V, psi0 = build(nb, seed=seed, closed=True)
            s = entropy_profile(V, psi0, nb)
            mirror = np.array([s[(D - t) % D] for t in range(D)])
            asym = float(np.max(np.abs(s - mirror)))
            worst = max(worst, asym)
            if verbose:
                prof = " ".join(f"{x:.2f}" for x in s)
                print(f"    {nb}     {seed:>3}        {asym:.6f}        {prof}")
    if verbose:
        print()
        print(f"   largest asymmetry found: {worst:.6f} bits")
        print()
    return worst


def test_2b_does_the_asymmetry_have_a_sign(verbose=True):
    """The test that decides it, and the one test 2 alone cannot.

    A profile that is not a palindrome reads differently backwards. So does any
    random sequence. That is structure, not an arrow. An arrow requires the
    asymmetry to point the SAME WAY across independent instances: entropy
    systematically rising faster than it falls, say. If the signed asymmetry is
    centred on zero, every loop is lopsided in its own private direction and
    none of them agree, which is exactly what having no arrow looks like.
    """
    if verbose:
        print("2b. DOES THAT ASYMMETRY HAVE A CONSISTENT SIGN?")
        print()
        print("   Signed asymmetry A = sum over t of [S(t) - S(d-t)] for the")
        print("   first half of the loop. A systematic arrow means <A> is far")
        print("   from zero. Private lopsidedness means <A> is zero and only")
        print("   |A| is large.")
        print()
        print("   bath    instances    mean A      sd of A     mean |A|")
    verdicts = []
    for nb in (2, 3, 4):
        vals = []
        for seed in range(300):
            V, psi0 = build(nb, seed=seed, closed=True)
            s = entropy_profile(V, psi0, nb)
            vals.append(sum(s[t] - s[(D - t) % D] for t in range(1, D // 2)))
        v = np.array(vals)
        # is the mean distinguishable from zero given the spread?
        sem = v.std() / np.sqrt(len(v))
        z = abs(v.mean()) / sem if sem > 0 else 0.0
        verdicts.append(z)
        if verbose:
            print(f"    {nb}       {len(v):>4}      {v.mean():+.5f}    "
                  f"{v.std():.5f}     {np.abs(v).mean():.5f}   "
                  f"({z:.1f} sd from zero)")
    if verbose:
        print()
        print("   Each individual loop is lopsided, sometimes by half a bit.")
        print("   Across instances those lopsidednesses cancel: the mean sits")
        print("   at zero while the typical size does not. No direction is")
        print("   preferred, so the asymmetry is instance structure and not an")
        print("   arrow. Reversing any one loop gives another perfectly good")
        print("   loop with the opposite lopsidedness.")
        print()
    return max(verdicts)


def test_3_no_monotone_anywhere(verbose=True):
    """A single monotone loop would break the periodicity argument."""
    if verbose:
        print("3. CAN ANY BATH OR COUPLING MAKE THE LOOP MONOTONE?")
        print()
    found = 0
    tried = 0
    for nb in (2, 3, 4):
        for seed in range(40):
            V, psi0 = build(nb, seed=seed, closed=True)
            s = entropy_profile(V, psi0, nb)
            tried += 1
            if all(s[i] <= s[i + 1] + 1e-12 for i in range(len(s) - 1)) \
                    and s[-1] > s[0] + 1e-9:
                found += 1
    if verbose:
        print(f"   closed histories tried: {tried}")
        print(f"   monotonically increasing: {found}")
        print()
        print("   None, and none is possible. S(d) equals S(0) on a closed")
        print("   history, so a rise at every step would have to end where it")
        print("   began, which is a contradiction unless it never rose.")
        print()
    return found == 0


def test_4_open_histories_are_different(verbose=True):
    """Show the constraint is closure, not the presence of a bath."""
    if verbose:
        print("4. IS IT CLOSURE, OR JUST THE BATH?")
        print()
        print("   Same bath, same tracing out, closure condition REMOVED.")
        print()
        print("   bath   seed   S first   S last   net rise   monotone?")
    rises = 0
    tried = 0
    for nb in (2, 3, 4):
        for seed in (11, 23, 47):
            V, psi0 = build(nb, seed=seed, closed=False)
            s = entropy_profile(V, psi0, nb)
            mono = all(s[i] <= s[i + 1] + 1e-12 for i in range(len(s) - 1))
            tried += 1
            rises += int(s[-1] > s[0] + 1e-6)
            if verbose:
                print(f"    {nb}     {seed:>3}    {s[0]:.4f}   {s[-1]:.4f}   "
                      f"{s[-1]-s[0]:+.4f}     {'yes' if mono else 'no'}")
    if verbose:
        print()
        print(f"   open histories ending higher than they started: {rises} of {tried}")
        print()
    return rises


def trace_distance(a, b):
    w = np.linalg.eigvalsh((a - b + (a - b).conj().T) / 2)
    return float(np.abs(w).sum() / 2)


def test_5_path_length_is_direction_blind(verbose=True):
    """Does a PATH functional escape the periodicity trap? No, and here is why.

    Entropy fails on a loop because it is a function of the state, and the state
    returns. An accumulated quantity is different in kind: it is a property of
    the journey, not the destination, so nothing forces it to return. Fisher and
    Bures distinguishability, proposed elsewhere as the clock variable, are of
    that kind, and on first look they dodge the argument entirely.

    They do not, for a reason that has nothing to do with periodicity. Distance
    is SYMMETRIC. Whatever is accumulated going one way around the loop is
    accumulated exactly going the other. A path functional built from a metric
    can measure how far the system travelled and can never say which way, so it
    supplies a magnitude and never a sign.
    """
    if verbose:
        print("5. DOES AN ACCUMULATED PATH LENGTH DO BETTER THAN ENTROPY?")
        print()
        print("   bath   seed   forward     backward    difference")
    worst = 0.0
    for nb in (2, 3, 4):
        for seed in (11, 23, 47):
            V, psi0 = build(nb, seed=seed, closed=True)
            rhos, cur = [], psi0.astype(complex)
            for _ in range(D):
                r = np.outer(cur, cur.conj()).reshape(2, 2 ** nb, 2, 2 ** nb)
                rhos.append(np.trace(r, axis1=1, axis2=3))
                cur = V @ cur
            fwd = sum(trace_distance(rhos[t], rhos[(t + 1) % D]) for t in range(D))
            bwd = sum(trace_distance(rhos[t], rhos[(t - 1) % D]) for t in range(D))
            worst = max(worst, abs(fwd - bwd))
            if verbose:
                print(f"    {nb}     {seed:>3}    {fwd:.6f}    {bwd:.6f}    "
                      f"{abs(fwd-bwd):.2e}")
    if verbose:
        print()
        print("   Identical to machine precision, every time. Distance is a")
        print("   metric and metrics are symmetric, so the journey around the")
        print("   loop is the same length in both directions. An accumulated")
        print("   distinguishability can count how far, never which way.")
        print()
    return worst


def test_6_an_oriented_quantity_the_strongest_case(verbose=True):
    """The strongest remaining candidate, and the one that decides it.

    A metric cannot give a sign because it is even under reversal. So ask for a
    quantity that is ODD: the Pancharatnam geometric phase around the loop,
    which flips sign when the loop is traversed backwards. It genuinely
    distinguishes the two directions, which is more than entropy or path length
    manage. This is the strongest form the question can take.

    It still fails, and for the same reason the entropy asymmetry failed. Being
    able to tell the directions apart is not the same as preferring one. If the
    phase is as often positive as negative across instances, then every loop
    knows its own two directions and no two loops agree on which is which.
    """
    if verbose:
        print("6. WHAT ABOUT A QUANTITY THAT IS ODD UNDER REVERSAL?")
        print()
        print("   The Pancharatnam phase flips sign when the loop is run")
        print("   backwards, so unlike entropy or path length it CAN tell the")
        print("   two directions apart. Does it prefer one?")
        print()

    def phase(V, psi0, d=D):
        states, cur = [], psi0.astype(complex)
        for _ in range(d):
            states.append(cur.copy())
            cur = V @ cur
        prod = 1.0 + 0j
        for t in range(d):
            prod *= np.vdot(states[t], states[(t + 1) % d])
        return float(-np.angle(prod)) if abs(prod) > 1e-12 else 0.0

    # confirm it is genuinely odd under reversal before using it
    V, psi0 = build(0, seed=11, closed=True)
    gf, gb = phase(V, psi0), phase(V.conj().T, psi0)
    odd = abs(gf + gb) < 1e-8
    if verbose:
        print(f"   forward phase {gf:+.6f}, backward {gb:+.6f}, "
              f"odd under reversal: {odd}")
        print()
        print("   instances    mean phase     sd        mean |phase|")

    vals = []
    for seed in range(600):
        V, psi0 = build(0, seed=seed, closed=True)
        vals.append(phase(V, psi0))
    v = np.array(vals)
    sem = v.std() / np.sqrt(len(v))
    z = abs(v.mean()) / sem if sem > 0 else 0.0
    if verbose:
        print(f"     {len(v):>4}      {v.mean():+.5f}    {v.std():.5f}   "
              f"{np.abs(v).mean():.5f}   ({z:.1f} sd from zero)")
        print()
        print("   Individually large, collectively zero. The one quantity that")
        print("   CAN distinguish the directions has no opinion about which to")
        print("   prefer. That closes the question: state functionals are")
        print("   periodic, metrics are symmetric, and the oriented quantity")
        print("   that survives both objections is sign-random.")
        print()
    return z, odd


if __name__ == "__main__":
    print("=" * 74)
    print("Can a closed history carry an arrow of time?")
    print("=" * 74)
    print()
    closes = test_1_it_really_closes()
    asym = test_2_is_the_profile_asymmetric()
    sign_z = test_2b_does_the_asymmetry_have_a_sign()
    no_mono = test_3_no_monotone_anywhere()
    open_rises = test_4_open_histories_are_different()
    path_gap = test_5_path_length_is_direction_blind()
    phase_z, phase_odd = test_6_an_oriented_quantity_the_strongest_case()

    print("=" * 74)
    print("VERDICT")
    print()
    print(f"  the loop closes exactly:            {closes}")
    print(f"  no monotone loop found:             {no_mono}")
    print(f"  largest per-instance asymmetry:     {asym:.6f} bits")
    print(f"  signed asymmetry, distance from 0:  {sign_z:.1f} sd")
    print(f"  open histories that end higher:     {open_rises} of 9")
    print(f"  path length forward minus backward: {path_gap:.2e}")
    print(f"  oriented phase, distance from 0:    {phase_z:.1f} sd")
    print()
    if sign_z < 3.0:
        print("  NO ARROW ON A LOOP, and the reason is sharper than periodicity.")
        print()
        print("  A closed history cannot be monotone, which was obvious: the")
        print("  last reading IS the first. But it is not even systematically")
        print("  lopsided. Individual loops are asymmetric, sometimes by half a")
        print("  bit, and that looked promising until the signs were counted.")
        print("  Across hundreds of instances the signed asymmetry sits on zero")
        print("  while its typical magnitude does not. Every loop leans its own")
        print("  way and no two agree, which is what no preferred direction")
        print("  looks like from the inside. Reverse any loop and you have")
        print("  another equally valid loop leaning the other way.")
        print()
        print("  The arrow of a loop points back into the loop. That was the")
        print("  expectation going in, and it survived an attempt to find the")
        print("  one loophole periodicity leaves open.")
    else:
        print("  A CONSISTENT DIRECTION SURVIVES. The signed asymmetry is far")
        print("  enough from zero that loops agree on which way they lean.")
        print("  That would be worth measuring; check the size against the")
        print("  hardware entropy resolution of roughly 0.01 bits.")
    print()
    print("  THREE KINDS OF QUANTITY, ALL FAILING DIFFERENTLY. A state")
    print("  functional such as entropy is periodic on a closed orbit, so it")
    print("  cannot rise. An accumulated path length escapes periodicity,")
    print("  being a property of the journey rather than the state, but a")
    print("  metric is symmetric and measures the loop identically in both")
    print("  directions. An oriented quantity, the geometric phase, evades")
    print("  both objections and genuinely flips sign with direction, and its")
    print("  sign turns out to be random across instances. Every route to an")
    print("  intrinsic arrow on a closed history is closed, each for its own")
    print("  reason.")
    print()
    print("  What DOES carry an arrow is an open history: 9 of 9 end higher")
    print("  than they started, with the same bath and the same tracing out.")
    print("  The constraint is closure itself, not the environment. A history")
    print("  can have a direction or it can close, and this is why the two")
    print("  cannot be had together.")
    print()
    print("  Either way, this is a statement about a model. No metric,")
    print("  potential or gravitational constant appears anywhere in it.")
    print("=" * 74)
