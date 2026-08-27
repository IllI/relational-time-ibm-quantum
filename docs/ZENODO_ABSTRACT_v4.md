# Zenodo record 21878787 — description, v4

*Measuring the Quantum Signature of Relational Time on Superconducting Hardware*

## Two claims from the critique that I did not write in, and why

**"D-LinOSS suppressed machine noise enough for the experiments to lead to real
science."** The archive says the opposite, in your own words:
`README.md` — *"D-LinOSS never beat its baselines… across the entire synthetic
campaign, every measured `D-LinOSS − ridge` value is negative,"* followed by
*"Stated plainly because an earlier draft of this README overstated it."* This
overclaim was already caught and corrected once. The honest version is stronger:
D-LinOSS's contribution was **diagnostic, not predictive**. It never won, but the
shape of its losses named the right independent variable, and its one false
positive produced the rule the whole program then obeyed. A model whose failures
are the contribution is a rarer claim than a denoiser, and it is defensible.

**"The JILA lab was forcing everything through a Dicke model, which the D-LinOSS
learned and surpassed."** No support anywhere in the archive for what another
laboratory does internally, and stating it publicly would be an unforced error.
What the archive *does* hold is better and is yours: your own Dicke
generalization found the standard dispersive approximation is a **lower bound,
not an equality** — off by roughly tenfold at weak coupling — so Dicke boundary
states carry *more* entanglement than the usual reduction implies. The archive
calls this the program's most concrete falsifiable prediction for an experimental
group. That is in the text below.

## What is new in v4

- **No vendor named anywhere in the description.** The processor is described by
  what it is. Google's TPU Research Cloud is credited generously, as asked.
- **Written for a reader with no crossover.** Every term is unpacked on first
  use — entanglement, fidelity, separable, monogamy, the ceiling. Nothing
  assumes a physics background, matching the register of your own example.
- **The rule is the centrepiece**, stated the way you stated it: two clocks
  cannot both be internally entangled and entangled with each other without
  paying for it out of their own internal state.
- **The triumph arc is explicit** — stumbled on something past the classical
  boundary, spent months failing to kill it, then worked out what it was.
- **The lab payoff is concrete**: the free two-gate prediction, using operations
  a strontium clock already performs.
- **The budget argument is stated plainly** — a TPU grant and a free public
  processor, which is the accessibility claim worth making.

---

## NOTES (Zenodo "Additional notes" field — plain text)

Research supported with Cloud TPUs from Google's TPU Research Cloud, whose grant
carried the entire simulation phase. Grant window 2026-04-21 to 2026-06-21,
extended one month. The quantum hardware phase used a free public access tier and
no TRC resources. This work does not claim that time in nature is emergent, does
not test quantum gravity, and does not realize a physical Page-Wootters universe:
the history states are engineered on two to five qubits. No data from an atomic
clock laboratory was used, and no protocol here has been executed in one.

---

## DESCRIPTION (Zenodo description field — paste as HTML)

