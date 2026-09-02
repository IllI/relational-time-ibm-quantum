# AQ-PAGE-WOOTTERS-IBM-21B — One Arrow, Twenty of Twenty

**Executed 2026-09-01 on `ibm_marrakesh`.** Job `dabmakgc4p7c738k7ml0`, 27
circuits, 108 000 shots, 20 qubits surveyed in parallel. Calibration **brackets
the job at −3.7 h**. **All 4 pre-registered gates pass.**

This is the re-run of IBM-21 with the monotone fixed and pre-registered before
submission. It certifies what the earlier run could only suggest post-hoc.

## The result

Trace distance to the ground state, per qubit, at every delay. This quantity
cannot increase under any completely positive trace-preserving map, which is why
it and not entropy is the right monotone for relaxation toward a cold bath.

```
 qubit         0       5      10      20      40      80     160     drop   sigma
    15    0.7161  0.6339  0.5993  0.5267  0.4564  0.3801  0.2981  +0.4180    46.0
     2    0.6985  0.6555  0.6640  0.6146  0.5611  0.4810  0.3709  +0.3276    36.6
   147    0.7045  0.6697  0.6418  0.5954  0.5038  0.3841  0.2772  +0.4273    44.2
   154    0.7039  0.6116  0.5526  0.4780  0.4153  0.3538  0.2709  +0.4330    49.0
   148    0.7118  0.6229  0.5640  0.4492  0.3059  0.1736  0.0819  +0.6299    87.0
    65    0.7184  0.6332  0.5781  0.4858  0.4000  0.2521  0.1360  +0.5824    66.5
    54    0.7035  0.6696  0.6505  0.6134  0.5167  0.4070  0.2588  +0.4447    49.2
     6    0.7134  0.6448  0.6120  0.5431  0.4870  0.3755  0.2550  +0.4584    48.0
   146    0.7157  0.6318  0.5973  0.5127  0.4237  0.2917  0.1652  +0.5505    69.0
   152    0.7140  0.5373  0.4029  0.3482  0.2407  0.1522  0.0884  +0.6255    82.3
    10    0.7010  0.6452  0.6239  0.5614  0.4546  0.3036  0.1882  +0.5127    64.5
    21    0.7039  0.5780  0.4915  0.3873  0.2552  0.1465  0.0641  +0.6398    80.8
   132    0.7176  0.6552  0.6168  0.5968  0.5384  0.4358  0.2933  +0.4243    46.0
   139    0.7086  0.6502  0.6241  0.5772  0.4714  0.3315  0.1802  +0.5284    60.2
    13    0.7150  0.6691  0.6419  0.5938  0.5086  0.3559  0.2252  +0.4898    51.9
    12    0.7133  0.6532  0.6210  0.5697  0.4477  0.3289  0.2216  +0.4917    57.2
   107    0.7132  0.6292  0.6147  0.5316  0.4474  0.3440  0.2183  +0.4949    55.7
    53    0.7017  0.5677  0.4616  0.3651  0.2394  0.1811  0.1315  +0.5702    69.7
    90    0.7058  0.6164  0.5612  0.4471  0.3133  0.1989  0.0744  +0.6315    81.4
    57    0.7191  0.6325  0.6013  0.5112  0.4355  0.3110  0.1721  +0.5470    64.0
```

Every qubit starts near 0.71, which is where a state on the equator of the Bloch
sphere sits relative to the pole, and every one moves toward zero. The drop
ranges from 0.3276 to 0.6398 and the significance from 36.6 to 87.0 standard
deviations. Nothing moves the other way.

## Gates

| gate | condition | result |
|---|---|---|
| 1 | every consecutive step non-increasing within `3 sd` | **20 of 20** |
| 2 | every qubit closer to ground at the end by `5 sd` | **20 of 20** |
| 3 | gate 2 still holds **without** readout correction | **20 of 20** |
| 4 | drift across the job below 0.05 | **0.0008** |

