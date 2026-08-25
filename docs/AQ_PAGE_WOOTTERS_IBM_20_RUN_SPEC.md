# AQ-PAGE-WOOTTERS-IBM-20 — Is the History State Genuinely Tripartite?

**Status: specified, verified locally, not yet submitted.** Pre-registered here
before any QPU time.

## Why this run, and why not another

The program's negative result is complete for correlation **magnitudes**.
Pairwise concurrence, purity, Bloch length, the clock-marginal witness and both
geometric-phase constructions all sit on one conserved budget, and
`verify_multipartite_budget.py` showed the 3-tangle cannot escape it either —
the 3-tangle *is* that budget's remainder, so asking whether it escapes is
malformed. That line is closed.

This run asks a different kind of question. Not *"does some quantity escape the
budget"* but *"which class of physical states can reproduce the data at all"*.

Those are different boundaries, and keeping them apart matters:

> **Efficient classical simulability is a statement about computational
> complexity. Separability is a statement about physical-state identifiability.**
> A laptop computes a Bell pair's statistics perfectly and the pair is still not
> separable.

This run measures the second. Every circuit in it is trivially simulable, and
that is irrelevant to what it certifies. Recent commentary has emphasised that
apparent quantum structure and efficient classical simulability routinely
coexist on present hardware, which makes the choice of certification target the
thing that decides whether a run was worth buying. The target here is chosen so
that **passing changes the admissible model class**.

## The claim

A Page–Wootters history state couples a clock to a system whose two halves
interact with each other. If that state is genuinely tripartite entangled, then
the temporal correlation **cannot be split off** from the system's internal
entanglement — no clock-versus-system split reproduces it, and neither does any
other split.

> The history state is one object, not a clock attached to a separately
> entangled pair.

## The ceiling is a theorem, not a fitted number

For a pure target, every biseparable state obeys

> fidelity ≤ the largest eigenvalue of the reduced state, maximised over all
> bipartitions

(Bourennane *et al.*, PRL **92**, 087902, 2004; Gühne & Tóth, Phys. Rep.
**474**, 1, 2009). IBM-4 and IBM-10 already used this with two parties. Here the
parties go from two to three and nothing else changes — no new assumption, no
threshold read off a simulator.

Checked adversarially rather than trusted: **40 000 random biseparable states,
best fidelity 0.4850 against a ceiling of 0.5000.** None beat it.

## The ladder carries its own negative control

The ceiling moves with the coupling angle, and the physics supplies a rung where
certification is impossible:

| θ/π | ceiling | settings | 2Q gates | state |
|---|---|---|---|---|
| 0.25 | 0.8536 | 8 | 4 | entangled |
| 0.50 | **0.5000** | 5 | 3 | GHZ-class, all marginals maximally mixed |
| 0.75 | 0.8536 | 8 | 4 | entangled |
| 1.00 | **1.0000** | 1 | 0 | **product — cannot certify, by construction** |

At θ = π the evolution is `exp(−iπ Z_A Z_B) = −I`, the history state collapses to
a product, and the ceiling rises to exactly 1. **A run that "certifies" there has
a broken analysis, not a discovery.**

A second control is prepared separately: the clock in a product with a Bell
pair. It is biseparable by construction *while carrying a full ebit*, and it must
also refuse. That control is what separates "detects genuine tripartite
entanglement" from merely "detects entanglement".

## Design

| | |
|---|---|
| qubits | 3 — clock, system A, system B |
| layout | a path with system B in the middle, adjacent to both others |
| ladder | θ/π = 0.25, 0.50, 0.75, 1.00 |
| controls | Bell control (5 settings), readout calibration (8), drift references (10) |
| circuits | 45 |
| shots | 4000 each, 180 000 total |
| estimated QPU | ~50 s |
| submission order | randomised, fixed seed |

The state preparation is three Hadamards and a `CX–Rz–CX–Rz–CX` sandwich:
conjugating `Z_B` by `CX(A,B)` turns it into `Z_A Z_B`, so a controlled `Rz`
between two `CX` gates is *exactly* the controlled evolution. Maximum four
two-qubit gates on any rung.

## Gates

1. **The π/2 rung certifies** at more than 5 sd above its ceiling.
2. **The Bell control refuses** — stays below the ceiling at 3 sd.
3. **The product rung refuses** — cannot exceed a ceiling of 1.
4. **Off-centre rungs certify** against their own higher ceiling of 0.8536.
5. **Margins order as predicted** — largest at θ = π/2, negative at θ = π. This
   tests the ceiling's θ-dependence, which is parameter-free.

Gates 2 and 3 are refusals, and they are what make gate 1 mean anything. An
analysis that inflated fidelity would pass gate 1 and fail both of them.

**Gates use the raw fidelity, not the readout-mitigated one.** Unconstrained
matrix-inversion mitigation overshoots — a dry run returned 1.0045, which is
unphysical — and a certificate that needs a correction to clear its ceiling is
leaning on the correction rather than on the device. The mitigated value is
reported alongside and flagged when it exceeds 1. **The certificate holds
without mitigation**, which is the stronger statement.

## Defects caught in design, before any QPU time

| what | how it would have read |
|---|---|
| **Endianness** — Pauli labels are written clock-first, qiskit's `q0` is least significant | circuit-to-target overlap 0.25 instead of 1.0; the clock must sit on the highest-index wire |
| **A spurious phase correction** — added `p(−θ)` on the clock believing the controlled sandwich needed it | overlap became `cos²(θ/2)`; the sandwich is already exact |
| **An analytic error bar** for the fidelity, propagated from a formula | terms sharing a measurement setting are correlated; the estimate is now sampled through the whole pipeline |
| **Gating on the mitigated fidelity** | mitigation overshoot past 1 could push a marginal rung over its ceiling |

## What a pass establishes, and what it does not

**Passing excludes every biseparable state** — clock separable from the system
pair, either system half separable from the rest, and every mixture of those.

**It does not establish computational advantage**, and no part of this run
attempts to. The circuits are trivially simulable. That is a different boundary,
and conflating the two is the error this design is built to avoid.

## Reproduce

```
python theory/verify_gme_history.py
python hardware/pw_ibm20_gme_history.py --preflight
python hardware/pw_ibm20_gme_history.py --dry
```