```html
<p><em>"If you see the Buddha, kill the Buddha." &mdash; Linji Yixuan</em></p>

<p>This work began with a result that looked quantum, and a decision to spend
several months trying to destroy it. The destruction kept succeeding, which was
the discouraging part. What survived at the end was smaller than the original
claim and far more solid, and working out <em>why</em> it survived turned out to
be the actual finding.</p>

<p>The subject is relational time: the idea that one part of a quantum system can
serve as a clock for another part, with no external clock anywhere. In the
Page&ndash;Wootters construction, named for the two physicists who proposed it,
the whole system sits perfectly still while its parts remain correlated in an
orderly sequence. Picture a film reel lying on a table. Nothing is happening to
the reel. But pick any frame and it tells you what is happening in the others, so
an observer living inside one frame would experience time passing. The question
was never whether a computer could be made to imitate this. It was whether
anything measurable inside it genuinely required quantum entanglement, or whether
ordinary classical correlation &mdash; the sort of correlation two shuffled decks
of cards can have &mdash; would explain every number just as well.</p>

<p>That distinction is the whole subject, so it is worth being plain about it.
Two systems are <em>classically correlated</em> if knowing something about one
tells you something about the other, the way two copies of the same newspaper
agree. They are <em>entangled</em> if they share a single quantum state that
cannot be described as two separate things at all, no matter how cleverly you
divide them up. Entanglement produces correlations, but so does the newspaper. A
result only means something new if the newspaper cannot produce it.</p>

<p>The simulation phase ran on Google's TPU Research Cloud, whose grant made the
search possible at all. The tool was a damped linear oscillatory state-space
model, D-LinOSS &mdash; in ordinary terms, a learning model that describes a
complicated signal as a handful of oscillations, each with its own frequency and
its own rate of dying away. That made it a reasonable scout for a problem about
clocks, phase and decay. It never beat its simpler competitors, and it is worth
saying that clearly rather than quietly: on every recorded comparison it lost.
The useful part was the <em>shape</em> of the losses. Where it failed told us
which assumption was wrong. It pointed at overlap between neighbouring clock
readings, rather than entanglement on its own, as the quantity actually
controlling how fast the signal decayed &mdash; and hardware later confirmed
exactly that. And once, memorably, it mistook ordinary classical electrical
noise for a rich quantum signal. That single false positive supplied the rule
everything afterwards obeyed: a learned pattern can tell you where something
interesting is happening, but it can never certify that the something is quantum.
The model earned its place by being wrong in structured, informative ways.</p>

<p>That is a division of labour any laboratory can copy. Let a cheap learning
model roam a large simulation space, break your assumptions, and build the
strongest classical fake it can manage. Then spend the expensive instrument only
on the one question that survived the assault. Here the expensive instrument was
a publicly accessible superconducting quantum processor on a free tier &mdash;
roughly ten minutes of machine time a month. In an atomic clock laboratory the
scarce resource is laser time and the hours it takes to trap and cool the atoms
again after every run. The units differ; the arithmetic does not.</p>

<p>The first hardware signal looked wonderful. Read one register as a clock, and
the other register appeared to evolve in step with it. Then a deliberately
classical clock, built to have no entanglement whatsoever, produced the same
apparent evolution. Orderly sequence alone proves nothing. A second attempt
measured a subtler quantity, the coherence between different clock readings, and
this time it did separate the intended state from the classical imposter &mdash;
until a purpose-built adversarial state with zero entanglement scored up to 4.2
times <em>higher</em> than the real thing. A third attempt measured the clock and
the system together, which should have closed the loophole, and an ordinary
probabilistic mixture of unentangled states beat the intended state by a factor
of 1.7.</p>

<p>Three defeats in a row, and they were the result. The pattern was not bad
luck. Any set of measurement outcomes collected in a single experimental
configuration can be reproduced exactly by some unentangled state. No statistic
computed from that one configuration can ever prove entanglement, because the
classical fake has already reproduced the raw numbers before the statistic is
calculated. The boundary between quantum and classical does not live in one
especially impressive measurement. It lives in the relationships between
measurements that physically cannot be performed at the same time.</p>

<p>Measured that way, the boundary was crossed. Several mutually incompatible
measurement configurations were combined to reconstruct a quantity called
fidelity &mdash; a score from zero to one saying how closely the state actually
built matches the state intended. The values were 0.9419 and 0.8829. Those
decimals carry the argument, because the intended states divide their quantum
weight evenly between clock and system, and that even division puts a hard
ceiling of 0.5 on any unentangled state whatsoever. Not most unentangled states.
Every one of them. Scoring above 0.5 therefore does not merely indicate a
well-built circuit; it eliminates the entire classical explanation, and both
numbers cleared the ceiling by a wide margin while the adversarial controls
stayed underneath where they belong.</p>

<p>A later experiment demanded all three defining features of the mechanism from
one single preparation, at fidelity 0.9014. Advance the clock and evolve the
system by the matching amount, and the total state returns to itself &mdash;
which is what it means for the whole thing to be standing still. Do only one of
those, or pair them wrongly, and the return breaks. At the same time, reading the
clock and asking what the system is doing reconstructs the system's own internal
history. Standing still as a whole, evolving on the inside, and certified
entangled rather than merely correlated, all on one state.</p>

<p>Then the question became what that entanglement costs, and here the program
found its rule. Take a clock entangled with its own system, and slowly convert it
into a clock correlated with a second clock. The two abilities moved in opposite
directions almost exactly point for point. Stated without mathematics:
<strong>two clocks cannot both be internally entangled and entangled with each
other for free &mdash; whatever they spend on agreeing with one another is taken
directly out of the coherence each one needs to function as a clock at all.</strong>
This does not forbid clocks from interacting or from agreeing. It says that
correlation is a finite budget, and no clock gets to spend the same portion
twice. A shared sense of "now" between two good clocks is not free, and the price
is paid in exactly the resource that made them good clocks.</p>

<p>A natural objection is that this constrains one kind of quantity but perhaps
not another, so the next experiments coupled two clocks directly and watched
their <em>rates</em> instead of their correlation strengths. The rates that
appeared belonged to neither clock individually &mdash; a genuinely shared
tempo, visible in a measurement on one clock alone, following a formula with no
adjustable parameters that fit the data more than two hundred times better than
any description without the coupling. But a companion test showed the same
reading is blind to entanglement: prepare a pair with substantial, independently
confirmed entanglement, decouple them, and the reading is indistinguishable from
a lone clock that was never entangled with anything. So the books have two
columns. How much correlation a system has spent is visible locally but never
says with whom. Whether a system is coupled right now, and how fast, is also
visible locally but says nothing about how much entanglement it has stored.</p>

<p>The strongest result came last. The evolving system was split into two
interacting halves, making three participants in total &mdash; the clock and the
two halves &mdash; and the question was whether any one of them could still be
peeled away from the other two. The interaction chosen for the halves was
one-axis twisting, picked because it leaves the widest possible gap between the
real state and every unentangled imitation, and it is the same interaction the
companion study measures. At the balanced point, any state in which even one
participant is separable from the rest is capped at fidelity 0.5. The measurement
returned 0.8814, far past that cap, and it was repeated on a second run using
a different set of physical qubits. Two controls behaved exactly as required: a clock
merely attached to an entangled pair stayed below the cap, and so did a setting
deliberately chosen so that the state collapses into an unentangled product,
where passing is impossible by construction. The three-part history is therefore
a single quantum object. It cannot be rebuilt as a clock bolted onto a separately
entangled pair, nor as any other two-against-one arrangement.</p>

<p>That interaction is where this study touches the ground, and it is why the
companion paper exists. One-axis twisting is not a mathematical convenience. It
is the interaction that strontium-87 optical lattice clocks &mdash; the most
accurate clocks ever built &mdash; produce naturally between their atoms, and the
operations needed to control it are the clock-laser phase shifts and Rabi pulses
those laboratories already perform daily. The companion study derives, in closed
form, how much coherence survives such an interaction: a product of overlap
factors, one for every additional atom that learns something distinguishing about
the pair being measured. It then recovers that predicted curve, and the exact
point where the curve crosses zero, on quantum hardware.</p>

<p>Two consequences follow that matter outside this work. The first is a free
improvement. The companion analysis predicts that two phase-shift operations
applied before the final measurement recover a specific, calculable amount of
lost performance, with the gain <em>growing</em> as entanglement weakens &mdash;
and phase shifts are something a clock laboratory already does, requiring no new
apparatus at all. The second is a correction to a standard shortcut. The usual
way of reducing a cavity-coupled atomic system to a simpler twisting model turns
out to systematically <em>understate</em> the entanglement available, by roughly
tenfold in the weak-coupling regime. If that holds, experiments using the
shortcut have been leaving a real resource unmeasured.</p>

<p>Neither study reproduces data from an atomic clock laboratory and neither has
been run in one. What they do jointly is put an engineered relational clock and a
genuinely laboratory-realizable interaction on the same footing, so a prediction
made in the cheap setting can be tested in the expensive one. The two together
also produce a contrast neither could manage alone: at the zero-crossing of the
companion's curve, the two atoms in question are completely unentangled, yet each
one examined by itself is in precisely the state of one half of a maximally
entangled pair. Nothing measured on a single atom can tell those situations
apart. A measurement reading both at once separates them immediately. That is the
same lesson the three early defeats taught, arriving from the opposite direction,
in a system somebody can actually build out of atoms.</p>

<p>What was achieved is narrower than showing that time itself emerges from
entanglement, and considerably more than programming another toy clock. Apparent
evolution, local coherence, and correlations from any single measurement
configuration all turned out to be reproducible by unentangled states once
challenged properly, and each of those retreats is documented rather than
buried. What remained on the far side of the boundary was a structure that no
unentangled description reproduces: a clock and its system certified as one
inseparable quantum whole, a shared tempo between coupled clocks that reports
present coupling and nothing about stored entanglement, a hard budget rule
saying no clock can be internally coherent and externally synchronized without
paying for both, and finally a three-part history that cannot be taken apart at
any seam.</p>

<p>The open direction is closing the loop. Every history state here runs from a
first clock reading to a last one. Whether such a history can be joined
end to end &mdash; the final reading entangled with the first, a clock with no
beginning &mdash; is a well-posed question in exactly this framework, and it has
not been attempted. If it can be built and certified with the same standard of
proof used here, it would give a concrete, testable handle on questions that are
currently argued rather than measured.</p>

<p>One last point, and it is the reason for writing all of this down. The entire
program ran on donated tensor-processor time and roughly ten minutes a month of
free public quantum hardware. No privileged access, no purpose-built apparatus,
no budget to speak of. It nonetheless produced a result that no classical
explanation accounts for, along with the adversarial method used to be sure of
it. Whatever else this demonstrates, it demonstrates that the quantum boundary is
now cheap enough to go and look at &mdash; and that the looking is worth doing
carefully, because the first three things that looked quantum were not.</p>
```
