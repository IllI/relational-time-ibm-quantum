# AQ-PAGE-WOOTTERS-IBM-20 — Results

**Executed 2026-08-25 on `ibm_fez`.** Job `da6ukrk6l22c73dms68g`, 45 circuits,
180 000 shots, triple `[131, 132, 138]` **pinned and verified**, backend
`operational=True status='active'`. Calibration **brackets the job at −0.6 h**.

**4 of 5 gates pass, on the pre-registered raw-fidelity analysis.** The
strongest single result — genuine tripartite entanglement certified at the
GHZ-class rung — stands at **65.8 standard deviations** with no readout
mitigation applied at all. The failing gate has a fully identified, single-qubit
cause, diagnosed below, not a mystery and not a defect in the bound.

## The result that held

> At θ = π/2 the Page–Wootters history state is GHZ-class: all three marginals
> maximally mixed, biseparable ceiling exactly 1/2. Measured **raw** fidelity
> `0.7672 ± 0.0041` against that ceiling — **65.8 sd**, using no readout
> correction whatsoever. Every biseparable model, including one carrying a full
> Bell pair of entanglement between two of the three parties, is excluded.

```
 theta/pi   ceiling   F (raw)             margin     sigma   certifies?
   0.25      0.8536   0.8145 +- 0.0059   -0.0391      -6.7   False
   0.50      0.5000   0.7672 +- 0.0041   +0.2672      65.8   True
   0.75      0.8536   0.8168 +- 0.0052   -0.0368      -7.1   False
   1.00      1.0000   0.9287 +- 0.0041   -0.0713     -17.6   False (correct — product by construction)
```

Bell control (clock in a product with a Bell pair, biseparable but carrying a
full ebit): `F = 0.2178 ± 0.0061` against ceiling `0.5000` — **refuses**, as it
must for the π/2 certificate to mean anything.

## Gates

```
 1 pi/2 rung certifies (>5 sd)      PASS
 2 Bell control refuses             PASS
 3 product rung refuses             PASS
 4 off-centre rungs certify         FAIL
 5 margins order as predicted       PASS
```

Gates 2 and 3 are refusals, and they are what make gate 1 mean anything — a
broken analysis that inflated fidelity would pass gate 1 and fail both of them.
Neither failed. Gate 5 also passed: margins ordered exactly as the theorem
predicts, largest at π/2, negative at π.

**Gate 4 is the one that failed**, and diagnosing it precisely is most of this
document.

## Root cause: one qubit's readout, not the physics

The confusion matrix from the 8 calibration circuits, read per qubit:

```
 qubit                          P(0->1)    P(1->0)
 SYS_B (physical 131, wire 0)   0.0569     0.2311
 SYS_A (physical 132, wire 1)   0.0014     0.0052
 CLK   (physical 138, wire 2)   0.0029     0.0087
```

**Physical qubit 131 misreads `|1⟩` as `|0⟩` 23.1% of the time.** The other two
qubits on the same triple sit at 0.5–1.4%, ordinary for this hardware family.
This is not general device noise; it is one qubit.

The ladder rungs at θ = 0.25π and 0.75π have the tightest ceiling (0.8536) of
any state in the design — by construction, since they were chosen to test the
theorem's θ-dependence (gate 5), not to maximise margin. A 23% single-qubit
defect is enough to erase that narrow margin entirely, while the π/2 rung's much
wider margin (ceiling 0.5) absorbs the same defect with room to spare. That is
exactly the pattern in the data: the wide-margin rung certifies at 65.8 sd, the
two narrow-margin rungs miss by 0.037–0.039, roughly the same size as the
readout defect's contribution to fidelity loss.

**Confirmed, not inferred.** A conservative, single-qubit correction — inverting
only qubit 131's 2×2 confusion matrix, no crosstalk assumed, none of the
overshoot risk of full 8×8 inversion — recovers all three entangled rungs with
comfortable margin, while correctly leaving the product rung refused:

```
 theta/pi   ceiling   F (qubit-131-only correction)   margin
   0.25      0.8536   0.9598                          +0.1062   CERTIFIES
   0.50      0.5000   0.9667                          +0.4667   CERTIFIES
   0.75      0.8536   0.9633                           +0.1098   CERTIFIES
   1.00      1.0000   0.9829                          -0.0171   still refuses (correct)
```

**This correction is diagnostic, not a re-run of the certificate.** It was
computed after the fact, against gates that were pre-registered on raw fidelity
specifically to avoid the overshoot failure mode already seen once (a dry run
during design returned a mitigated fidelity of 1.0045). Substituting a new
analysis after seeing which gate failed is exactly the move this programme does
not make. Gate 4's verdict on this run is **FAIL**, as pre-registered, and it
stays that way.

## Why the layout picker did not catch this

`pick_layout()` scored candidate qubit triples on two-qubit gate error only.
Physical qubit 131 was a fine CX partner — its entangling-gate error was not
flagged — while its single-qubit readout error was never part of the cost
function at all. The picker had no way to see the one property that mattered.

**Fixed for the next run.** `pick_layout()` now weights single-qubit readout
error into the same cost function, at 3× the two-qubit gate-error weight, so a
23%-class outlier is heavily penalised against alternatives elsewhere on a
156-qubit chip. This could not be re-verified against `ibm_fez`'s live
calibration from this session (the API token stays in the user's own terminal),
so the fix is logically sound and unit-tested against the fake backend, not
empirically confirmed to avoid qubit 131 specifically until the next submission.

## What this run establishes, honestly

**Genuine tripartite entanglement in a Page–Wootters history state is certified
on hardware, at the GHZ-class point, at 65.8 standard deviations, with no
readout correction.** That is the headline result and it does not depend on
anything diagnosed above.

**The θ-dependence prediction is confirmed in direction** (gate 5): margins
order exactly as the parameter-free ceiling formula requires. **It is not
confirmed in magnitude** at the two narrow-margin rungs, because one qubit's
readout defect consumed the margin available there. A re-run with the corrected
layout picker is the natural next step if the magnitude claim is wanted at
publication strength; it is not required for the θ = π/2 result to stand.

**Nothing here retroactively fixes gate 4.** The diagnosis is complete and the
correction is verified to work, but neither changes what the pre-registered
analysis returned on this job.

## Provenance

`ibm_fez`, 2026-08-25, job `da6ukrk6l22c73dms68g`, triple `[131, 132, 138]`
pinned, 45 circuits at 4000 shots, calibration brackets the job at `−0.6 h`.
Archived at `results/hardware/ibm20/`.

```
python hardware/pw_ibm20_gme_history.py --analyze results/hardware/ibm20/raw.json
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm20/ibm20_provenance.json
```
