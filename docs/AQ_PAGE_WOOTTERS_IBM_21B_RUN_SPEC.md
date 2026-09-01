# AQ-PAGE-WOOTTERS-IBM-21B - Run Spec (self-contained handoff)

Written so that a different model or person can build, dry-run, submit and
analyse the re-run without any conversation history. Every decision is fixed
here. Do not improve the design; execute it.

## 1. What IBM-21 found and why it must be re-run

`hardware/pw_ibm21_entropy_arrow.py` surveyed 20 independent qubits, each
prepared in `|+>`, idled for delays (0, 25, 50, 100, 175) us, and tomographed
(X, Y, Z) at each delay. Results: `results/hardware/ibm21/` and
`docs/AQ_PAGE_WOOTTERS_IBM_21_RESULTS_2026-09-01.md`.

Pre-registered gates 1 and 2 asked whether every qubit's von Neumann entropy
INCREASED between first and last delay. They failed (18 of 20). The cause is a
design error, not a code error: at millikelvin the equilibrium state is the pure
ground state, so entropy rises during relaxation and then FALLS back toward
zero. Two short-T1 qubits (33, 34) completed the round trip before the 25 us
sample. All twenty qubits show rise-then-fall.

The correct monotone is trace distance to the ground state, which cannot
increase under any completely positive trace-preserving map. Computed post-hoc
on the IBM-21 data it decreases monotonically for 20 of 20. Post-hoc results do
not count in this program. This re-run pre-registers that monotone.

## 2. Changes to make (and nothing else)

Copy `hardware/pw_ibm21_entropy_arrow.py` to `hardware/pw_ibm21b_arrow_rerun.py`
and change exactly the following.

### 2.1 Delays

```
DELAYS_US = (0.0, 5.0, 10.0, 20.0, 40.0, 80.0, 160.0)
```
Log-spaced so fast-T1 qubits are caught mid-flight instead of inferred. Keep
`N_QUBITS = 20`, `SHOTS = 4000`, `N_REF = 4`, `ORDER_SEED = 21`, `SETTINGS`.
Circuit count becomes 7*3 + 2 + 4 = 27; QPU time about 29 s at 270 us/shot.

### 2.2 Output path

Change every `results/hardware/ibm21` to `results/hardware/ibm21b` (in `OUT`,
`_write`, `_provenance`, and the `ibm21_` filename prefixes to `ibm21b_`).
Add at the top of `run_submit`:
```
d = pathlib.Path("results/hardware/ibm21b")
if d.exists() and any(d.iterdir()):
    sys.exit("refusing to overwrite a non-empty results/hardware/ibm21b")
```

### 2.3 New analysis quantity

Split the existing `bloch()` into two functions. `bloch_vector()` returns the
3xN array `v` (X, Y, Z rows; the readout-mitigation block stays inside it,
unchanged). `bloch()` becomes `np.linalg.norm(bloch_vector(...), axis=0)`.
Then add:
```
def trace_distance_to_ground(raw, n, delay, mitigate=True, rng=None):
    """Per-qubit trace distance to |0>, Bloch (0,0,1). Monotone under CPTP."""
    v = bloch_vector(raw, n, delay, mitigate=mitigate, rng=rng)
    if v is None:
        return None
    return np.linalg.norm(v - np.array([0.0, 0.0, 1.0])[:, None], axis=0) / 2.0
```

### 2.4 Gates (pre-registered; copy verbatim into the file docstring)

Let `T[d][q]` be trace distance to ground for qubit q at delay d, mitigated.
Let `sd[q]` be the bootstrap sd of `T[last][q] - T[first][q]` over 200
multinomial resamples (reuse the existing bootstrap loop, swapping entropy for
trace distance).

```
Gate 1  every step non-increasing:  for every q and every consecutive pair
        (d_i, d_i+1):  T[d_i+1][q] <= T[d_i][q] + 3*sd[q]
Gate 2  every qubit clearly closer at the end:
        T[first][q] - T[last][q] > 5*sd[q]   for every q
Gate 3  sign holds without mitigation: gate 2 recomputed with mitigate=False
        also passes for every q (same sd)
Gate 4  drift across the job < 0.05 (reuse ref_drift unchanged)
```
`all_gates_pass = g1 and g2 and g3 and g4`. Gate 3 is the one that matters:
a direction that appears only after readout correction was produced by it.

### 2.5 Diagnostics (reported, NOT gated)

For every qubit: entropy at every delay via `entropy_from_bloch`, its peak, its
endpoint, and `returned = endpoint < peak - 0.02`. Print how many returned.
Expected: most or all. Do not turn this into a gate.

### 2.6 Interpretation fixed in advance (copy into the docstring)

Passing means: every surveyed qubit moves monotonically toward the ground
state, and the direction is present before readout correction. That is a
shared arrow supplied by the refrigerator. It is NOT gravity (no metric,
potential or constant enters), NOT the Page-Wootters arrow (those history
states are exactly reversible), and NOT evidence of entanglement with any
laboratory clock. Failing means the survey is not consistent with monotone
relaxation for at least one qubit, which must be reported, not explained away.

## 3. Pitfalls already hit in this program (do not repeat)

- Aer cannot simulate 20 noisy qubits in time. `--dry` uses `n=5`; the logic is
  per-qubit and count-independent. Hardware uses 20.
- Qiskit counts are little-endian: the bit for wire q is `bits[len(bits)-1-q]`.
  `marginals()` already handles this. Do not rewrite it.
- Readout mitigation: a measured expectation is scaled by `(1-up-dn)` and offset
  by `(dn-up)`. Already in the mitigation block. Do not change the sign.
- Never gate on mitigated data alone. Gate 3 exists for this reason.
- Provenance freshness: after the job run
  `python hardware/pw_drift_monitor.py --freshness results/hardware/ibm21b/ibm21b_provenance.json`
  and record whether calibration brackets the job.
- `_write` strips `_`-prefixed keys and uses `_jsonable`. Do not put numpy
  arrays into `raw` under non-underscore keys or the post-job JSON dump fails.
- `QISKIT_IBM_TOKEN` lives only in the user's terminal environment. Never
  print, write or commit it. Grep the diff for it before any push.
- Do not add D-LinOSS or any learned model to this run. Seven points per qubit;
  the gates need no fit at all.
- Do not write the results doc's prose before reading the printed output. A
  previous file asserted "every qubit" while its own check printed False.

## 4. Commands, in order

```
python hardware/pw_ibm21b_arrow_rerun.py --preflight
python hardware/pw_ibm21b_arrow_rerun.py --dry
python hardware/pw_ibm21b_arrow_rerun.py --submit
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm21b/ibm21b_provenance.json
```
Preflight must show 27 circuits, 108,000 shots, the delays in 2.1, and PASS on
every line. Dry run must pass all four gates on 5 qubits before submit.

## 5. After the run

Write `docs/AQ_PAGE_WOOTTERS_IBM_21B_RESULTS_<date>.md` with: backend, job id,
layout, freshness line, the 20-row trace-distance table, gate verdicts, the
entropy diagnostic count, and the interpretation from 2.6 unchanged. If all four
gates pass, the v9 abstract sentence "It has not been done yet." becomes "It was
done, and it held, twenty of twenty." Nothing else in the abstract changes.
Commit results, doc and script together.
