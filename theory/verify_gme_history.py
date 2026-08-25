#!/usr/bin/env python3
"""IBM-20 design check: can the history state be certified NOT biseparable?

WHY THIS QUESTION AND NOT ANOTHER. The program's negative result is complete
for correlation magnitudes: pairwise concurrence, purity, Bloch length, the
clock-marginal witness and both geometric phases all sit on one conserved
budget, and verify_multipartite_budget.py showed the 3-tangle cannot escape it
either, because the 3-tangle is DEFINED as that budget's remainder. Asking for
a new shared magnitude is malformed.

This asks something different in kind. Not "is there a quantity that escapes
the budget" but "which model class can reproduce the measured data at all".
Those are separate boundaries: one is about conserved quantities, the other is
about physical-state identifiability. A laptop can compute a Bell pair's
statistics perfectly and the pair is still not separable.

THE CLAIM WORTH BUYING QPU TIME FOR. The Page-Wootters history state couples a
clock to a system whose parts are themselves interacting. If the state is
genuinely tripartite entangled, then the temporal correlation CANNOT be split
off from the system's internal structure -- there is no way to write the state
as a mixture of clock-vs-system splits, nor of any other split. That is a
statement about model class, and no classical or biseparable model reproduces
it, however cheaply the circuit simulates.

THE BOUND IS PROVED, NOT FITTED, and it is the same instrument the program
already uses one level down. For a pure target |psi>, every biseparable state
rho obeys

    <psi| rho |psi>  <=  max over bipartitions M of  lambda_max(rho_M)

with lambda_max the largest eigenvalue of the reduced state across that split
(Bourennane et al., PRL 92, 087902, 2004; Guhne & Toth, Phys. Rep. 474, 1,
2009). IBM-4 and IBM-10 used exactly this with two parties. Nothing new is
assumed; the parties go from two to three.

WHAT THIS FILE DECIDES BEFORE ANY QPU TIME:
  1. Which system interaction leaves the most headroom between 1 and the
     biseparable bound. No headroom, no experiment.
  2. That the bound actually holds, checked adversarially rather than trusted.
  3. How many measurement settings the fidelity costs.
  4. Whether the headroom survives realistic noise at a buyable shot count.

    python theory/verify_gme_history.py
"""

from __future__ import annotations

import itertools

import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
PAULI = {"I": I2, "X": X, "Y": Y, "Z": Z}
PLUS = np.array([1, 1], dtype=complex) / np.sqrt(2)

SHOTS = 4000


def kron(*ops):
    out = np.array([[1.0 + 0j]])
    for o in ops:
        out = np.kron(out, o)
    return out


def system_hamiltonian(kind, J=1.0):
    """The interaction the system's two halves undergo between clock ticks."""
    if kind == "ZZ":          # the OAT interaction of paper 1
        return J * kron(Z, Z)
    if kind == "XX":          # the coupling of IBM-18
        return J * kron(X, X)
    if kind == "XXYY":        # exchange
        return J * (kron(X, X) + kron(Y, Y)) / 2
    raise ValueError(kind)


def history_state(kind, theta, d=2, psi0=None):
    """|Psi> = (1/sqrt d) sum_t |t>_C (x) U^t |psi0>_AB, clock first.

    The clock register holds d time steps in log2(d) qubits. Parties for the
    certification are (clock, A, B); when d > 2 the clock qubits are one party.
    """
    psi0 = kron(PLUS, PLUS).ravel() if psi0 is None else psi0
    H = system_hamiltonian(kind)
    E, V = np.linalg.eigh(H)
    out = []
    for t in range(d):
        U = V @ np.diag(np.exp(-1j * E * theta * t)) @ V.conj().T
        out.append(U @ psi0)
    psi = np.concatenate(out) / np.sqrt(d)
    return psi / np.linalg.norm(psi)


