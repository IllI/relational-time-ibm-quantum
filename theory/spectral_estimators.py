#!/usr/bin/env python3
"""Classical parametric line-finders: Prony, matrix pencil, ESPRIT.

These recover (frequency, damping, amplitude) triples from a short, noisy,
uniformly-sampled complex signal

    s[n] = sum_k a_k * exp((-gamma_k + i omega_k) * n * dt)

which is exactly the form of a coupled-clock trajectory read out as
<X_A>(t) + i<Y_A>(t). They are decades old, they have no free parameters
beyond the assumed model order, and they are the BASELINE any learned model in
this programme has to beat before it is allowed to claim anything.

WHY THIS FILE EXISTS SEPARATELY. Every recorded `D-LinOSS - ridge` value across
this campaign was negative. If a sequence model is going to be pointed at the
replayed IBM-18 trajectories, the honest comparison has to be against the
methods actually designed for this task, not against a linear fit. All three
are here so the comparison is run on identical data by identical code paths.

RELATION TO D-LinOSS. A D-LinOSS layer's eigenvalues are
lambda_j = exp((-gamma_j + i omega_j) dt) -- the same parameterisation these
estimators solve for in closed form. The learned model's only possible edge is
robustness: it sees many trajectories and can share structure across them,
where these solve each trajectory alone.

    python theory/spectral_estimators.py        # self-test on synthetic data
"""

from __future__ import annotations

import numpy as np


def _hankel(s, L):
    N = len(s)
    return np.array([s[i:i + L] for i in range(N - L + 1)])


def _poles_to_lines(z, dt):
    """Convert discrete-time poles to (omega, gamma), positive frequencies."""
    out = []
    for zk in z:
        if abs(zk) < 1e-12:
            continue
        w = float(np.angle(zk)) / dt
        gam = float(-np.log(abs(zk))) / dt
        out.append((w, gam))
    return out


