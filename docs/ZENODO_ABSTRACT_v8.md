# Zenodo record 21878787 — description, v8

*Measuring the Quantum Signature of Relational Time on Superconducting Hardware*

## Changes in v5

**RELEASE GATE, read this first.** The published record (v1.3.0, tagged
2026-08-17) does NOT contain the coupled-rate runs or the three-part
certification: those were recorded 2026-08-19 through 08-25. This description
covers them, so it must not be pasted onto the current record. It goes with the
v1.4.0 release, which `.zenodo.json` is already set for.

**Pure ASCII, verified.** Zero HTML entities, zero non-ASCII characters, zero
bare ampersands. Only `<p>`, `<em>` and one `<strong>`.

**The dilation thread is now woven through, and it is the largest change.** The
commensurability result was absent from every earlier draft. It is the point
where this work touches what most readers mean by relative time: two clocks at
different gravitational potentials have a generically non-whole-number rate
ratio and therefore share no exact cycle at all. Meshing gears carry it exactly.
Its scope caveat travels with it in the same paragraph, unabridged.

**A new result follows it, computed for this revision.** If mismatched rates
destroy the shared cycle and coupling changes the displayed rates, coupling can
restore the cycle exactly. Pairs at irrational ratios that never return on their
own return perfectly at a solved coupling strength, and the displayed ratio is
continuous in the coupling so any whole-number target is reachable. Archived and
reproducible at `theory/verify_coupling_restores_closure.py`. Labelled in the
text as calculation rather than measurement.

**That closes the loop with the budget rule.** The restoring interaction
generates concurrence 0.52 to 0.72, and the monogamy result says where that comes
from. A shared cycle between mismatched clocks is purchasable, and the currency
is the coherence that made each one a clock.

**The gloves are retired entirely**, not repaired. They failed the same way the
newspaper did: correct in isolation, but not the subject, so the reader has to
translate back to clocks unaided and the translation does not work. A glove has
no rate and nothing to share, so it cannot reach shared time, coupled evolution
or the rate-ratio result. The distinction is now made with two wind-up clocks,
which is what the paper is about, and the measurement-choice point is simply
stated rather than dressed in an image. See `docs/ANALOGY_STRESS_TEST.md`.

**Not used:** the I Ching, on the grounds recorded in
`docs/ANALOGY_STRESS_TEST.md`, though see the note there about the
characterisation being corrected. The editing-floor image is held for the
irreducibility result rather than the shared-rate result, for reasons in the same
file.

---

## NOTES (Zenodo "Additional notes" field, plain text)

Research supported with Cloud TPUs from Google's TPU Research Cloud, whose grant
carried the entire simulation phase. Grant window 2026-04-21 to 2026-06-21,
extended one month. The quantum hardware phase used a free public access tier and
no TRC resources. This work does not claim that time in nature is emergent, does
not test quantum gravity, and does not realize a physical Page-Wootters universe:
the history states are engineered on two to five qubits. No data from an atomic
clock laboratory was used, and no protocol here has been executed in one.

---

## DESCRIPTION (Zenodo description field, paste as HTML)