def _reduced(psi, dims, keep):
    """Reduced density matrix on `keep` (tuple of party indices)."""
    n = len(dims)
    t = psi.reshape(dims)
    keep = tuple(sorted(keep))
    drop = tuple(i for i in range(n) if i not in keep)
    perm = keep + drop
    t = np.transpose(t, perm)
    dk = int(np.prod([dims[i] for i in keep])) or 1
    t = t.reshape(dk, -1)
    return t @ t.conj().T


def bisep_bound(psi, dims):
    """max over bipartitions of lambda_max -- the PROVED biseparable ceiling."""
    n = len(dims)
    best, where = 0.0, None
    for r in range(1, n // 2 + 1):
        for keep in itertools.combinations(range(n), r):
            lam = float(np.linalg.eigvalsh(_reduced(psi, dims, keep)).max())
            if lam > best:
                best, where = lam, keep
    return best, where


def check_headroom(verbose=True):
    """1. Which interaction leaves room between 1 and the bound?"""
    if verbose:
        print("1. HEADROOM -- how far above the biseparable ceiling can we get?")
        print()
        print("   interaction   theta/pi   bisep bound   headroom   tightest split")
    best = None
    for kind in ("ZZ", "XX", "XXYY"):
        for frac in (0.25, 0.5, 0.75, 1.0):
            theta = frac * np.pi
            psi = history_state(kind, theta, d=2)
            b, where = bisep_bound(psi, (2, 2, 2))
            head = 1.0 - b
            if best is None or head > best[0]:
                best = (head, kind, frac, b)
            if verbose:
                names = "".join("CAB"[i] for i in where)
                print(f"   {kind:11s}   {frac:6.2f}     {b:.4f}      "
                      f"{head:.4f}     {names} | rest")
    if verbose:
        print()
        print(f"   best: {best[1]} at theta = {best[2]:.2f} pi, "
              f"bound {best[3]:.4f}, headroom {best[0]:.4f}")
        print("   For reference a GHZ state has bound 0.5000 and headroom")
        print("   0.5000; that is the most any three-qubit state can offer.")
        print()
    return best


def check_bound_adversarially(kind, theta, verbose=True, trials=40000):
    """2. THE BOUND. Search biseparable states for one that beats it."""
    psi = history_state(kind, theta, d=2)
    dims = (2, 2, 2)
    bound, _ = bisep_bound(psi, dims)
    rng = np.random.default_rng(20)
    worst, worst_split = 0.0, None
    for _ in range(trials):
        # a biseparable pure state: entangled across one split, product across it
        split = rng.integers(0, 3)
        keep = (split,)
        rest = tuple(i for i in range(3) if i != split)
        a = rng.normal(size=2) + 1j * rng.normal(size=2)
        b = rng.normal(size=4) + 1j * rng.normal(size=4)
        a /= np.linalg.norm(a)
        b /= np.linalg.norm(b)
        full = np.zeros(8, dtype=complex)
        for i in range(2):
            for j in range(4):
                idx = [0, 0, 0]
                idx[keep[0]] = i
                idx[rest[0]] = j // 2
                idx[rest[1]] = j % 2
                full[idx[0] * 4 + idx[1] * 2 + idx[2]] = a[i] * b[j]
        f = float(abs(np.vdot(psi, full)) ** 2)
        if f > worst:
            worst, worst_split = f, keep[0]
    ok = worst <= bound + 1e-9
    if verbose:
        print("2. THE BOUND, checked adversarially rather than trusted")
        print()
        print(f"   proved biseparable ceiling      {bound:.6f}")
        print(f"   best of {trials} random biseparable states  {worst:.6f}")
        print(f"   party held apart in the best one: {'CAB'[worst_split]}")
        print(f"   no biseparable state beat the ceiling -> {ok}")
        print()
        print("   This is the same instrument as IBM-4 and IBM-10's separable")
        print("   bound, with the parties raised from two to three. It rests on")
        print("   a published theorem, not on a noise model or a dry run.")
        print()
    return ok, bound


def pauli_decomposition(psi, n=3):
    """Terms of |psi><psi| in the Pauli basis, and the settings they cost."""
    rho = np.outer(psi, psi.conj())
    terms = {}
    for labels in itertools.product("IXYZ", repeat=n):
        P = kron(*[PAULI[c] for c in labels])
        c = float(np.real(np.trace(P @ rho))) / (2 ** n)
        if abs(c) > 1e-9:
            terms["".join(labels)] = c
    # group into tensor-product-basis settings: two terms share a setting when
    # they agree on every qubit where neither is the identity
    settings = []
    for lab in sorted(terms, key=lambda s: s.count("I")):
        placed = False
        for g in settings:
            if all(a == b or a == "I" or b == "I" for a, b in zip(lab, g)):
                merged = "".join(a if a != "I" else b for a, b in zip(lab, g))
                g_i = settings.index(g)
                settings[g_i] = merged
                placed = True
                break
        if not placed:
            settings.append(lab)
    return terms, settings


def check_cost(kind, theta, verbose=True):
    """3. What does the fidelity cost in measurement settings?"""
    psi = history_state(kind, theta, d=2)
    terms, settings = pauli_decomposition(psi)
    if verbose:
        print("3. MEASUREMENT COST")
        print()
        print(f"   non-zero Pauli terms in the target projector: {len(terms)}")
        print(f"   tensor-product-basis settings needed:         {len(settings)}")
        print(f"   settings: {sorted(settings)}")
        print()
        print(f"   at {SHOTS} shots per setting that is "
              f"{len(settings) * SHOTS:,} shots for one fidelity point.")
        print()
    return len(settings)


def bisep_control(kind, theta):
    """A state that is biseparable BY CONSTRUCTION and must NOT pass.

    Clock in a product with an entangled system pair. It carries real
    entanglement -- the AB pair is maximally entangled -- so passing the
    witness on it would mean the witness detects entanglement rather than
    GENUINE TRIPARTITE entanglement. IBM-19 needed a positive control to prove
    the instrument fires; this needs a negative one to prove it can refuse.
    """
    clock = PLUS
    bell = np.array([1, 0, 0, 1], dtype=complex) / np.sqrt(2)
    return np.kron(clock, bell)


def _settings_correlators(rho, settings, terms, shots, rng):
    """Estimate every Pauli term from sampled counts, honestly.

    Terms sharing a measurement setting are estimated from the SAME counts and
    are therefore correlated. An analytic per-term error bar misses that, which
    is why this samples rather than propagating a formula.
    """
    rot = {"X": np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2),
           "Y": np.array([[1, -1j], [1, 1j]], dtype=complex) / np.sqrt(2),
           "Z": I2, "I": I2}
    est = {}
    for setting in settings:
        U = kron(*[rot[c] for c in setting])
        probs = np.real(np.diag(U @ rho @ U.conj().T))
        probs = np.clip(probs, 0, None)
        probs /= probs.sum()
        counts = rng.multinomial(shots, probs) / shots
        for lab in terms:
            if lab == "I" * len(setting) or lab in est:
                continue
            if not all(a == b or a == "I" for a, b in zip(lab, setting)):
                continue
            v = 0.0
            for outcome in range(len(probs)):
                bits = [(outcome >> (len(setting) - 1 - q)) & 1
                        for q in range(len(setting))]
                par = sum(b for c, b in zip(lab, bits) if c != "I") % 2
                v += (1 - 2 * par) * counts[outcome]
            est[lab] = v
    return est