def esprit(s, dt, order=2):
    """ESPRIT via shift invariance of the signal subspace. The default."""
    s = np.asarray(s, dtype=complex)
    L = max(order + 1, len(s) // 2)
    H = _hankel(s, L)
    if min(H.shape) <= order:
        raise ValueError("signal too short for this model order")
    U, sv, _ = np.linalg.svd(H, full_matrices=False)
    Us = U[:, :order]
    z = np.linalg.eigvals(np.linalg.pinv(Us[:-1]) @ Us[1:])
    return _poles_to_lines(z, dt), sv


def matrix_pencil(s, dt, order=2, pencil=None):
    """Hua-Sarkar matrix pencil. Same subspace, different pencil parameter."""
    s = np.asarray(s, dtype=complex)
    N = len(s)
    L = pencil if pencil is not None else N // 3
    L = int(np.clip(L, order + 1, N - order - 1))
    Y = _hankel(s, L + 1)
    U, sv, Vh = np.linalg.svd(Y, full_matrices=False)
    V = Vh.conj().T[:, :order]
    # right singular vectors carry the CONJUGATE signal, so the poles come
    # back mirrored about the real axis; undo that rather than mirroring
    # the acceptance test, which would silently admit negative dampings.
    z = np.conj(np.linalg.eigvals(np.linalg.pinv(V[:-1]) @ V[1:]))
    return _poles_to_lines(z, dt), sv


def prony(s, dt, order=2):
    """Original Prony: least-squares linear prediction, then polynomial roots."""
    s = np.asarray(s, dtype=complex)
    N = len(s)
    if N < 2 * order + 1:
        raise ValueError("signal too short for this model order")
    A = _hankel(s[:-1], order)
    b = s[order:]
    a, *_ = np.linalg.lstsq(A, b, rcond=None)
    z = np.roots(np.concatenate(([1.0], -a[::-1])))
    return _poles_to_lines(z, dt), None


def amplitudes(s, lines, dt):
    """Least-squares complex amplitudes for a fixed set of poles."""
    n = np.arange(len(s))
    M = np.column_stack([np.exp((-g + 1j * w) * n * dt) for w, g in lines])
    a, *_ = np.linalg.lstsq(M, np.asarray(s, dtype=complex), rcond=None)
    resid = float(np.linalg.norm(M @ a - s) / max(np.linalg.norm(s), 1e-12))
    return a, resid


GAMMA_FLOOR = None      # relative by default; see below, and NOT zero
MODEL_ORDER = 3         # over-model by one, keep the two strongest


def fit(s, dt, order=MODEL_ORDER, method="esprit", gamma_floor=GAMMA_FLOOR,
        keep=None):
    """Fit `order` damped exponentials; return lines sorted by |amplitude|.

    TWO CHOICES HERE COST NOTHING AND WERE WORTH A FACTOR OF TEN.

    OVER-MODELLING. Fitting exactly two poles to a two-line signal leaves
    broadband noise nowhere to go, so it is absorbed into the two poles and
    biases them inward -- measured at -0.09 to -0.21 on the splitting. Fitting
    three and keeping the two strongest drops that bias below 0.02.

    THE DAMPING FLOOR IS NEGATIVE, DELIBERATELY. gamma is a decay rate and is
    physically non-negative, but its ESTIMATE scatters either side of the true
    value. A hard gamma > 0 cut therefore discards roughly half the good fits
    and looks exactly like a failure to resolve the line: detection ran at
    7-48% with the cut and 100% without it, on identical data. Rejecting a
    correct fit because a nuisance parameter landed on the wrong side of zero
    is a filtering bug, not a null result.
    """
    f = {"esprit": esprit, "matrix_pencil": matrix_pencil, "prony": prony}[method]
    lines, sv = f(s, dt, order)
    if gamma_floor is None:
        # RELATIVE to the window, because gamma carries units. A fixed -0.2 is
        # sensible when the window is ~8 (the coupled ladder) and absurd when
        # dt is 850 ns and gamma runs to 1e4 (the idle arm), where it rejected
        # every pole and left the null undefined. -3/window allows the estimate
        # to scatter negative by up to e^3 of growth across the record.
        gamma_floor = -3.0 / max(len(s) * dt, 1e-30)
    lines = [(w, g) for w, g in lines if w > 1e-9 and g > gamma_floor]
    if not lines:
        return [], 1.0, sv
    a, resid = amplitudes(s, lines, dt)
    order_idx = np.argsort(-np.abs(a))
    if keep is not None:
        order_idx = order_idx[:keep]
        lines2 = [lines[i] for i in order_idx]
        a, resid = amplitudes(s, lines2, dt)
        return ([(lines2[i][0], lines2[i][1], float(abs(a[i])))
                 for i in np.argsort(-np.abs(a))], resid, sv)
    return ([(lines[i][0], lines[i][1], float(abs(a[i]))) for i in order_idx],
            resid, sv)


def splitting(s, dt, method="esprit"):
    """The observable: gap between the two strongest lines. None if <2 found."""
    lines, _, _ = fit(s, dt, method=method, keep=2)
    if len(lines) < 2:
        return None
    w = sorted(x[0] for x in lines)
    return w[1] - w[0]


def sv_ratio(s):
    """THE TWO-LINE CERTIFICATE: sigma_2 / sigma_1 of the Hankel matrix.

    The classical model-order statistic. One line makes the Hankel matrix rank
    one and sigma_2 sits at the noise floor; a second line lifts it clear.

    This REPLACED a residual ratio r1/r2, which is the obvious thing to write
    and is badly conditioned: its denominator can be near zero by luck, and on
    the separable arm it gave 2.49 +- 7.34 -- an error bar three times the
    value. sigma_2/sigma_1 gave 0.0143 +- 0.0022 on the same data.
    """
    s = np.asarray(s, dtype=complex)
    H = _hankel(s, len(s) // 2)
    sv = np.linalg.svd(H, compute_uv=False)
    return float(sv[1] / max(sv[0], 1e-15))


def model_order_ratio(s, dt):
    """Evidence for TWO lines over ONE, as a residual ratio.

    SUPERSEDED by sv_ratio() -- kept because it is the natural thing to reach
    for and because its instability is worth recording. The denominator r2 can
    be near zero by chance, so on separable data this returned 2.49 +- 7.34.
    Do not gate on it.
    """
    r1 = fit(s, dt, order=1, keep=1)[1]
    r2 = fit(s, dt, order=2, keep=2)[1]
    return r1 / max(r2, 1e-12), r1, r2


def _self_test():
    dt = 0.35
    n = np.arange(24)
    truth = [(0.9670, 0.05, 1.0), (1.8614, 0.05, 0.30)]
    s = sum(a * np.exp((-g + 1j * w) * n * dt) for w, g, a in truth)
    print("synthetic two-line signal, 24 points, dt = 0.35, no noise")
    print(f"  truth: {[(round(w,4), round(a,3)) for w, _, a in truth]}")
    print()
    print("  method            recovered frequencies        residual")
    ok = True
    for m in ("esprit", "matrix_pencil", "prony"):
        lines, resid, _ = fit(s, dt, order=2, method=m, keep=2)
        got = sorted(w for w, _, _ in lines)
        err = max(abs(got[i] - sorted(w for w, _, _ in truth)[i])
                  for i in range(min(2, len(got)))) if len(got) == 2 else 9.9
        ok &= err < 1e-6
        print(f"  {m:16s}  {[round(w, 4) for w in got]}      {resid:.2e}")
    print()
    print(f"  all three exact on clean data: {ok}")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if _self_test() else 1)
