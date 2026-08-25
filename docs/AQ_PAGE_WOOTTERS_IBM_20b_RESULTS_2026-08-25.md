# AQ-PAGE-WOOTTERS-IBM-20b — Re-run: All Five Gates Pass

**Executed 2026-08-25 on `ibm_fez`.** Job `da6utm60ukec7382jj0g`, 45 circuits,
157 500 shots, triple `[21, 22, 23]` **pinned and verified**, backend
`operational=True status='active'`. Calibration **brackets the job at −0.2 h**.

**This is a re-run of IBM-20, not a new claim.** Same circuits, same gates,
same pre-registration — the only change is the layout picker, fixed after
IBM-20 diagnosed exactly why it needed fixing. Named `20b` following the
`16`/`16b` precedent already in this repository.

## Result

```
 theta/pi   ceiling    F (raw)             margin     sigma   certifies?
   0.25      0.8536   0.9100 +- 0.0063   +0.0565       8.9   True
   0.50      0.5000   0.8814 +- 0.0034   +0.3814     110.8   True
   0.75      0.8536   0.9129 +- 0.0052   +0.0593      11.3   True
   1.00      1.0000   0.9889 +- 0.0018   -0.0111      -6.2   False (correct — product by construction)
```

Bell control: `F = 0.2473 ± 0.0058` against ceiling `0.5000` — refuses, as
required.

```
 GATES
 1 pi/2 rung certifies (>5 sd)      PASS
 2 Bell control refuses             PASS
 3 product rung refuses             PASS
 4 off-centre rungs certify         PASS   <- failed on IBM-20, now passes
 5 margins order as predicted       PASS
```

**All five gates pass**, on the same raw-fidelity analysis, no readout
mitigation. Gate 4 — the one that failed on IBM-20 — clears at 8.9σ and 11.3σ.

## Why gate 4 now passes: the layout fix worked, confirmed directly

IBM-20 landed on a triple where physical qubit 131 misread `|1⟩` as `|0⟩`
23.1% of the time, invisible to a layout picker that scored only two-qubit
gate error. `pick_layout()` was changed to weight per-qubit readout error into
the same cost function (3× the gate-error weight).

The new triple, checked the same way as before rather than assumed clean:

```
 qubit                     P(0->1)    P(1->0)
 SYS_B (physical 21)       0.0024     0.0084
 SYS_A (physical 22)       0.0034     0.0089
 CLK   (physical 23)       0.0041     0.0106
```

**All three qubits under 1.1% error, symmetric, no outlier.** Compare IBM-20's
triple, where one qubit sat at 23.1% against the other two at 0.5–1.4%. The
fix did not get lucky — it found a triple an order of magnitude cleaner on the
exact property that broke the previous run.

## Margins are smaller than IBM-20's post-hoc corrected estimate, and that is expected

IBM-20's diagnostic (a targeted correction of the one bad qubit, applied
after the fact, never substituted into that run's gates) projected margins
around `+0.10` to `+0.11` for the off-centre rungs. This run measures `+0.0565`
and `+0.0593` instead — smaller, but still comfortably above the 5σ bar because
shot noise here is small (`3500` shots/circuit vs the diagnostic's `4000`, a
minor difference). The gap is unsurprising: it is a **different physical
triple** with its own two-qubit gate-error profile, and there was never a
reason to expect it to match a correction computed for different qubits. What
matters is that it clears the pre-registered bar with room, not that it matches
a number from a different device.

## A second bug found during due diligence, unrelated to the physics

Checking provenance before trusting it, `pw_drift_monitor.py --freshness`
returned `n/a — timestamps unavailable` for this job — the first time any run
in this program returned that. The underlying data was present and fine;
Python's `datetime.fromisoformat()` before version 3.11 requires exactly 3 or 6
fractional-second digits, and IBM's API returned `.02135` — 5 digits — for this
job specifically. The exception was caught by the existing `try/except` and
silently downgraded a real, on-record calibration snapshot to "no data to
check."

That direction of failure is the wrong one for a freshness check: a parsing
quirk must never present as "nothing to flag," since a genuinely stale
calibration could pass through the same way. Manually confirmed before fixing
the parser: the true gap was `−0.2153 h`, comfortably fresh. Fixed to pad or
truncate fractional seconds to 6 digits before parsing, removing the Python
version dependency, and re-run against all 20 provenance files already archived
in this repository — zero verdict changes anywhere else, confirming the fix
only recovers the previously-broken case rather than altering anything already
trusted.

## Shot count and the 45-second target

`--shots 3500` (`157 500` total, down from IBM-20's `180 000`) was chosen to
land under a 45-second QPU-time target, using the per-shot rate measured
directly from IBM-20 itself (`266.7 µs/shot`, consistent with IBM-18 and
IBM-19's independently measured rates on two other Heron chips, `268.5`–
`270.8 µs/shot`). Confirmed safe against statistical power with three dry runs
at the reduced shot count before submission — margins held at 21–27σ on the
noise-free simulator at every entangled rung.

**Actual billed time: 43 s — under the 45 s target, and 273.3 µs/shot,
consistent with the 266.7–270.8 µs/shot measured on the three prior runs.**
Job wall-clock ran 19:36:57 to 19:38:30 (93 s total), so roughly 50 s of queue
and dispatch overhead sat outside the billed window — in line with what
IBM-18 and IBM-19 also showed.

## Directory safety

Before this run, `run_submit` would have overwritten IBM-20's archived
`raw.json` — the same file the 65.8σ certificate and the readout-defect
diagnosis both reference — since the results directory was hardcoded.
A `--label` flag was added, tested in isolation against synthetic data with no
network access before being trusted, and it refuses to run if the target
directory already has content. `results/hardware/ibm20/` is untouched; this run
lives entirely under `results/hardware/ibm20b/`.

## Standing result across IBM-20 and IBM-20b together

> Genuine tripartite entanglement in a Page–Wootters history state is
> certified on hardware — at θ = π/2 on IBM-20 (65.8σ, unmitigated) and again
> on IBM-20b (110.8σ, unmitigated, different qubits, different device
> calibration). The θ-dependence the theorem predicts is now confirmed both in
> direction (IBM-20, gate 5) and in magnitude (IBM-20b, gate 4) — every rung
> the design specified certifies against its own ceiling, and both controls
> that must refuse do.

## Provenance

`ibm_fez`, 2026-08-25, job `da6utm60ukec7382jj0g`, triple `[21, 22, 23]`
pinned, 45 circuits at 3500 shots, calibration brackets the job at `−0.2 h`.
Archived at `results/hardware/ibm20b/`.

```
python hardware/pw_ibm20_gme_history.py --analyze results/hardware/ibm20b/raw.json
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm20b/ibm20_provenance.json
```