def estimate_fidelity(rho, psi_target, shots, rng):
    terms, settings = pauli_decomposition(psi_target)
    est = _settings_correlators(rho, settings, terms, shots, rng)
    n = len(psi_target).bit_length() - 1
    F = terms.get("I" * n, 0.0)
    for lab, c in terms.items():
        if lab != "I" * n:
            F += c * est.get(lab, 0.0)
    return float(F)


def check_noise(kind, theta, n_settings, verbose=True):
    """4. Does the headroom survive real shot noise and depolarizing?"""
    psi = history_state(kind, theta, d=2)
    bound, _ = bisep_bound(psi, (2, 2, 2))
    rho_ideal = np.outer(psi, psi.conj())
    rng = np.random.default_rng(2020)
    if verbose:
        print("4. NOISE -- sampled, not propagated from a formula")
        print()
        print("   depolarizing p   F (mean +- sd)     ceiling   margin   sigma")
    ok = False
    for p in (0.0, 0.05, 0.10, 0.20, 0.30, 0.50):
        rho = (1 - p) * rho_ideal + p * np.eye(8) / 8
        vals = np.array([estimate_fidelity(rho, psi, SHOTS, rng)
                         for _ in range(300)])
        m, sd = float(vals.mean()), float(vals.std())
        sig = (m - bound) / max(sd, 1e-12)
        if p <= 0.20 and sig > 5:
            ok = True
        if verbose:
            print(f"      {p:.2f}         {m:.4f} +- {sd:.4f}    {bound:.4f}"
                  f"   {m - bound:+.4f}  {sig:6.1f}")
    # the control must FAIL
    ctrl = bisep_control(kind, theta)
    rho_c = np.outer(ctrl, ctrl.conj())
    vals = np.array([estimate_fidelity(rho_c, psi, SHOTS, rng)
                     for _ in range(300)])
    ctrl_ok = (vals.mean() + 3 * vals.std()) < bound
    if verbose:
        print()
        print("   NEGATIVE CONTROL -- clock in a product with a Bell pair,")
        print("   biseparable by construction, carrying real entanglement:")
        print(f"      F = {vals.mean():.4f} +- {vals.std():.4f}   "
              f"ceiling {bound:.4f}   stays below at 3 sd: {ctrl_ok}")
        print()
        print("   That control is what separates 'detects genuine tripartite")
        print("   entanglement' from 'detects entanglement'. Without it a")
        print("   passing number proves neither.")
        print(f"   certifiable with margin, and the control refuses -> "
              f"{ok and ctrl_ok}")
        print()
    return ok and ctrl_ok


