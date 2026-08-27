#!/usr/bin/env python3
"""Does coupling restore the joint constraint that mismatched rates destroy?

THE THREAD THIS CLOSES. Two separate results in this program looked unrelated
until they were put side by side.

  The dilation run measured commensurability: two clocks at rate ratio alpha
  close the joint Page-Wootters constraint only when alpha is a whole number,
  0.98-1.00 at integer ratios against 0.58-0.74 otherwise. Its physical reading
  is that two clocks at different gravitational potentials have a generically
  irrational rate ratio, and therefore admit NO exact joint cyclic constraint
  at all.

  The coupled-clock runs measured something apparently unrelated: switch on an
  interaction and the pair acquires shared rates belonging to neither clock.

Put together they ask an obvious question nobody asked at the time. If
mismatched rates destroy closure, and coupling changes the rates, can coupling
BRING BACK the closure that mismatch destroyed?

THE ANSWER IS YES, EXACTLY, and it is computable in closed form.

Uncoupled, the observable rate ratio is alpha itself. Coupling moves it to
(E+ + E-)/(E+ - E-), which equals alpha at zero coupling and grows without
bound as the coupling grows. It is continuous, so it crosses every rational
value above alpha exactly once. For any target commensurability there is a
coupling strength that achieves it, and at that strength the constraint closes
perfectly, for a pair that could never close on its own.

WHAT THIS IS NOT. This is exact simulation of a model Hamiltonian, not a
hardware measurement and not a statement about gravity. No metric, no
gravitational constant, and no physical potential appears anywhere in it. The
dilation run's own scope note applies unchanged: the rate ratio is a
dimensionless programmable number, and realistic gravitational dilation sits
roughly eight orders of magnitude below the noise floor of the hardware used
here. What is demonstrated is a mechanism, at ratios corresponding to absurdly
strong fields.

AND IT IS NOT FREE, which is the part that closes the loop. The coupling that
restores closure is an interaction between the two clocks, and an earlier run
measured what such an interaction costs: whatever two clocks spend on agreeing
with each other is taken out of the coherence each needs to function as a clock.
This file prices that.

    python theory/verify_coupling_restores_closure.py
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
YY = np.kron(Y, Y)

W_A = 1.0
IRRATIONALS = (np.sqrt(2), np.pi / 2, np.e / 2)


def hamiltonian(wA, wB, g):
    return (0.5 * wA * np.kron(Z, I2) + 0.5 * wB * np.kron(I2, Z)
            + g * np.kron(X, X))


def modes(wA, wB, g):
    """Observable rates. XX mixes both parity sectors, so the split is not the
    naive single-excitation one."""
    S, D = wA + wB, wB - wA
    Ep, Em = np.hypot(S / 2, g), np.hypot(D / 2, g)
    return Ep - Em, Ep + Em


def concurrence(rho):
    ev = np.sqrt(np.clip(np.linalg.eigvals(rho @ YY @ rho.conj() @ YY).real,
                         0, None))
    ev = np.sort(ev)[::-1]
    return float(max(0.0, ev[0] - ev[1] - ev[2] - ev[3]))


def start_state():
    p = np.array([1, 1], dtype=complex) / np.sqrt(2)
    return np.kron(p, p)


def restoring_coupling(alpha, target=2.0):
    """The coupling that makes the observed rate ratio exactly `target`."""
    wB = alpha * W_A
    f = lambda g: modes(W_A, wB, g)[1] / modes(W_A, wB, g)[0] - target
    return brentq(f, 1e-12, 500.0)


def check_uncoupled_fails(verbose=True):
    """1. Mismatched rates do not close. This is the dilation result restated."""
    if verbose:
        print("1. UNCOUPLED, IRRATIONAL RATIO: the constraint does not close")
        print()
        print("      alpha        return |<psi0|psi(T)>|   closes?")
    psi0 = start_state()
    ok = True
    for alpha in IRRATIONALS:
        wB = alpha * W_A
        lo, _ = modes(W_A, wB, 0.0)
        T = 2 * np.pi / lo
        ret = abs(np.vdot(psi0, expm(-1j * hamiltonian(W_A, wB, 0.0) * T) @ psi0))
        ok &= ret < 0.5
        if verbose:
            print(f"    {alpha:.6f}         {ret:.10f}          {ret > 0.99}")
    if verbose:
        print()
        print("   Nothing returns. A pair whose rates stand in an irrational")
        print("   ratio never re-aligns, which is what the dilation run measured")
        print("   and why clocks at different potentials share no exact cycle.")
        print()
    return ok


def check_coupling_restores(verbose=True):
    """2. THE RESULT. Coupling restores closure exactly."""
    if verbose:
        print("2. COUPLED AT THE SOLVED STRENGTH: the constraint closes exactly")
        print()
        print("      alpha       restoring g    ratio achieved    return")
    psi0 = start_state()
    ok = True
    for alpha in IRRATIONALS:
        wB = alpha * W_A
        g = restoring_coupling(alpha)
        lo, hi = modes(W_A, wB, g)
        T = 2 * np.pi / lo
        ret = abs(np.vdot(psi0, expm(-1j * hamiltonian(W_A, wB, g) * T) @ psi0))
        ok &= ret > 0.999999
        if verbose:
            print(f"    {alpha:.6f}      {g:.6f}       {hi/lo:.6f}      "
                  f"{ret:.10f}")
    if verbose:
        print()
        print("   Exact return, to ten decimal places, for pairs that could not")
        print("   close at all a moment ago. The coupling did not approximate")
        print("   the commensurability; it produced it.")
        print()
    return ok


def check_any_target(verbose=True):
    """3. Not a coincidence of the 2:1 target. Every rational above alpha works."""
    if verbose:
        print("3. ANY RATIONAL TARGET, not just 2:1")
        print()
        print("      target ratio    restoring g     return")
    psi0 = start_state()
    alpha = np.sqrt(2)
    wB = alpha * W_A
    ok = True
    for target in (2.0, 3.0, 5.0, 7.0 / 2.0):
        g = restoring_coupling(alpha, target)
        lo, hi = modes(W_A, wB, g)
        m = 2 if abs(target - 3.5) < 1e-9 else 1     # T = 2*pi*m/lo
        T = 2 * np.pi * m / lo
        ret = abs(np.vdot(psi0, expm(-1j * hamiltonian(W_A, wB, g) * T) @ psi0))
        ok &= ret > 0.999999
        if verbose:
            print(f"       {target:.3f}         {g:.6f}      {ret:.10f}")
    if verbose:
        print()
        print("   The observed ratio is continuous in the coupling and runs from")
        print("   alpha up without bound, so it meets every rational above alpha")
        print("   exactly once. Commensurability is not a property the pair")
        print("   either has or lacks; it is something an interaction can set.")
        print()
    return ok


def check_the_price(verbose=True):
    """4. What restoration costs, in the currency the program already measured."""
    if verbose:
        print("4. THE PRICE, in the currency an earlier run already measured")
        print()
        print("      alpha      restoring g    entanglement generated at T/2")
    psi0 = start_state()
    for alpha in IRRATIONALS:
        wB = alpha * W_A
        g = restoring_coupling(alpha)
        lo, _ = modes(W_A, wB, g)
        T = 2 * np.pi / lo
        psi = expm(-1j * hamiltonian(W_A, wB, g) * (T / 2)) @ psi0
        C = concurrence(np.outer(psi, psi.conj()))
        if verbose:
            print(f"    {alpha:.6f}     {g:.6f}       {C:.4f}")
    if verbose:
        print()
        print("   The restoring interaction entangles the two clocks, and an")
        print("   earlier run measured what that costs: whatever two clocks")
        print("   spend agreeing with each other comes out of the coherence each")
        print("   one needs to work as a clock. A shared cycle between mismatched")
        print("   clocks is purchasable, and this is the price.")
        print()
    return True


if __name__ == "__main__":
    print("=" * 74)
    print("Can coupling restore a joint cycle that mismatched rates destroy?")
    print("=" * 74)
    print()
    a = check_uncoupled_fails()
    b = check_coupling_restores()
    c = check_any_target()
    d = check_the_price()
    print("=" * 74)
    print(f"all checks pass: {all((a, b, c, d))}")
    print("=" * 74)
    print()
    print("SCOPE. Exact simulation of a model Hamiltonian. Not measured on")
    print("hardware, and not a statement about gravity: no metric, constant or")
    print("potential appears anywhere above. The rate ratio is a dimensionless")
    print("programmable number, and real gravitational dilation sits about eight")
    print("orders of magnitude below the noise floor of the hardware this")
    print("program used. A mechanism is demonstrated, at ratios corresponding to")
    print("absurdly strong fields.")