**Gate 3 is the one that carries the result.** A direction that appears only
after readout correction is a direction the correction produced, and this
program has already been caught once by a contaminated readout measure. It did
not need mitigation. All twenty qubits clear five standard deviations on the raw
counts.

## The one blemish, reported rather than smoothed

**Qubit 2 rises once**, by 0.0085, between the 5 µs and 10 µs samples. The gate
allows `3 sd`, which for that qubit is 0.0268, so the step passes on tolerance
rather than on being flat. It is a measured upward step in a quantity theory says cannot
increase, so it belongs in the record rather than in a footnote. Quantified, it
is exactly what shot noise predicts and nothing more:

```
 the step                          +0.0085 = 0.95 sd
 qubit 2 relaxation rank           1 of 20, the slowest in the set
 the 5-to-10 us step, all qubits   median true drop 0.0337 = 3.8 sd,
                                   the weakest of all six steps
 upward steps in the whole survey  1 of 120
```

It is the smallest-signal step, on the smallest-signal qubit, off by one standard
deviation. Resolving whether it is real would need sd <= 0.0028, which is about
40 000 shots per circuit, or 4.8 minutes of a 10-minute monthly budget, to almost
certainly confirm that it was noise. Not chased, and the reason is recorded here
rather than left as a judgement call.

## The diagnostic that motivated the re-run

Entropy, reported and never gated:

```
 qubits whose entropy peaked and came back down: 18 of 20
 still climbing at the last delay:  qubit 2 (peak 0.7701) and qubit 132 (peak 0.8334)
```

Those two are the slowest relaxers in the set, and 160 µs was not long enough
for them to finish. That is exactly the failure mode that broke IBM-21, running
in the opposite direction: there the window was too long for two fast qubits and
they had already come back down; here it is too short for two slow ones and they
have not yet turned over. **Which is the point.** The entropy reading depends on
where the sampling stops. The trace-distance reading does not, and all twenty
qubits are unambiguous under it including those two.

## What this certifies, and what it does not

**Certified.** Every surveyed qubit moves monotonically toward the ground state,
and the direction is present before any readout correction. Twenty qubits, one
job, one calibration, four gates fixed in writing before submission.

**Not gravity.** No metric, potential, or gravitational constant enters the run
or the analysis. The direction is set by a dilution refrigerator far colder than
the qubit level splitting. Warm it and the equilibrium state becomes mixed, the
entropy curve stops returning toward zero, and the arrow changes character.
Gravity would do none of that.

**Not the Page-Wootters arrow.** The history states certified elsewhere in this
work are exactly reversible, and the mirror-image cyclic history closes just as
well as the forward one. What is measured here lives in the apparatus, not in
the history state. This run says the apparatus agrees with itself.

**Not evidence of entanglement with any laboratory clock.** Nothing here
correlates a quantum observable with civil time, and the earlier confound check
on archived runs found no lab-time-locked component worth the name.

## Relation to IBM-21

IBM-21 (job `dabge01l216s739ph45g`) gated on entropy increasing and failed 18 of
20. The cause was a design error: at millikelvin the equilibrium state is the
pure ground state, so entropy rises during relaxation and falls back toward
zero. Trace distance was computed on that data afterwards and decreased for 20
of 20, but a monotone chosen after seeing which gate broke is post-hoc and does
not count in this program. **IBM-21's gates 1 and 2 remain failed.** This run
pre-registered the monotone, log-spaced the delays so fast qubits are caught
mid-flight, and passed on its own terms.

## Provenance

`ibm_marrakesh`, 2026-09-01, job `dabmakgc4p7c738k7ml0`, 20 qubits
`[15, 2, 147, 154, 148, 65, 54, 6, 146, 152, 10, 21, 132, 139, 13, 12, 107, 53, 90, 57]`,
27 circuits at 4000 shots, delays `(0, 5, 10, 20, 40, 80, 160) µs`, calibration
brackets the job at `−3.7 h`. Archived at `results/hardware/ibm21b/`.

```
python hardware/pw_ibm21b_arrow_rerun.py --analyze results/hardware/ibm21b/raw.json
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm21b/ibm21b_provenance.json
```
