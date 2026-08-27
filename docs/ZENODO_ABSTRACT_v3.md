# Zenodo record 21878787 — revised description

*Measuring the Quantum Signature of Relational Time on Superconducting Hardware*

## What changed from the draft, and why

The draft is good — the framing, the film-reel image, the defeats-revealed-the-result
arc, and the plain-language handling of the 0.5 ceiling all work. Every number in
it checks out against the archived runs. Five things are different here.

1. **Google TPU Research Cloud is named.** The draft says "tensor-processing
   units" generically. TRC funded the entire simulation phase and the record
   should say so in the body, not only in the notes field.
2. **The missing dot is connected.** The draft moves from the monogamy result
   straight to the tripartite one, skipping the two runs that asked whether a
   *rate* could do what a *magnitude* could not. That answer completes the
   ledger and is stated here for the first time.
3. **The companion study is woven in as grounding, not appended as a footnote.**
   The strongest link was absent: the interaction used in the tripartite
   experiment IS one-axis twisting, chosen because it maximises the gap to every
   separable alternative, and it is the same interaction the companion paper
   measures and that strontium-87 clocks realize.
4. **The cost argument is made explicit.** Ten minutes a month of free-tier
   quantum processor and an optical-lattice clock's laser time are the same
   problem with different units.
5. **Two numbers restored:** IBM-10's fidelity (0.9014), which the draft
   describes but never quotes, and the fact that the tripartite result was
   replicated on independent qubits rather than measured once.

## Points to check before publishing

- **Attribution.** The internal archive credits the 118 s coherence measurement
  to Rey's group; the Ye group page was cited in conversation. The text below
  says only "a published JILA coherence measurement", which is accurate either
  way. Name a specific group only if you have the citation in front of you.
- **The tripartite fidelity 0.8814 is the re-run's value.** The first run of that
  experiment measured 0.7672 at the same point — also far above the 0.5 ceiling,
  also certifying — but one of its five gates failed for a diagnosed hardware
  reason. Describing the result as replicated is accurate and stronger than
  quoting either number alone.

---

## NOTES (Zenodo "Additional notes" field — plain text)

Research supported with Cloud TPUs from Google's TPU Research Cloud. The
simulation phase ran under a TRC grant, window 2026-04-21 to 2026-06-21,
extended one month. Hardware experiments used the IBM Quantum Open Plan and no
TRC resources. This work does not claim that time in nature is emergent, does
not test quantum gravity, and does not realize a physical Page-Wootters
universe: the history states are engineered on two to five qubits. The views
expressed are those of the author and do not reflect the official policy or
position of IBM, the IBM Quantum team, or Google.

---

## DESCRIPTION (Zenodo description field — paste as HTML)