def check_what_it_excludes(kind, theta, verbose=True):
    """What passing actually rules out, stated before the run."""
    psi = history_state(kind, theta, d=2)
    bound, _ = bisep_bound(psi, (2, 2, 2))
    if verbose:
        print("5. WHAT A PASS WOULD AND WOULD NOT ESTABLISH")
        print()
        print(f"   Passing F > {bound:.4f} excludes EVERY biseparable state:")
        print("     - clock separable from the system pair")
        print("     - system half A separable from clock-plus-B")
        print("     - system half B separable from clock-plus-A")
        print("     - and every mixture of those three")
        print()
        print("   In words: the temporal correlation cannot be split off from")
        print("   the system's internal entanglement. The history state is one")
        print("   object, not a clock attached to a separately-entangled pair.")
        print()
        print("   It does NOT establish computational advantage, and the")
        print("   circuit is trivially simulable on a laptop. Those are")
        print("   different boundaries: simulability is about complexity, this")
        print("   is about which physical states reproduce the data.")
        print()
    return True


if __name__ == "__main__":
    print("=" * 74)
    print("IBM-20 design check: certifying the history state is not biseparable")
    print("=" * 74)
    print()
    best = check_headroom()
    kind, frac = best[1], best[2]
    theta = frac * np.pi
    ok_bound, bound = check_bound_adversarially(kind, theta)
    n_set = check_cost(kind, theta)
    ok_noise = check_noise(kind, theta, n_set)
    check_what_it_excludes(kind, theta)
    print("=" * 74)
    print(f"buildable as specified: {all((ok_bound, ok_noise))}")
    print("=" * 74)
