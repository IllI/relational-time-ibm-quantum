# AQ-PAGE-WOOTTERS-IBM-19 — The Certificate Is Silent on Entanglement

**Executed 2026-08-20 on `ibm_fez`.** Job `da3adjk3jnrc73aeqk1g`, 252 circuits,
406 000 shots, pair `[135, 139]` **pinned and verified**. Calibration
**brackets the job at −0.3 h**. **All five gates pass.**

> **`ibm_fez`, not `ibm_marrakesh`.** IBM-18 ran on `ibm_marrakesh`. The pair
> indices coincide, but these are different physical qubits on a different
> chip. That makes the agreement below a **cross-device replication** rather
> than a same-chain comparison — stronger in one way, and not a controlled
> pairing in another. The submit banner claimed "same as IBM-18" and was wrong;
> it now compares backend as well as indices.

## The result

> On a state with tomographically confirmed concurrence **0.744 (95% lower
> bound 0.710)**, the rate certificate reads **silent**, and it does so to
> within **0.7 standard deviations** of a separable control whose clock A is in
> *exactly* the same reduced state. In the same job, on the same pair, a
> genuinely coupled arm **fires** at 0.2006 against a control floor of 0.0371.

```
 arm                        lines            sigma2/sigma1    verdict
 entangled, decoupled    [0.9972, 6.56]        0.0323         silent
 matched control (C=0)   [1.0202, 3.88]        0.0371 +- 0.0042
 COUPLED g=0.90          [0.6876, 2.6612]      0.2006         FIRES
 entangled, real idle    [655.8 kHz, ...]      0.0249         silent
```

```
 what a real second frequency is worth   0.1635
 what entanglement is worth              0.0048 +- 0.0071   (0.7 sd)
 3-sigma upper bound                     15.9% of a real coupling signal
```

**The entangled arm is if anything QUIETER than the separable control**
(0.0323 against 0.0371). There is no hint of a signal to explain away.

## Tomography — the loophole is closed

```
 prep          C        95% lower    purity
 ent        0.7442      0.7103       0.9369
 ent+delay  0.3769      0.3528       0.5890
 mix        0.0318      0.0101       0.6464
```

Without this the null would be worthless: a single line is equally well
explained by the entanglement having decohered. It had not. Entanglement even
survives the full 20 µs idle arm at `C = 0.377`, so **that** arm's silence is
interpretable too.

## The positive control also replicates IBM-18 on different hardware

```
 g = 0.90    measured lines   0.6876, 2.6612    splitting 1.9736
             exact prediction 0.6794, 2.6492    splitting 1.9698
```

**0.2% on the splitting, parameter-free, on a chip IBM-18 never touched.**

## What the two runs now say together

| | reads | blind to |
|---|---|---|
| local **magnitudes** (papers 1–3) | budget spent | *who* it was spent with |
| local **rates** (IBM-18, IBM-19) | present coupling | accumulated entanglement |

> **A clock cannot see who it is entangled with. It can see that it is
> coupled, and at what rate — and that reading is about the coupling that
> exists now, not about the entanglement it has accumulated.**

Two lines at `C = 0.06` while coupled; one line at `C = 0.74` while not. The
certificate tracks the Hamiltonian, not the state.

## The parametric null failed, and the failure is informative

The `mix` arm — **provably separable by construction**, a classical mixture of
two product circuits — reads `FIRES` against its own parametric null
(0.0371 vs 0.0337). That is a false positive on a state that cannot possibly
couple, and it is direct in-run evidence that **the null underestimates the
device floor**, because it models shot noise and nothing else.

This is exactly why no gate rests on it. Every gate is a ratio between arms
measured in the same job, and the matched control needs no noise model: it went
through the same device, the same `cx`, the same readout.

## Honest ledger

**The bound is the claim.** Silence at 0.7 sd sounds decisive; the honest
statement is that any entanglement contribution is **below 15.9% of a real
coupling signal at 3σ**. Tightening it needs more shots or more time points,
not a better argument.

**Gate 2 is an agreement test**, so a sufficiently noisy run could pass it by
having error bars that swallow everything. Gate 1 bounds that from the other
side — a run too noisy to mean anything cannot clear 10 sd — and the
sensitivity is quoted with the result, never without.

**Drift was 0.0030**, far below the 0.02 level where the arm comparison starts
to degrade.

**Nothing here certifies entanglement**, and the run's whole point is that it
cannot. Certification remains the multi-setting fidelity witness with its
proven `lambda_max` bound.

## Defects caught, and one that nearly cost the run

Seven were found before submission and are listed in the run spec. The eighth
arrived after:

> **The job completed, all five gates printed PASS, and the archive write then
> raised `TypeError`.** `analyze()` stashes the readout-correction matrix on
> `raw`, and an ndarray is not JSON-serialisable — 252 circuits of QPU time one
> exception away from being lost. This is IBM-16's "printed but did not write"
> failure in a new place. `_write` now strips private keys and carries a
> numpy-aware encoder, and `--recover` writes provenance, which the crashing
> submit path never reached.

The worst of the earlier seven is worth repeating because it would have been
read as physics: **detrending against a random submission-position vector
removes a projection of order `1/sqrt(N)`** — a fifth of the signal at N = 20 —
**and does it unequally between arms**. On a noiseless simulator, where the two
arms' reduced states are provably identical, that "correction" manufactured a
**35.4% false positive that fell to 0.4% when dropped**.

## Provenance

`ibm_fez`, 2026-08-20, job `da3adjk3jnrc73aeqk1g`, pair `[135, 139]` pinned,
252 circuits, 406 000 shots, calibration brackets the job at `−0.3 h`.
Archived at `results/hardware/ibm19/`.

```
python hardware/pw_ibm19_silent_on_entanglement.py --analyze results/hardware/ibm19/raw.json
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm19/ibm19_provenance.json
```