```html
<p><em>"If you see the Buddha, kill the Buddha." &mdash; Linji Yixuan</em></p>

<p>This work began with a result that looked quantum and a decision to try to
destroy it.</p>

<p>The question concerns relational time: whether one part of a quantum system
can act as a clock for another. In the Page&ndash;Wootters construction, named
for the physicists who proposed it, the complete state is stationary while its
parts remain correlated in an orderly sequence. It resembles a film reel lying
still on a table &mdash; nothing happens to the reel as a whole, yet one frame
locates what is happening in another. The experimental question was never
whether this picture could be programmed. It was whether anything observed
inside it required quantum entanglement rather than ordinary classical
correlation.</p>

<p>The search ran on Google's TPU Research Cloud, using a damped linear
oscillatory state-space model called D-LinOSS. In plain terms, D-LinOSS
represents a complicated signal as a small collection of oscillations, each with
its own frequency and decay rate, which made it a natural scout for a problem
about clocks, phase and decoherence. It did not outperform every simpler
predictor, and that failure was the useful part. Its residual errors repeatedly
pointed at the assumptions that were wrong. It identified overlap between
neighbouring clock records, rather than entanglement alone, as the variable
controlling the decay law. More importantly, it once mistook classical
random-telegraph noise for a multimode quantum signal. That false positive
supplied the rule governing everything after it: a learned shape can identify
interesting dynamics, but it cannot certify their quantum origin.</p>

<p>That suggests a division of labour other laboratories can reuse. A
physics-matched learning model searches a large simulation space, exposes
fragile assumptions, and manufactures the strongest classical counterexamples it
can find. Scarce hardware is then spent only on the question that survives those
attacks. Here the scarce resource was a free-tier quantum processor offering
about ten minutes a month; in an optical-lattice clock it is laser time and
atom-loading cycles. The economics differ, the logic does not. D-LinOSS was
never used to clean up hardware noise or to announce a discovery &mdash; it was
a hypothesis-and-adversary generator whose mistakes determined what the
experiment actually needed to measure.</p>

<p>The first hardware signal looked promising. Read one register as a clock, and
the other appeared to evolve. A deliberately classical clock produced the same
evolution, showing that an orderly sequence alone is not a quantum signature. A
second test measured coherence between different clock readings and did separate
the intended state from that classical control &mdash; until an adversarial
product state containing no entanglement at all scored as much as 4.2 times
higher. A joint clock-and-system measurement was designed to repair the problem,
and a separable mixture, an ordinary probabilistic mixture of unentangled
states, outperformed the intended state by a factor of 1.7.</p>

<p>Those defeats revealed the actual result. Any probability distribution
obtained from a single local measurement setting can be reproduced by some
separable state. No clever statistic extracted from that one distribution can
certify entanglement, because the classical imitation reproduces the
distribution before the statistic is ever calculated. The quantum boundary does
not lie in one especially suggestive number. It lies in relationships among
measurements that cannot all be performed in the same basis.</p>

<p>Measurements in several complementary bases crossed that boundary. They
reconstructed fidelity, a score between zero and one measuring how closely the
prepared state matches the intended quantum history. The observed values were
0.9419 and 0.8829. Those decimals matter because the target histories divide
quantum weight evenly across the clock&ndash;system split, which makes 0.5 the
greatest fidelity any separable state can reach. Clearing 0.5 therefore does
more than show a good circuit &mdash; it excludes every separable explanation
the measurement model allows, and both values cleared it by a wide margin while
the adversarial controls stayed below.</p>

<p>A later experiment put the mechanism's three defining properties on a single
preparation, at fidelity 0.9014. The complete state returned close to itself
when the clock was advanced and the system evolved by the matching operation,
which is what stationary means here; either operation alone, or the wrong
pairing, broke the return. Conditioning on successive clock readings
simultaneously reconstructed the system's internal evolution. That realized the
central Page&ndash;Wootters conjunction on one engineered state: globally
stationary as a quantum ray, internally evolving relative to its clock, and
certified entangled rather than merely classically correlated.</p>

<p>Further experiments asked what that entanglement costs, moving continuously
between a clock entangled with its own system and a clock correlated with a
second clock. The two capabilities moved in opposite directions, with
correlations close to &minus;1 &mdash; as one rose the other fell almost point
for point. This is the operational content of complementarity and monogamy in
the tested states: one finite correlation budget cannot be spent completely on a
clock's internal history and simultaneously on agreement with another clock. It
does not forbid clocks from interacting. It says that no pairwise correlation
magnitude is free to serve as a shared time reference once both clocks are
already spending that resource internally.</p>

<p>The natural next question was whether a rate could do what a magnitude could
not. Two clocks were coupled directly, and the rates they acquired belonged to
neither of them individually &mdash; a shift visible in a single-qubit
measurement on one clock, following a law with no free parameters, which fitted
the data more than two hundred times better than any model without the coupling.
A companion test then showed that the same reading is blind to entanglement: a
pair prepared with substantial, independently confirmed entanglement, and then
decoupled, reads exactly like one uncoupled clock. The ledger therefore has two
columns. A local magnitude reports how much correlation a subsystem has spent
and never with whom. A local rate reports that a subsystem is coupled right now,
and at what rate, and never how much entanglement it has accumulated.</p>

<p>The strongest extension divided the evolving system into two interacting
parts and asked whether any one of the three participants &mdash; the clock, or
either system half &mdash; could still be separated from the others. The
interaction chosen was one-axis twisting, selected because it leaves the largest
possible gap between the intended state and every separable alternative, and it
is the same interaction the companion study measures. At the balanced point,
every state separable across at least one of those divisions has fidelity no
greater than 0.5. The measured fidelity was 0.8814, far beyond that ceiling, and
the result was replicated on a second run using different physical qubits. A
clock detached from an entangled system pair stayed below the ceiling, as did a
deliberately chosen setting where the history state collapses to a product and
certification is impossible by construction. The result certifies genuine
tripartite entanglement: the clock and the system's internal interaction form one
quantum structure that cannot be rebuilt as a mixture in which any participant is
merely attached to the other two.</p>

<p>That interaction is where this study meets its companion, and it is why the
pairing matters. One-axis twisting is not a convenient abstraction. It is the
interaction strontium-87 optical-lattice clocks realize through superexchange,
its native operations are the clock-laser phase shifts and Rabi pulses such
experiments already perform, and the decoherence rate used throughout is
anchored to a published JILA coherence measurement of 118 seconds. The companion
study derives the surviving coherence of that system in closed form &mdash; a
product of overlap factors, one for every subsystem that acquires distinguishing
information &mdash; and recovers both the predicted curve and its exact null on a
quantum processor. Neither study reproduces data from an atomic-clock laboratory,
and neither has been run in one. What they do together is place an engineered
relational clock and a laboratory-realizable interaction on the same footing, so
that a prediction made in one can be falsified in the other.</p>

<p>The pairing also supplies a contrast neither study could produce alone. At the
null of the companion's curve, the two boundary atoms are completely unentangled,
yet each one on its own is in exactly the state of one half of a maximally
entangled pair. No measurement performed on a single atom distinguishes those two
situations. A correlator reading both at once separates them immediately. That is
the same lesson the relational-time defeats taught, arriving from the opposite
direction and in a system a laboratory can actually build.</p>

<p>The achievement is consequently narrower than proving that time itself
emerges, and stronger than demonstrating another programmable clock. Apparent
evolution, local coherence and single-setting correlations all crossed back into
the classical domain when challenged properly. What remained beyond the boundary
was experimentally certifiable nonseparable organization: complementary
measurements requiring an entangled clock&ndash;system history, a rate that
reports present coupling and nothing about accumulated entanglement, and finally
a genuinely three-part quantum history. The work did not find one magical reading
of quantum time. It found where classical correlation stops being an adequate
physical explanation &mdash; and built a method other laboratories can use to
locate that boundary before spending their measurement budget.</p>
```
