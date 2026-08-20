# AQ-PAGE-WOOTTERS-IBM-18 — Two Interacting Clocks and the Rate They Share

**Status: specified, verified locally, not yet submitted.** Pre-registered
here before any QPU time.

## The question, and why it is the right one to end on

Papers 1 and 2 are minted (`10.5281/zenodo.21878783` v1.2.0,
`10.5281/zenodo.21878786` v1.3.0) and paper 3 is the synthesis. All three
converge on one fact:

> A local observable reports how much budget a subsystem spent. It cannot
> report who it was spent with.

Concurrence, purity, Bloch length, the clock-marginal witness, and both
geometric phases return *identical* numbers for `C = 0.85` and `C = 0`
(`relational-entanglement-network/theory/verify_one_fact.py`, agreement to
`1e-16`). That closed the door on reading a **partner** out of a local
**magnitude**.

It says nothing about **rates**, and a rate is a different column of the same
ledger. That is the gap this run occupies, and it is the question actually
asked: *when two clocks interact, is the joint rate they acquire knowable from
inside one of them?*

**The answer is yes, and it is not in tension with the through-line.** A
frequency says nothing about how much budget was spent; it says at what rate.
The programme's negative result and this positive one are about different
quantities, and together they say something sharper than either alone:

> A clock cannot see **who** it is entangled with. It can see **that** it is
> coupled, and at what rate, because coupling moves its own rate somewhere
> neither clock could have put it alone.

## What is measured

Two clocks, `w_A = 1.0`, `w_B = 1.8`, coupled by `g * X_A X_B`. The coupling
mixes both parity sectors, and the Bohr lines visible in a **single-qubit**
observable on clock A are

```
  omega_lo = E+ - E-        omega_hi = E+ + E-
  E+ = hypot((w_A + w_B)/2, g)      E- = hypot((w_A - w_B)/2, g)
```

At `g = 0` these are exactly `w_A` and `w_B`, and the second line's amplitude
**vanishes** — clock A sees one rate, its own. Any `g > 0` opens a second line
and pushes the pair apart to `hypot(Delta, 2g)`, strictly wider than the bare
detuning. **Level repulsion is the signature, and neither clock can push
itself.**

Verified exactly at every rung, parameter-free, in
`theory/verify_joint_mode.py`.

## The separable bound is proved, not fitted

This is the part that answers three failed gates.

> A two-level system under a time-independent Hamiltonian has exactly **one**
> Bohr gap. Any local observable on it therefore oscillates at exactly one
> frequency — whatever the state, whatever the observable. **Two resolved lines
> in a single-qubit signal cannot be produced separably.**

Checked over 4000 random `(local Hamiltonian, state, observable)` triples:
maximum lines found, **1**. No noise model enters, and no threshold is read off
a simulator. IBM-13 gate 1, IBM-16 gate 4 and IBM-17 gate 3 all failed for want
of exactly this.

## Honest scope

**The theory is exact and textbook** — these are normal modes, and the run does
not discover them. What it contributes is a certificate with a proved bound,
demonstrated against a separable control on hardware, plus one number that is
not known in advance.

**The compiled arm cannot surprise anyone.** `exp(-iHt)` on two qubits is exact
in **2 CZ** for every `t` (measured across all 120 propagators, error `2e-13`),
so depth is constant and the device Hamiltonian never integrates over `t` — `t`
is a parameter, not a duration. That is a feature: decoherence enters as a
fixed contrast factor, and a constant amplitude scaling does not move a
frequency.

**The idle arm can.** Two transmons parked in `|+>` are two clocks with an
always-on residual `ZZ` they did not ask for, and over a real delay that
coupling *does* integrate. It puts two lines in `<X_A>` split by exactly
`4*zeta`. The idle arm measures the chip's own residual coupling using the
instrument the ladder calibrates. **That value is not known in advance**, and
it is the one place this run can be surprised.

## Design

| | |
|---|---|
| couplings | `g = 0` (separable control), `0.40, 0.55, 0.70, 0.90` |
| time points | 24 per arm, `dt = 0.40` |
| bases | 2 (`XX`, `YY`) — the four marginals give `<X_A>, <Y_A>, <X_B>, <Y_B>` |
| idle arm | 24 delays, step 850 ns, span 20.4 µs, virtual `Rz` detuning 150 kHz |
| circuits | 288 |
| shots | 2000 each, 576 000 total |
| estimated QPU | ~155 s |
| estimator | ESPRIT, model order 3, keep 2 strongest |

## Gates — every one stated against an arm measured in the same job

1. **Separable arm is the quietest.** The `g = 0` arm's `sigma_2/sigma_1` is
   below every coupled rung's.
2. **Every rung > 10 sd over `g = 0`.** Two-line certificate, against the
   run's own separable arm and its own bootstrap noise floor.
