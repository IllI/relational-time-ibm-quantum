# AQ-PAGE-WOOTTERS-IBM-18 — Results

**Executed 2026-08-19 on `ibm_marrakesh`.** Job `da37g56aa69c739i9hg0`, 288
circuits, 576 000 shots, pair `[135, 139]` **pinned and verified**, backend
`operational=True status='active'`. Calibration **brackets the job at −0.5 h**.

**All four gates pass.** This is the first run in the programme whose gates rest
on a *proved* separable bound rather than a fitted threshold — and the first
where every gate passed.

## The result

> Two clocks coupled by `g·X_A X_B` acquire rates belonging to neither of them,
> and both are legible in a **single-qubit** observable on one clock. Measured
> across a four-rung ladder against a separable control on one pinned pair, the
> two rates separate as `hypot(Δ, 2g)` with **nothing fitted** — the detuning
> `Δ` is measured in the same job — and the coupled arms clear the separable
> arm's noise floor by **19 to 38 standard deviations**.

```
 arm      splitting          predicted     sigma2/sigma1    sd over g=0
 g=0.00   (one line only)       --            0.0417            0.0
 g=0.40   1.1232 +- 0.0205    1.1328          0.1157           19.2
 g=0.55   1.3293 +- 0.0140    1.3613          0.1446           26.7
 g=0.70   1.6025 +- 0.0138    1.6134          0.1649           31.9
 g=0.90   1.9713 +- 0.0145    1.9706          0.1882           38.0
```

**Detuning measured in-run from the `g = 0` arm: `0.8020 ± 0.0030`** against a
constructed `0.8000`. Every gate below is stated against that number and against
that arm — nothing is imported from a simulator.

**The parameter-free law**, `hypot(Δ_measured, 2g)`, with zero free parameters:

```
 chi2 of the law                     6.11    (4 points, 0 parameters, p ~ 0.19)
 chi2 of the best 'no g-dependence' 1538.29
 the law explains 251.8x more of the spread
```

Residuals in units of their own error bars: `−0.46, −2.24, −0.77, +0.05`. One
point at `2.2 sd` out of four is ordinary.

## Why this matters to the programme, and why it is not a contradiction

Papers 1–3 established that a local observable reports **how much** budget a
subsystem spent and never **who** it was spent with — concurrence, purity, Bloch
length, the clock-marginal witness and both geometric phases return identical
numbers for `C = 0.85` and `C = 0`.

This measures a **rate**, not a magnitude, and the two are different columns of
the same ledger. Together they say something sharper than either alone:

> **A clock cannot see who it is entangled with. It can see that it is coupled,
> and at what rate, because coupling moves its own rate somewhere neither clock
> could have put it alone.**

The `g = 0` arm shows **one line**, and it is clock A's own. That is not an
assumption — it is what a two-level system under a time-independent Hamiltonian
must do, and it is why two resolved lines cannot be produced separably.

## Honest ledger

**The certificate is a demonstration, not a discovery.** These are normal modes;
the theory is exact and textbook. What is new here is a hardware certificate
with a bound that is *proved* — verified over 4000 random
`(local Hamiltonian, state, observable)` triples, maximum lines found **1** —
where IBM-13 gate 1, IBM-16 gate 4 and IBM-17 gate 3 all failed for want of one.

### The idle arm did not deliver, and that is the main shortfall

It was specified as the one part of this run whose answer was unknown. It
returned a **null with a weak bound**:

```
 observed splitting     8.617e5 rad/s     ->  zeta 34.3 kHz
 null median            1.351e6 rad/s
 null 95th percentile   2.628e6 rad/s     ->  zeta 104.6 kHz
 p(null >= observed)    0.666             ->  NOT resolved
```

**95% upper bound: `zeta < 105 kHz`.** `ibm_marrakesh` is a Heron-family device
with tunable couplers, where static `ZZ` is engineered well below 10 kHz. **This
bound is roughly ten times too weak to test that**, so the arm neither confirms
nor constrains anything interesting.

