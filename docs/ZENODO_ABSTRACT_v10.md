# Zenodo record 21878787 - description, v10

*Measuring the Quantum Signature of Relational Time on Superconducting Hardware*

## Changes in v10

Cut from 3428 words to under 800. Structured as hypothesis, method, findings,
conclusion, and position in the literature, rather than as a run-by-run diary.
Each hardware result appears once, with what it established and why that
mattered. All numbers are the archived ones. Pure ASCII, no formulae, vendor
never named. Still gated on the v1.4.0 release.

---

## NOTES (Zenodo "Additional notes" field, plain text)

Research supported with Cloud TPUs from Google's TPU Research Cloud, whose grant
carried the entire simulation phase (2026-04-21 to 2026-06-21, extended one
month). The quantum hardware phase used a free public access tier and no TRC
resources. This work does not claim that time in nature is emergent, does not
test quantum gravity, and does not realize a physical Page-Wootters universe:
the history states are engineered on two to five qubits. No data from an atomic
clock laboratory was used, and no protocol here has been executed in one. The
arrow survey reports a direction set by a dilution refrigerator, not by gravity.

---

## DESCRIPTION (Zenodo description field, paste as HTML)

```html
<p>Page and Wootters proposed in 1983 that time need not be a background
parameter. A closed, globally static quantum state can be divided into a clock
and a system, and conditioning on each clock reading yields an ordered sequence
of system states that behaves exactly like evolution. The construction is easy
to imitate: any computer can produce an ordered sequence. The question this work
asks is whether anything measurable inside such a construction genuinely
requires quantum entanglement, or whether classical correlation reproduces every
number. This is the second of three related studies. The first derives and
measures the one-axis-twisting interaction that strontium optical lattice clocks
produce naturally between their atoms, and includes a teleportation protocol on
the same hardware; the third extends the present results from clock pairs to
networks. Together they place an engineered relational clock and a
laboratory-realizable interaction on the same footing.</p>

<p>The method was adversarial by design. On Google's TPU Research Cloud, exact
simulation, tensor-network models, and a learned damped oscillatory model
(D-LinOSS) were used not to confirm the hypothesis but to build the strongest
classical imitation of every candidate signature before any hardware was spent.
The learned model lost every direct comparison against simpler estimators, and
that was its value: where it failed pointed at the wrong assumption, and once it
mistook classical electrical noise for a quantum signal, which supplied the rule
everything afterwards obeyed. A learned pattern can locate where something
interesting is happening; it can never certify that the something is quantum.
Only measurements that a classical model provably cannot reproduce were then run
on a publicly accessible superconducting processor, on a free tier of roughly
ten minutes of machine time a month.</p>

<p>Three signatures that looked quantum were classical. Apparent evolution of a
system conditioned on a clock register was reproduced by a deliberately
unentangled clock. Coherence between clock readings separated the intended state
from that imposter, until a purpose-built zero-entanglement state scored 4.2
times higher than the real one. Joint clock-and-system statistics from a single
measurement configuration were beaten by an unentangled mixture by a factor of
1.7. The pattern is general: outcomes from any one configuration can always be
reproduced by some unentangled state, so no statistic computed from one
configuration can certify entanglement. The quantum boundary lives in the
relationships between measurements that cannot be performed at the same
time.</p>

<p>Measured that way, the boundary was crossed. Fidelity reconstructed from
mutually incompatible configurations reached 0.9419 and 0.8829 against a hard
ceiling of 0.5 for every unentangled state, with adversarial controls below the
ceiling. A cyclic history, its last clock reading adjacent to its first, showed
all three defining properties on one preparation: the whole returns to itself
under matched clock-shift and system-evolution at fidelity 0.9014 and collapses
to 0.02 when the pairing is reversed, while the conditioned slices reconstruct
the system's own evolution. Standing still as a whole, evolving inside, and
certified entangled, on a single state.</p>

<p>Four further results define what relational time can and cannot do. Two
clocks running at different rates return to their starting alignment only when
the rate ratio is a whole number, measured closure 0.98 to 1.00 against 0.58 to
0.74 elsewhere, so clocks at different gravitational potentials generically
share no exact cycle; exact calculation shows an interaction of the right
strength restores the cycle, at a price. The price is a budget rule: converting
a clock's entanglement with its own system into entanglement with a second clock
trades the two nearly point for point, each falling to 0.888 of its coherence as
mutual entanglement rises to 0.459, and neither recovers on decoupling. Coupled
clocks display a shared tempo belonging to neither, visible on one clock alone
and fitting a parameter-free formula two hundred times better than any uncoupled
description, yet the same reading is blind to stored entanglement. And a
three-part history, clock plus two interacting halves, reached fidelity 0.8814
against a 0.5 cap for any state in which even one participant is separable,
replicated on a second set of qubits with both controls below the cap. The
three-part history is one quantum object at every seam.</p>

<p>The direction of time was treated separately, because the construction has
none: the mirror-image history closes as well as the original, and coupling or
rotating clocks changes no invariant. A twenty-qubit survey then measured the
arrow the apparatus supplies. Every qubit moved monotonically toward the ground
state, twenty of twenty, with the direction present before readout correction.
Entropy was the wrong monotone: at millikelvin the resting state is pure, so
entropy rises and returns while distance from equilibrium falls throughout. A
first run gated on entropy failed and is reported as failed; the re-run
pre-registered the correct quantity and passed all four gates.</p>

<p>Finally, whether a closed history can carry an intrinsic arrow was settled
negatively by calculation, three ways. State functionals such as entropy are
periodic on a loop because the last reading is the first. Accumulated
distinguishability, proposed elsewhere as a Fisher-information clock, escapes
periodicity but is built from a symmetric distance and reads the same both ways.
The geometric phase, which does flip sign under reversal, pointed each way
equally across six hundred instances. An open history with the same bath ends
higher than it began every time. Closure and direction cannot be had together;
this work certified the closed kind, which is why its measured arrow sits in the
refrigerator. This is also a scope boundary for the entropy-as-clock program of
Weberszpil and Sotolongo-Costa, whose monotonicity theorem describes an open
trajectory approaching saturation and whose order-theoretic definition does not
extend to a cyclic clock.</p>

<p>The conclusion is narrower than time emerging from entanglement and larger
than another toy clock. Sequence, local coherence, and single-configuration
correlation are all classically reproducible. What survives is a clock and
system certified inseparable, a closed history that stands still as a whole and
evolves inside, a shared tempo that reports coupling but not stored
entanglement, a budget rule pricing synchrony in coherence, a three-part history
with no separable seam, and a measured arrow that the construction correctly
locates outside itself. No gravity, metric, or physical constant enters
anywhere. What remains open is certifying an arrow inside an open history's own
conditioned slices, to the same standard, on hardware.</p>
```