```html
<p><em>"If you see the Buddha, kill the Buddha." (Linji Yixuan)</em></p>

<p>This work began with a result that looked quantum, and a decision to spend
several months trying to destroy it. The destruction kept succeeding, which was
the discouraging part. What survived at the end was smaller than the original
claim and far more solid, and working out <em>why</em> it survived turned out to
be the actual finding. The thing that would not go away was a signature sitting
outside anything that could be described as a classical, causal sequence of
events: a correlation with no story behind it in which one thing happens and then
causes the next.</p>

<p>First, what this is not. It is not Einstein. In relativity, clocks run at
different rates depending on how fast they move and how deep they sit in a
gravitational field, but they are still clocks, ticking away through a time that
exists outside them. The idea under test here, put forward by Don Page and
William Wootters, throws the external time away completely.</p>

<p>Their construction takes three steps. Begin with a closed quantum system that
is completely static, with nothing changing anywhere in it. Divide it in two and
call one part the clock and the other part the system. Now read the clock, and
ask what the system looks like given that particular reading. Repeat for the next
clock reading, and the next. What comes back is an ordered sequence of system
states, exactly as if the system had been evolving the whole time, even though
the total state never moved at all. A film reel lying on a table has the same
shape. The reel is not doing anything and every frame exists at once, but the
frames are ordered and each one records what its neighbours contain, so anyone
living inside a frame would report that time is passing. Page and Wootters
proposed that this, rather than movement through some external time, is what time
actually is for a system with nothing outside it. The question here was never
whether a computer could imitate that arrangement. It was whether anything
measurable inside it truly required quantum entanglement, or whether ordinary
classical correlation would account for every number just as well.</p>

<p>Here is the only idea in this work that has to be understood, and it is
about clocks, so it stays where the subject is.</p>

<p>Take two ordinary wind-up clocks. Set them to the same time, wind them, put
them in separate rooms. They agree. Look at one and you know what the other
says. Nothing interesting has happened. Each clock had a definite time on its
face the whole while and you had simply not looked yet. Their agreement was
arranged in advance, at the moment they were set.</p>

<p>Now the strange version. Two clocks with no reading at all until somebody
looks at one. Not hidden. Not unknown. Not there. And still, every time both are
read, they agree. That is entanglement. The agreement cannot have been arranged
in advance, because in advance there was nothing to arrange.</p>

<p>If neither clock has a reading of its own, then "what time is it" stops being
a question about one clock. It is only a question about the pair. That is what
relational time means here, and it is why everything that follows is about pairs
rather than about single clocks.</p>

<p>All of this work is one question asked over and over: were the clocks wound
together, or is it the strange version? The difficulty is that the two are
identical from any single measurement. Whatever the strange version shows you, a
pair wound in advance can be built to show the same thing. They come apart only
when you compare measurements that cannot both be made on the same pair. Finding
that out took three failures.</p>

<p>The simulation phase ran on Google's TPU Research Cloud, whose grant made the
search possible at all. The tool was a damped linear oscillatory state-space
model called D-LinOSS; in ordinary terms, a learning model that describes a
complicated signal as a handful of oscillations, each with its own frequency and
its own rate of dying away. That made it a reasonable scout for a problem about
clocks, phase and decay. It never beat its simpler competitors, and that is worth
saying plainly rather than quietly: on every recorded comparison, it lost. The
useful part was the <em>shape</em> of the losses. Where it failed told us which
assumption was wrong. It pointed at the overlap between neighbouring clock
readings, rather than entanglement on its own, as the quantity actually
controlling how fast the signal decayed, and hardware later confirmed precisely
that. And once, memorably, it mistook ordinary classical electrical noise for a
rich quantum signal. That single false positive supplied the rule everything
afterwards obeyed: a learned pattern can tell you where something interesting is
happening, but it can never certify that the something is quantum. The model
earned its keep by being wrong in structured, informative ways.</p>

<p>That is a division of labour any laboratory can copy. Let a cheap learning
model roam a large simulation space, break your assumptions, and build the
strongest classical fake it can manage. Then spend the expensive instrument only
on the one question that survived the assault. Here the expensive instrument was
a publicly accessible superconducting quantum processor on a free tier, offering
roughly ten minutes of machine time a month. In an atomic clock laboratory the
scarce resource is laser time, and the hours it takes to trap and cool the atoms
again after every run. The units differ; the arithmetic does not.</p>

<p>The first hardware signal looked wonderful. Read one register as a clock, and
the other register appeared to evolve in step with it. Then a deliberately
classical clock, built to contain no entanglement whatsoever, produced the same
apparent evolution. Orderly sequence alone proves nothing. A second attempt
measured a subtler quantity, the coherence between different clock readings, and
this time it did separate the intended state from the classical imposter, right
up until a purpose-built adversarial state with zero entanglement scored 4.2
times <em>higher</em> than the real thing. A third attempt measured clock and
system together, which should have closed the loophole, and an ordinary
probabilistic mixture of unentangled states beat the intended state by a factor
of 1.7.</p>

<p>Three defeats in a row, and they were the result. The pattern was not bad
luck. Any set of measurement outcomes collected in a single experimental
configuration can be reproduced exactly by some unentangled state. No statistic
computed from that one configuration can ever prove entanglement, because the
classical fake has already reproduced the raw numbers before the statistic is
calculated. The boundary between quantum and classical does not live inside one
especially impressive measurement. It lives in the relationships between
measurements that physically cannot be performed at the same time.</p>

<p>Measured that way, the boundary was crossed. Several mutually incompatible
measurement configurations were combined to reconstruct a quantity called
fidelity, a score from zero to one saying how closely the state actually built
matches the state intended. The values were 0.9419 and 0.8829. Those decimals
carry the whole argument, because the intended states divide their quantum weight
evenly between clock and system, and that even division imposes a hard ceiling of
0.5 on any unentangled state whatsoever. Not most unentangled states; every one
of them, without exception. Scoring above 0.5 therefore does not merely indicate
a well-built circuit. It eliminates the entire classical explanation, and both
numbers cleared the ceiling by a wide margin while the adversarial controls
stayed underneath, where they belong.</p>

<p>A later experiment demanded all three defining features of the mechanism from
one single preparation, at fidelity 0.9014. Advance the clock and evolve the
system by the matching amount, and the total state returns to itself, which is
what it means for the whole thing to be standing still. Do only one of those, or
pair them wrongly, and the return breaks. At the same time, reading the clock and
asking what the system is doing reconstructs the system's own internal history.
Standing still as a whole, evolving on the inside, and certified entangled rather
than merely correlated, all on one state.</p>

<p>A separate experiment asked what happens when two clocks simply run at
different rates, which is the situation relativity actually puts them in. Set the
ratio of their rates and ask whether the pair ever returns to its starting
configuration, closing the cycle. It closes when the ratio is a whole number and
fails when it is not: measured closure of 0.98 to 1.00 at whole-number ratios
against 0.58 to 0.74 elsewhere, with the ratio itself recovered to within 0.008.
Two meshing gears behave the same way and for the same reason. Wheels turning at
different speeds come back into the same relative alignment only when their rates
stand in a whole-number ratio; at any other ratio they never repeat. The
consequence is worth stating carefully, because it is the point where this work
touches the subject most people mean by relative time: two clocks sitting at
different gravitational potentials have a rate ratio that is generically not a
whole number, so a pair like that admits no exact shared cycle at all. The
stationarity certified earlier is a property of clocks whose rates happen to
match up, not a general feature of clocks running differently. To be explicit
about what was and was not done, no gravity, metric or physical constant was
simulated anywhere in this. The ratio is a dimensionless number set by hand, and
genuine gravitational time dilation is roughly eight orders of magnitude smaller
than the noise floor of the hardware used here. Only the mechanism is
demonstrated, at rate ratios that would correspond to absurdly strong fields.</p>

<p>Those two findings sat unconnected for some time, and putting them together
raises a question nobody had asked. If mismatched rates destroy the shared cycle,
and coupling two clocks changes the rates they display, can coupling bring the
shared cycle back? In exact calculation it can, and precisely. Pairs whose rates
stand in an irrational ratio, which never return at all on their own, return
perfectly once an interaction of the right strength is switched on. The displayed
ratio moves continuously as the coupling grows, so for any whole-number target
there is a coupling that hits it exactly. Commensurability turns out not to be a
property a pair either has or lacks; it is something an interaction can impose.
This particular calculation has not been run on hardware, and it is a statement
about a model rather than about gravity, with the same caveats as above.</p>

<p>Then the question became what that entanglement costs, and here the work found
its rule. Take a clock entangled with its own system, and slowly convert it into
a clock correlated with a second clock. The two abilities moved in opposite
directions, almost exactly point for point. Stated without mathematics:
<strong>two clocks cannot both be internally entangled and entangled with each
other for free, because whatever they spend on agreeing with one another is taken
directly out of the coherence each one needs in order to function as a clock at
all.</strong> This does not forbid clocks from interacting, or from agreeing. It
says that correlation is a finite budget, and no clock gets to spend the same
portion twice. A shared sense of "now" between two good clocks is not free, and
the price is paid in exactly the resource that made them good clocks.</p>

<p>Two people are the clearest version of this. Each arrives with their own
rhythm. Making and raising a child creates something that is neither of them,
draws on both continuously, and costs each of them capacity they had before.
When the child is grown the two resume their own rhythms, but neither is who
they were, and they are bound to one another in a way they were not before. Two
clocks do exactly that, and the numbers are not a flourish. Each begins fully
coherent and unentangled. Couple them and each falls to 0.888 of its original
coherence while entanglement climbs to 0.459. Uncouple them and both figures
freeze precisely there, unchanged at every later moment checked. The shared
period is paid for out of both parties, symmetrically, and neither ever recovers
what it cost. One clarification, because the image runs slightly ahead of the
physics: the child here is the shared period itself, not a third clock. Nothing
independent is created and nothing survives the separation as its own object.
What survives is the pair, permanently altered.</p>

<p>That also prices the repair described a moment ago. The interaction that restores a shared
cycle to two mismatched clocks is not free: it entangles them substantially, and
the budget rule says where that entanglement is taken from. A shared cycle
between clocks running at different rates is purchasable, and the currency is the
coherence that made each of them a clock in the first place.</p>

<p>A natural objection is that this constrains one kind of quantity but perhaps
not another, so the next experiments coupled two clocks directly and watched
their <em>rates</em> instead of their correlation strengths. The rates that
appeared belonged to neither clock individually: a genuinely shared tempo,
visible in a measurement on one clock alone, following a formula with no
adjustable parameters that fit the data more than two hundred times better than
any description without the coupling. No pair of clocks wound in advance ticks
at a rate neither one was wound to. But a companion test then showed that the same
reading is blind to entanglement. Prepare a pair with substantial, independently
confirmed entanglement, decouple them, and the reading becomes indistinguishable
from a lone clock that was never entangled with anything. So the books have two
columns. How much correlation a system has spent is visible locally, but never
says with whom. Whether a system is coupled right now, and how fast, is also
visible locally, but says nothing at all about how much entanglement it has
stored.</p>

<p>The strongest result came last. The evolving system was split into two
interacting halves, making three participants in total, the clock and the two
halves, and the question was whether any one of them could still be peeled away
from the other two. The interaction chosen for the halves was one-axis twisting,
picked because it leaves the widest possible gap between the real state and every
unentangled imitation, and because it is the same interaction the companion study
measures. At the balanced point, any state in which even one participant is
separable from the rest is capped at fidelity 0.5. The measurement returned
0.8814, far past that cap, and it was repeated on a second run using a different
set of physical qubits. Two controls behaved exactly as required: a clock merely
attached to an entangled pair stayed below the cap, and so did a setting chosen
deliberately so that the state collapses into an unentangled product, where
passing is impossible by construction. The three-part history is therefore a
single quantum object. It cannot be rebuilt as a clock bolted onto a separately
entangled pair, nor as any other two-against-one arrangement.</p>

<p>That interaction is where this study touches the ground, and it is why the
companion paper exists. One-axis twisting is not a mathematical convenience. It
is the interaction that strontium-87 optical lattice clocks, the most accurate
clocks ever built, produce naturally between their atoms, and the operations
needed to control it are the clock-laser phase shifts and Rabi pulses those
laboratories already perform daily. The companion study derives, in closed form,
how much coherence survives such an interaction: a product of overlap factors,
one for every additional atom that learns something distinguishing about the pair
being measured. It then recovers that predicted curve, and the exact point where
the curve crosses zero, on quantum hardware.</p>

<p>Two consequences follow that matter outside this work. The first is a free
improvement. The companion analysis predicts that two phase-shift operations
applied before the final measurement recover a specific, calculable amount of
lost performance, with the gain <em>growing</em> as entanglement weakens, and
phase shifts are something a clock laboratory already does, requiring no new
apparatus at all. The second is a correction to a standard shortcut. The usual
way of reducing a cavity-coupled atomic system to a simpler twisting model turns
out to systematically <em>understate</em> the entanglement available, by roughly
tenfold in the weak-coupling regime. If that holds, experiments relying on the
shortcut have been leaving a real resource unmeasured.</p>

<p>Neither study reproduces data from an atomic clock laboratory, and neither has
been run in one. What they do jointly is put an engineered relational clock and a
genuinely laboratory-realizable interaction on the same footing, so that a
prediction made in the cheap setting can be tested in the expensive one. The two
together also produce a contrast neither could manage alone. At the zero-crossing
of the companion's curve, the two atoms in question are completely unentangled,
and yet each one examined by itself is in precisely the state of one half of a
maximally entangled pair. Nothing measured on a single atom can tell those two
situations apart. A measurement reading both at once separates them immediately.
That is the same lesson the three early defeats taught, arriving from the
opposite direction, in a system somebody can actually build out of atoms.</p>

<p>What was achieved is narrower than showing that time itself emerges from
entanglement, and considerably more than programming another toy clock. Apparent
evolution, local coherence, and correlations from any single measurement
configuration all turned out to be reproducible by unentangled states once
challenged properly, and each of those retreats is documented rather than buried.
What remained on the far side of the boundary was a structure no unentangled
description reproduces: a clock and its system certified as one inseparable
quantum whole; a shared tempo between coupled clocks that reports present
coupling and nothing about stored entanglement; a hard budget rule saying no
clock can be internally coherent and externally synchronized without paying for
both; and finally a three-part history that cannot be taken apart at any seam.</p>

<p>The open direction is closing the loop. Every history state built here runs
from a first clock reading to a last one. Whether such a history can be joined
end to end, with the final reading entangled with the first and a clock that has
no beginning, is a well-posed question in exactly this framework, and it has not
been attempted. If it can be built and certified to the same standard of proof
used here, it would turn questions that are currently argued into questions that
can be measured.</p>

<p>One last point, and it is the reason for writing any of this down. The entire
effort ran on donated tensor-processor time and roughly ten minutes a month of
free public quantum hardware. No privileged access, no purpose-built apparatus,
no budget worth the name. It nonetheless produced a result that no classical
explanation accounts for, together with the adversarial method used to be certain
of it. Whatever else that demonstrates, it demonstrates that the quantum boundary
is now cheap enough to go and look at, and that the looking is worth doing
carefully, because the first three things that looked quantum were not.</p>
```