3. **Level repulsion, monotone.** Every rung's splitting exceeds the detuning
   *measured in-run from the `g = 0` arm* by ≥ 5 sd, and splittings increase
   with `g`.
4. **The parameter-free law beats the constant model by 10×.** `chi^2` of
   `hypot(Delta_measured, 2g)` — nothing fitted — against `chi^2` of the best
   "splitting does not depend on `g`" model. Null value of the statistic is 1.

**The idle arm is deliberately not a gate.** An unresolved residual coupling is
an upper bound, not a failure; scoring it pass/fail would either reward a noise
fluctuation or penalise a clean chip. It is reported with its own significance
and the certificate stands on gates 1–4 whatever it says.

## Pitfalls this run was built against, and the ones it caught

Each item cost a previous run:

- layout pinned and verified post-transpile, submit aborts on drift (IBM-16)
- `.operational` / `.status_msg` read properly, aborts (IBM-15)
- calibration-vs-job freshness recorded (IBM-14)
- degeneracy preflight (a rung was chosen degenerate three times)
- gates stated relative to in-run arms, never to a dry-run number (IBM-17 gate 3)
- controls built and submitted **first**, in circuit order
- `--analyze` always writes what it prints (IBM-16)

**Six defects were caught during construction, before any QPU time:**

| what | how it would have read |
|---|---|
| **Endianness** — `numpy.kron` is big-endian, qiskit `unitary` is little-endian | clocks A and B silently swapped; dry run gave detuning `-0.7969` |
| **Vacuous depth gate** — sampled only `g=0` and idle circuits, which need no entangling gate | `max 2Q 0`, a gate that could not fail (IBM-13 gate 1 verbatim) |
| **Vacuous idle gate** — `None or ...` scored "measured nothing" as PASS | a clean chip would have passed by producing no data |
| **`rz` sign** — qiskit `rz(lam) = exp(-i lam Z/2)` | idle line at negative frequency, filtered out, null test returned `nan` |
| **Gate 4 used shot-noise error bars as the total budget** | failed by `0.003` on the *simulator*; IBM-17 gate 3's mistake in a new hat |
| **Ladder rode its own threshold** — lowest rung placed at exactly 5.1 sd against a 5 sd gate | gate 3 failed on a third of simulated runs through scatter alone |

Two more were mine in the estimator rather than the run, and both looked
exactly like the physics failing:

- **Exact-order fitting** left broadband noise nowhere to go, biasing the
  splitting inward by `-0.09` to `-0.21`. Over-modelling by one fixed it.
- **A hard `gamma > 0` acceptance cut** discarded half the good fits, because
  `gamma` is non-negative but its *estimate* scatters either side of zero.
  Detection ran at 7–48% with the cut and **100%** without it, on identical
  data.

And the sharpest one, in the idle arm:

> A bootstrap over counts captures **shot noise only**. The idle arm's signal
> also decays across 20 µs of real `T2`, and forcing a two-line fit onto a
> single *decaying* line invents a splitting that count-resampling cannot see.
> On a simulator carrying **no static `ZZ` whatsoever**, the bootstrap version
> reported `107 ± 26 kHz` — a **4.2 sd detection of a coupling that does not
> exist**. The null is now generated parametrically from a one-damped-line fit,
> and the same simulator correctly returns "not resolved".

## Where D-LinOSS enters, and what it has to beat

D-LinOSS runs **offline, on the downloaded dataset**, replaying the archived
trajectories as parameters to learn what happened — not as an online witness
and never in the certification chain.

The fit is exact rather than analogical: a D-LinOSS layer's eigenvalues are
`lambda_j = exp((-gamma_j + i omega_j) dt)`, which is precisely the
parameterisation the classical estimators solve for in closed form. Its only
possible edge is robustness — it sees many trajectories and can share structure
across couplings, where the classical methods solve each trajectory alone.

**Pre-registered baseline, measured before the run and stated in advance:**

| method | mean \|splitting error\| | two-line rate |
|---|---|---|
| **ESPRIT** | **0.0199** | 100% |
| matrix pencil | 0.0454 | 100% |
| Prony | 0.9409 | 93% |

D-LinOSS is reported against ESPRIT on the same archived trajectories,
**whatever the outcome**. Every recorded `D-LinOSS − ridge` value across this
campaign was negative; there is no reason to expect otherwise, and the result
is reported either way.

## Reproduce

```
python theory/verify_joint_mode.py              # the physics, exact
python theory/verify_joint_mode_estimation.py   # feasibility at 2000 shots
python theory/spectral_estimators.py            # estimator self-test
python hardware/pw_ibm18_joint_mode.py --preflight
python hardware/pw_ibm18_joint_mode.py --dry
```
