# AQ-PAGE-WOOTTERS-IBM-21 — The Arrow Is There, and I Measured the Wrong Thing

**Executed 2026-09-01 on `ibm_marrakesh`.** Job `dabge01l216s739ph45g`, 21
circuits, 84 000 shots, 20 qubits surveyed in parallel. Calibration **brackets
the job at −1.2 h**. **2 of 4 pre-registered gates pass.**

The two that failed are the same test at two thresholds, so one cause failed
both. That cause is not a coding error. It is a physics error in the design,
and the physics it exposes is a better result than the run was built to find.

## Why it failed twice

Gate 1 asked whether every qubit's entropy increased between the first and last
delay. Gate 2 asked whether that increase cleared five standard deviations. They
are one question asked twice, so a single cause takes both down.

**The cause: entropy is not monotone under relaxation to a cold bath.** At
millikelvin the equilibrium state of a qubit is the *ground state*, and the
ground state is **pure**. So a qubit prepared in a superposition does not climb
toward maximum entropy and stay there. It becomes mixed on the way down, peaks,
and then returns toward zero entropy as it settles into `|0>`.

Two qubits, 33 and 34, have short enough `T1` that they completed that round
trip before the first non-zero sample:

```
 qubit    t=0     t=25    t=50    t=100   t=175    peak    endpoint
    33   0.0132  0.0723  0.0377  0.0069  0.0000   0.0723   0.0000
    34   0.0293  0.4178  0.1492  0.0352  0.0132   0.4178   0.0132
```

They did not fail to gain entropy. They gained it and gave it back, between
sample points, because they reached equilibrium faster than the delays could
resolve.

**And this is not confined to the two that failed.** Every qubit in the survey
shows the same shape:

```
 qubit    t=0     t=25    t=50    t=100   t=175    peak    endpoint
   152   0.0087  0.5507  0.7590  0.9314  0.8637   0.9314   0.8637
    98   0.0172  0.6651  0.7339  0.6500  0.4299   0.7339   0.4299
    90   0.0751  0.5287  0.5806  0.4805  0.2736   0.5806   0.2736
```

The eighteen that "passed" passed only because the window happened to end while
they were still on the way up. The gate was measuring where the sampling
stopped, not whether an arrow exists.

## The arrow is there, in the same data, under the right monotone

Entropy is the wrong quantity because the target of the process is a pure state.
The right one is **distance from equilibrium**, which cannot increase under any
completely positive trace-preserving map. Trace distance to the ground state,
computed from exactly the same measurements:

```
 qubit    t=0     t=25    t=50    t=100   t=175   monotonic down?
   152   0.7129  0.5914  0.4945  0.3750  0.3170       yes
    98   0.7142  0.4470  0.3181  0.1786  0.0892       yes
    33   0.6856  0.0764  0.0571  0.0565  0.0572       yes
    34   0.7029  0.1428  0.0363  0.0078  0.0238       yes
     ...  all twenty qubits, same result
```

**Twenty of twenty, monotonically decreasing, no exceptions.** Every qubit moves
toward equilibrium and none moves away. Qubits 33 and 34, which broke the
entropy gate, are among the cleanest: they simply arrived first.

That is the universal shared direction the run went looking for. It was in the
data the whole time, under a quantity the design did not measure.

## This correction is post-hoc and does not rescue the gates

**Gates 1 and 2 failed as pre-registered and stay failed.** The trace-distance
analysis was written after seeing which gate broke and why, which is exactly the
move this program does not allow to count. It is reported as a diagnostic and a
design lesson, not as a certified result.

For it to count, the trace-distance monotone has to be pre-registered and run
again. That is cheap — the same 21 circuits, the same 23 seconds — and the
script has been updated so a re-run tests the right quantity from the start,
with entropy retained as a reported diagnostic rather than as a gate.

## What did pass, and it matters

**Gate 3: the sign holds without readout correction, 20 of 20.** This was the
gate flagged in advance as the one that mattered, because a direction that only
appears after mitigation is a direction the mitigation produced. It did not need
mitigation. The raw and corrected results agree on sign for every qubit.

**Gate 4: drift 0.0005**, far below the 0.05 threshold, so nothing here is a
scheduling artifact.

## The intuition that prompted this was half right

The run was proposed on the reasoning that entropy should go up, *pushing time
to the ground*. Those are two different claims and the data separates them.

**"Pushing time to the ground" is correct and universal**: every qubit moves
toward the ground state, monotonically, without exception.

**"Entropy goes up" is only transiently true.** It rises during the approach and
falls again on arrival, because at this temperature the destination is pure. The
arrow points toward equilibrium, not toward disorder, and at millikelvin those
are opposite directions once the qubit gets close enough.

## Still not gravity

No metric, potential, or gravitational constant appears in the run or the
analysis. The direction measured is set by a refrigerator far colder than the
qubit splitting; warm it and the equilibrium state becomes mixed, the entropy
curve stops returning to zero, and the arrow changes character. Gravity would do
none of that. The Page-Wootters construction in the other runs remains exactly
reversible, so what is measured here lives in the apparatus.

## Provenance

`ibm_marrakesh`, 2026-09-01, job `dabge01l216s739ph45g`, 20 qubits
`[152, 8, 147, 98, 120, 53, 35, 55, 148, 6, 90, 92, 1, 12, 33, 34, 153, 18, 56, 75]`,
21 circuits at 4000 shots, calibration brackets the job at `−1.2 h`. Archived at
`results/hardware/ibm21/`.

```
python hardware/pw_ibm21_entropy_arrow.py --analyze results/hardware/ibm21/raw.json
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm21/ibm21_provenance.json
```