**The method was wrong, not the shot count.** Trying to *resolve two lines* is a
resolution problem, and the null distribution of spurious splittings from a
forced two-line fit on a decaying signal is broad. The standard instrument is a
**conditional Ramsey** — run B in `|0>`, then in `|1>`, and take the frequency
*difference*, which is `2·zeta` between two individually well-determined
frequencies. At identical shots and identical span that gives, in simulation:

```
 true zeta    conditional-Ramsey estimate      resolved?
   0.0 kHz      0.006 +- 0.117 kHz               no  (correctly)
   1.0 kHz      1.022 +- 0.122 kHz               yes
   5.0 kHz      5.006 +- 0.118 kHz               yes
  20.0 kHz     19.993 +- 0.117 kHz               yes
```

**~0.12 kHz sensitivity against this run's 105 kHz bound** — a factor of ~900,
for 96 circuits and about 50 s. That is the run that would actually measure the
chip's residual coupling.

### Device drift aliases onto the sampling axis

The separable arm's `sigma_2/sigma_1` came in at `0.0417`, roughly four times
the simulated `0.011`. At `g = 0` the propagator is diagonal, so those circuits
carry **no two-qubit gates at all** and gate error cannot explain it.

The extra content sits at `omega = 0.20` — about 0.3 cycles across the sweep —
nowhere near `w_A = 1.0` or any coupled line (`2.02` to `2.65`). The drift
monitor confirms it independently: both qubits trend the same way against
circuit position (`+0.038`, `+0.029`).

**Cause: circuit ordering.** The arm's `n = 0…23` were submitted in order, so
slow device drift maps directly onto the time axis of the signal.

- It **cannot fake the effect** — the drift line is far from every physical line.
- It made gate 2 **more** conservative, not less: it raised the separable arm's
  noise floor, which is the denominator the coupled rungs are measured against.
- A successor should **randomise or interleave circuit order** so drift does not
  alias onto the sampling index. This is a genuine design flaw, recorded rather
  than smoothed over.

### What this does not do

**Nothing here beats Holevo, and nothing certifies entanglement.** The
certification chain remains the multi-setting fidelity witness with its proven
`lambda_max` bound. This certifies **coupling**, via a separable bound on line
count — a different and much weaker claim, and one that happens to be provable
in two lines.

## Defects caught before submission

Eight, none of which reached the QPU. Recorded in full in the run spec; the two
that mattered most:

- **Gate 4 was IBM-17 gate 3 in a new hat** — it used bootstrap error bars as
  the *total* error budget, which silently asserts there is no coherent error.
  It failed by `0.003` on the simulator. Replaced by a `chi^2` comparison of the
  zero-parameter law against the best constant model; null value 1, bar 10,
  worst of 400 simulated runs 44.8. On hardware it returned **251.8**.
- **The idle arm reported a 4.2 sd detection of a coupling that does not exist**
  on a simulator carrying no static `ZZ` whatsoever, because a bootstrap over
  counts sees shot noise only and cannot see that forcing a two-line fit onto a
  *decaying* single line invents a splitting. The null is now generated
  parametrically from a one-damped-line fit. On hardware it correctly returned
  `p = 0.666`.

## D-LinOSS

Not yet run. It replays the archived trajectories offline — never in the
certification chain — and is reported against ESPRIT, whose bar was measured
**before** the run: mean splitting error `0.0199` (matrix pencil `0.0454`,
Prony `0.9409`). Every recorded `D-LinOSS − ridge` value in this campaign was
negative; the result is reported either way.

## Provenance

`ibm_marrakesh`, 2026-08-19, job `da37g56aa69c739i9hg0`, pair `[135, 139]`
pinned, 288 circuits at 2000 shots, backend operational, calibration brackets
the job at `−0.5 h`. Archived at `results/hardware/ibm18/`.

```
python hardware/pw_ibm18_joint_mode.py --analyze results/hardware/ibm18/raw.json
python hardware/pw_drift_monitor.py --freshness results/hardware/ibm18/ibm18_provenance.json
```
