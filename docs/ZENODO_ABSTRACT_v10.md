# Zenodo record 21878787 - description, v10

*Measuring the Quantum Signature of Relational Time on Superconducting Hardware*

## Changes in v10

Claims-first. No individual runs are referenced. Each paragraph states what was
proven or disproven and what it means for emergent time. About 750 words. All
numbers are the archived ones. Pure ASCII, no formulae, vendor never named.
Still gated on the v1.4.0 release.

---

## NOTES (Zenodo "Additional notes" field, plain text)

Research supported with Cloud TPUs from Google's TPU Research Cloud, whose grant
carried the entire simulation phase (2026-04-21 to 2026-06-21, extended one
month). The quantum hardware phase used a free public access tier and no TRC
resources. This work does not claim that time in nature is emergent, does not
test quantum gravity, and does not realize a physical Page-Wootters universe:
the history states are engineered on two to five qubits. No data from an atomic
clock laboratory was used, and no protocol here has been executed in one. The
measured arrow of time is set by a dilution refrigerator, not by gravity.

---

## DESCRIPTION (Zenodo description field, paste as HTML)

```html
<p>Page and Wootters proposed in 1983 that time need not be a background
parameter: a closed, globally static quantum state divided into a clock and a
system yields, on conditioning, an ordered sequence of system states that
behaves exactly like evolution. The hypothesis tested here is that this
relational time carries a signature which genuinely requires entanglement, and
which no classical correlation can imitate. This is the second of three related
studies. The first derives and measures the one-axis-twisting interaction that
strontium optical lattice clocks produce naturally between their atoms, and
demonstrates teleportation on the same hardware; the third extends the present
results from clock pairs to networks.</p>

<p>The method was adversarial. On Google's TPU Research Cloud, exact simulation,
tensor-network models, and a learned damped oscillatory model (D-LinOSS) were
used to construct the strongest classical imitation of every candidate
signature before any quantum hardware was spent. The learned model never beat
simpler estimators, and once mistook classical electrical noise for a quantum
signal; that failure fixed the governing rule. A learned pattern can locate
where something interesting is happening but can never certify that it is
quantum. Only measurements that a classical model provably cannot reproduce
were then executed on a publicly accessible superconducting processor, on a
free tier of roughly ten minutes of machine time a month.</p>

<p>Three plausible signatures were disproven. Apparent evolution of a system
conditioned on a clock is reproduced by a deliberately unentangled clock.
Coherence between clock readings is exceeded 4.2-fold by a purpose-built
zero-entanglement state. Joint clock-and-system statistics from one measurement
configuration are beaten 1.7-fold by an unentangled mixture. The general lesson
is that outcomes from any single configuration can always be reproduced by some
unentangled state, so no single-configuration statistic certifies relational
time. The quantum boundary lives only in relationships between measurements
that cannot be performed at the same time.</p>

<p>Measured across incompatible configurations, the boundary is crossed.
History-state fidelity reaches 0.9419 and 0.8829 against a ceiling of 0.5 that
binds every unentangled state, with adversarial controls below it. A cyclic
history, whose last clock reading is adjacent to its first, exhibits all three
defining properties on one preparation: global return under matched clock-shift
and system-evolution at fidelity 0.9014, collapse to 0.02 when the pairing is
reversed, and reconstruction of the system's own evolution from the conditioned
slices. A three-part history, clock plus two interacting halves, reaches 0.8814
against a 0.5 cap for any state in which even one participant is separable, so
relational time in this construction is one quantum object with no separable
seam.</p>

<p>Four structural facts follow. Clocks running at different rates share an
exact cycle only when the rate ratio is a whole number, closure 0.98 to 1.00
against 0.58 to 0.74 otherwise, so clocks at different gravitational potentials
generically share no cycle at all; an interaction of the right strength
restores one, at a price. The price is a budget: a clock's entanglement with
its own system and its entanglement with a second clock trade nearly point for
point, coherence falling to 0.888 as mutual entanglement rises to 0.459, and
neither recovers on decoupling. Coupled clocks display a shared tempo belonging
to neither, visible on one clock alone and fitting a parameter-free formula two
hundred times better than any uncoupled description. That same reading is blind
to stored entanglement, so what is locally visible is present coupling, never
correlation history.</p>

<p>The direction of time is not in the construction. The mirror-image history
closes as well as the original, and coupling or rotating clocks changes no
invariant. Whether a closed history could carry an intrinsic arrow was settled
negatively three ways: state functionals such as entropy are periodic on a loop
because the last reading is the first; accumulated distinguishability, proposed
elsewhere as a Fisher-information clock, escapes periodicity but is built from
a symmetric distance and reads the same in both directions; and the geometric
phase, which does flip sign under reversal, points each way equally across
instances. An open history with the same environment gains entropy every time.
Closure and direction cannot be had together, and this is a scope boundary for
the entropy-as-clock program of Weberszpil and Sotolongo-Costa, whose
monotonicity theorem describes an open trajectory approaching saturation.</p>

<p>The arrow that hardware does exhibit is therefore environmental, and it was
measured as such. Twenty independent qubits move monotonically toward the
ground state, twenty of twenty, with the direction present before readout
correction. Entropy is the wrong monotone for this process: at millikelvin the
resting state is pure, so entropy rises and returns while distance from
equilibrium falls throughout. A gate written on entropy failed and stands as
failed; the pre-registered replacement passed.</p>

<p>The conclusion is narrower than time emerging from entanglement and larger
than another toy clock. Sequence, local coherence, and single-configuration
correlation are classically reproducible. What survives is a clock and system
certified inseparable; a closed history that stands still as a whole and
evolves inside; a shared tempo that reports coupling but not stored
entanglement; a budget rule pricing synchrony in coherence; a three-part
history with no separable seam; and a demonstration that the construction
correctly locates the arrow of time outside itself. No gravity, metric, or
physical constant enters. What remains open is certifying an arrow inside an
open history's own conditioned slices, to the same standard, on hardware.</p>
```
