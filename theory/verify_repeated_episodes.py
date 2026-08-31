#!/usr/bin/env python3
"""When two clocks share time twice, does the second meeting add to the first?

THE QUESTION, AND THE HONEST ANSWER ABOUT WHERE IT STANDS. Nothing in this
program measured this. Every hardware run either coupled two clocks once, or
compared a coupled pair against a decoupled one. No run performed
couple, decouple, wait, re-couple. So this file is calculation, not
measurement, and it is written to say what a run would find rather than to
report one.

Two answers seem obvious in advance and both are wrong.

  It does not simply accumulate. A second shared period is not a deposit into
  a ledger that only grows.

  Nor is each meeting independent, leaving no correlation between one shared
  period and the next. The gap between meetings changes the outcome
  enormously, which is only possible if the second meeting is acting on
  something the first one left behind.

WHAT ACTUALLY HAPPENS. A second meeting INTERFERES with the first. During the
time apart, the pair keeps evolving and the relative phase between them keeps
turning. The second coupling then acts on a state that has been rotated, and
whether it builds on the earlier record or cancels it is decided entirely by
how long the two were apart.

Measured on the model, one episode leaves concurrence 0.1843. A second episode
can raise that as high as 0.9141 or drive it down to 0.0381, roughly a fifth of
what the first episode alone had established. Both extremes are reached by
doing exactly the same thing and only changing the wait.

So the shared record is real, it is cumulative in the sense that the second
meeting can only act because the first one left something, and it is erasable.
A later meeting at the wrong moment removes most of what an earlier one built.

WHY THIS MATTERS BEYOND THE PHYSICS. It is the point where the natural
metaphor for shared time breaks. A shared history that can be undone by
meeting again at the wrong moment is not a memory, and not a child, and not a
ledger. It is closer to a standing wave between the two: real while it holds,
dependent on both, and capable of cancelling itself.

    python theory/verify_repeated_episodes.py
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
YY = np.kron(Y, Y)

W_A, W_B, G = 1.0, 1.8, 0.9
EPISODE = 0.6


def concurrence(psi):
    rho = np.outer(psi, psi.conj())
    ev = np.sqrt(np.clip(np.linalg.eigvals(rho @ YY @ rho.conj() @ YY).real,
                         0, None))
    ev = np.sort(ev)[::-1]
    return float(max(0.0, ev[0] - ev[1] - ev[2] - ev[3]))


def coupled():
    return (0.5 * W_A * np.kron(Z, I2) + 0.5 * W_B * np.kron(I2, Z)
            + G * np.kron(X, X))


def apart():
    return 0.5 * W_A * np.kron(Z, I2) + 0.5 * W_B * np.kron(I2, Z)


def start():
    p = np.array([1, 1], dtype=complex) / np.sqrt(2)
    return np.kron(p, p)


def two_episodes(gap, episode=EPISODE):
    psi = expm(-1j * coupled() * episode) @ start()
    psi = expm(-1j * apart() * gap) @ psi
    return expm(-1j * coupled() * episode) @ psi


def check_not_independent(verbose=True):
    """1. The meetings are correlated: the gap changes everything."""
    after1 = concurrence(expm(-1j * coupled() * EPISODE) @ start())
    vals = [(gap, concurrence(two_episodes(gap)))
            for gap in (0.0, 0.6, 1.2, 1.8, 2.4, 3.0)]
    spread = max(v for _, v in vals) - min(v for _, v in vals)
    if verbose:
        print("1. ARE THE TWO MEETINGS INDEPENDENT?")
        print()
        print(f"   after one shared episode:  C = {after1:.4f}")
        print()
        print("      time apart    C after the second episode")
        for gap, v in vals:
            print(f"        {gap:.1f}              {v:.4f}")
        print()
        print(f"   spread across gaps: {spread:.4f}")
        print("   If the meetings were independent the gap could not matter.")
        print("   It matters more than anything else in the protocol, so the")
        print("   second meeting is acting on what the first one left.")
        print()
    return spread > 0.1


def check_not_cumulative(verbose=True):
    """2. But it does not simply add. It can subtract."""
    after1 = concurrence(expm(-1j * coupled() * EPISODE) @ start())
    gaps = np.linspace(0.0, 12.0, 2401)
    vals = np.array([concurrence(two_episodes(g)) for g in gaps])
    if verbose:
        print("2. DOES THE SECOND MEETING ADD TO THE FIRST?")
        print()
        print(f"   after one episode alone            C = {after1:.4f}")
        print(f"   best second meeting                C = {vals.max():.4f}"
              f"   at gap {gaps[vals.argmax()]:.3f}")
        print(f"   worst second meeting               C = {vals.min():.4f}"
              f"   at gap {gaps[vals.argmin()]:.3f}")
        print()
        print(f"   gaps that deepen the shared record: {np.mean(vals > after1):.0%}")
        print(f"   gaps that erode it:                 {np.mean(vals < after1):.0%}")
        print(f"   the worst case leaves {vals.min()/after1:.1%} of what one")
        print("   episode alone had established.")
        print()
        print("   Same two clocks, same coupling, same episode length. Only the")
        print("   time apart differs, and it decides whether meeting again")
        print("   builds the shared record or destroys it.")
        print()
    return bool(vals.min() < after1 and vals.max() > after1)


def check_what_it_is(verbose=True):
    """3. Name the thing correctly."""
    if verbose:
        print("3. WHAT THE SHARED RECORD ACTUALLY IS")
        print()
        print("   Not a memory: a memory is not deleted by remembering again.")
        print("   Not a ledger: entries do not cancel earlier entries.")
        print("   Not a child: nothing independent is created, and nothing")
        print("   survives on its own.")
        print()
        print("   It behaves like a standing wave between the two clocks. It is")
        print("   real while it holds. It exists only because both are there. Its")
        print("   size depends on the phase relationship between them, so a")
        print("   second contribution arriving at the wrong moment cancels rather")
        print("   than adds. Nothing about it is stored in either clock alone.")
        print()
    return True


if __name__ == "__main__":
    print("=" * 74)
    print("Two clocks meeting twice: does the second meeting add to the first?")
    print("=" * 74)
    print()
    a = check_not_independent()
    b = check_not_cumulative()
    c = check_what_it_is()
    print("=" * 74)
    print(f"all checks pass: {all((a, b, c))}")
    print("=" * 74)
    print()
    print("SCOPE. Calculation on a model Hamiltonian. NOT measured: no run in")
    print("this program performed couple, decouple, wait, re-couple. A run that")
    print("did would need to sweep the wait and would be looking for the")
    print("interference pattern above, which is the signature that distinguishes")
    print("a shared record that accumulates from one that can be erased.")
