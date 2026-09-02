# Zenodo record 21878787 - description, v9

*Measuring the Quantum Signature of Relational Time on Superconducting Hardware*

## Changes in v9

**RELEASE GATE.** The published record (v1.3.0) does not contain the coupled-rate
runs, the three-part certification, or the arrow survey. This description goes
with the v1.4.0 release only.

**Voice.** Rewritten in the first person, in the register of the author's own
writing sample: counted cycles, the body as a clock, short plain sentences. The
results are unchanged and every number is the archived one.

**New material.** The arrow survey: twenty qubits, every one settling toward the
ground state, entropy rising and then falling. The first run gated on the wrong
quantity and failed; the re-run pre-registered trace distance to the ground state
and passed all four gates, 20 of 20, with the direction standing before any
readout correction. Both runs are in the record and the failed gates stay failed.
See `docs/AQ_PAGE_WOOTTERS_IBM_21B_RESULTS_2026-09-01.md`. The "closing the loop" paragraph is corrected: the cyclic
history state was already built and certified on one preparation (IBM-10), so
the loop is closed. The arrow inside a closed loop is now settled too,
and negatively: no state functional, no accumulated distance and no
oriented quantity supplies one. The closing paragraphs state that trade
and name what is actually left open.

**The balloon** carries the companion paper's teleportation and, deflating slowly,
the arrow. **Pure ASCII, no formulae, no headers inside the description.** The
hardware vendor is never named.

---

## NOTES (Zenodo "Additional notes" field, plain text)

Research supported with Cloud TPUs from Google's TPU Research Cloud, whose grant
carried the entire simulation phase (2026-04-21 to 2026-06-21, extended one
month). The quantum hardware phase used a free public access tier and no TRC
resources. This work does not claim that time in nature is emergent, does not
test quantum gravity, and does not realize a physical Page-Wootters universe: the
history states are engineered on two to five qubits. No data from an atomic clock
laboratory was used, and no protocol here has been executed in one. The arrow
survey reports a direction set by a dilution refrigerator, not by gravity.

---

## DESCRIPTION (Zenodo description field, paste as HTML)

```html
<p>What is a clock without something to be late for.</p>

<p>I count my age in the number of times the earth has gone round the sun. My
seasons are the tilt of its axis. My days are its spin, a return of the dawn. My
weeks are arbitrary. None of those is time. They are things that happen regularly
enough that I can count them, and the counting is what I call time. Every
instance of my being is decaying into another state, and my memory strings those
states together and calls the string a history. That is the whole idea in this
paper, and it is not mine. It is a page out of Page and Wootters' book, from
1983, and I spent the better part of a year trying to prove it was nothing.</p>

<p>First, what this is not. It is not Einstein. In relativity, clocks run at
different rates depending on how fast they move and how deep they sit in a
gravitational field, but they are still clocks, ticking through a time that
exists outside them. Page and Wootters throw the outside time away.</p>

<p>Their construction has three steps. Take a closed quantum system that is
completely still, nothing changing anywhere in it. Divide it in two and call one
part the clock and the other the system. Read the clock, and ask what the system
looks like given that reading. Then the next reading, and the next. What comes
back is an ordered sequence of system states, exactly as if the system had been
evolving, though the whole never moved. A film reel lying on a table has the same
shape. The reel does nothing and every frame exists at once, but the frames are
ordered and each records what its neighbours contain, so anyone living inside a
frame would swear time was passing. Page and Wootters proposed that this, rather
than movement through some external time, is what time is for anything with
nothing outside it. The question I asked was never whether a computer could
imitate that. It was whether anything measurable inside it truly required
quantum entanglement, or whether ordinary correlation would account for every
number just as well.</p>

<p>Here is the one idea that has to be understood, and it is about clocks, so it
stays where the subject is.</p>

<p>Take two ordinary wind-up clocks. Set them to the same time, wind them, put
them in separate rooms. They agree. Look at one and you know the other. Nothing
interesting has happened. Each had a definite time on its face the whole while
and you had not looked yet. Their agreement was arranged in advance, when they
were set.</p>

<p>Now the strange version. Two clocks with no reading at all until somebody
looks at one. Not hidden. Not unknown. Not there. And still, every time both are
read, they agree. That is entanglement. The agreement cannot have been arranged
in advance, because in advance there was nothing to arrange. If neither clock
has a reading of its own, then what time is it stops being a question about one
clock. It is only a question about the pair. That is what relational time means
here, and it is why everything that follows is about pairs.</p>

<p>All of this work is one question asked over and over. Were the clocks wound
together, or is it the strange version? The two are identical from any single
measurement. Whatever the strange version shows you, a pair wound in advance can
be built to show the same thing. They come apart only when you compare
measurements that cannot both be made on the same pair. Learning that took three
failures.</p>

<p>The simulation phase ran on Google's TPU Research Cloud, whose grant made the
search possible at all. The scout was a damped linear oscillatory state-space
model, D-LinOSS: a learning model that describes a complicated signal as a
handful of oscillations, each with its own frequency and its own rate of dying
away. Reasonable for a problem about clocks, phase and decay. It never beat its
simpler competitors, and I would rather say that plainly than quietly: on every
recorded comparison it lost. The useful part was the shape of the losses. Where
it failed told me which assumption was wrong. It pointed at the overlap between
neighbouring clock readings, rather than entanglement on its own, as the thing
controlling how fast the signal decayed, and hardware later confirmed exactly
that. Once, memorably, it mistook ordinary electrical noise for a rich quantum
signal. That one false positive gave me the rule everything afterwards obeyed. A
learned pattern can tell you where something interesting is happening. It can
never certify that the something is quantum.</p>

<p>That is a division of labour any laboratory can copy. Let a cheap model roam a
large simulation space, break your assumptions, and build the strongest classical
fake it can. Then spend the expensive instrument only on the one question that
survived. Here the expensive instrument was a publicly accessible superconducting
quantum processor on a free tier, about ten minutes of machine time a month. In an
atomic clock laboratory the scarce thing is laser time, and the hours it takes to
trap and cool the atoms again after every run. The units differ. The arithmetic
does not.</p>

<p>The first hardware signal looked wonderful. Read one register as a clock and
the other appeared to evolve in step with it. Then a deliberately classical
clock, built with no entanglement whatsoever, produced the same apparent
evolution. Orderly sequence proves nothing. A second attempt measured a subtler
quantity, the coherence between different clock readings, and it did separate the
intended state from the imposter, right up until a purpose-built adversarial
state with zero entanglement scored 4.2 times higher than the real thing. A third
attempt measured clock and system together, which should have closed the
loophole, and an ordinary mixture of unentangled states beat the intended state
by a factor of 1.7.</p>

<p>Three defeats in a row, and they were the result. Any set of outcomes
collected in a single experimental configuration can be reproduced exactly by
some unentangled state. No statistic from one configuration can prove
entanglement, because the fake has already reproduced the raw numbers before the
statistic is computed. The boundary between quantum and classical does not live
inside one impressive measurement. It lives in the relationships between
measurements that physically cannot be performed at the same time.</p>

<p>Measured that way, the boundary was crossed. Several mutually incompatible
configurations were combined to reconstruct fidelity, a score from zero to one
saying how closely the state built matches the state intended. The values were
0.9419 and 0.8829. Those decimals carry the whole argument. The intended states
divide their quantum weight evenly between clock and system, and that even
division imposes a hard ceiling of 0.5 on every unentangled state without
exception. Clearing 0.5 does not mean a well-built circuit. It eliminates the
entire classical explanation. Both numbers cleared it by a wide margin while the
adversarial controls stayed underneath, where they belong.</p>

<p>A later experiment demanded all three defining features from one single
preparation, and it used a history that closes on itself: the last clock reading
sits next to the first, a reel spliced end to end with no beginning. Advance the
clock and evolve the system by the matching amount and the whole state returns to
itself, at fidelity 0.9014, which is what standing still means. Pair the two
wrongly, or run the system backwards against the clock, and the return collapses
to 0.02. At the same time, reading the clock and asking what the system is doing
reconstructs the system's own internal history. Standing still as a whole,
evolving on the inside, closed into a loop, and certified entangled rather than
merely correlated, all on one state. So the loop is not an open question. It is
built and measured. What it does not have, and cannot have, is a direction; the
mirror-image loop closes just as well. I will come back to that.</p>

<p>A separate experiment asked what happens when two clocks simply run at
different rates, which is the situation relativity actually puts them in. Set the
ratio of their rates and ask whether the pair ever returns to its starting
alignment. It does when the ratio is a whole number and fails when it is not:
closure of 0.98 to 1.00 at whole-number ratios against 0.58 to 0.74 elsewhere,
with the ratio recovered to within 0.008. Two meshing gears do the same and for
the same reason. Wheels at different speeds come back into alignment only when
their rates stand in a whole-number ratio. The consequence is worth stating
carefully, because it is where this work touches what most people mean by
relative time: two clocks at different gravitational potentials have a rate ratio
that is generically not a whole number, so such a pair admits no exact shared
cycle at all. To be explicit, no gravity, metric or physical constant was
simulated anywhere here. The ratio is a dimensionless number set by hand, and
real gravitational dilation is about eight orders of magnitude below the noise
floor of this hardware. Only the mechanism is demonstrated.</p>

<p>Putting those two findings side by side raised a question nobody had asked.
If mismatched rates destroy the shared cycle, and coupling two clocks changes the
rates they display, can coupling bring the cycle back? In exact calculation it
can, precisely. Pairs at an irrational ratio, which never return on their own,
return perfectly once an interaction of the right strength is switched on, and
any whole-number target is reachable. Commensurability is not something a pair
has or lacks. It is something an interaction can impose. This is calculation,
not measurement, with the same caveats as above.</p>

<p>Then the question became what that costs, and here the work found its rule.
Take a clock entangled with its own system and slowly convert it into a clock
correlated with a second clock. The two abilities move in opposite directions,
almost point for point. Two clocks cannot both be internally coherent and
entangled with each other for free, because whatever they spend agreeing with
one another is taken directly out of the coherence each needs in order to be a
clock at all. Correlation is a budget, and no clock spends the same portion
twice.</p>

<p>Two people are the clearest version of this. Each arrives with their own
rhythm. Raising a child together creates something that is neither of them,
draws on both, and costs each of them capacity they had before. When the child is
grown the two resume their own rhythms, but neither is who they were, and they
are bound in a way they were not. Two clocks do exactly that, and the numbers are
not a flourish. Couple them and each falls to 0.888 of its original coherence
while their entanglement climbs to 0.459. Uncouple them and both figures freeze
there, unchanged at every later moment checked. One clarification, because the
image runs slightly ahead of the physics: the child here is the shared period
itself, not a third clock. Nothing independent is created. What survives is the
pair, permanently altered. That also prices the repair above. Restoring a shared
cycle to mismatched clocks entangles them substantially, and the budget rule says
where that is taken from.</p>

<p>The next experiments coupled two clocks directly and watched their rates
instead of their correlations. The rates that appeared belonged to neither clock
individually: a shared tempo, visible in a measurement on one clock alone,
following a formula with no adjustable parameters that fit the data more than
two hundred times better than any description without the coupling. No pair of
clocks wound in advance ticks at a rate neither was wound to. But a companion
test showed the same reading is blind to entanglement. Prepare a pair with
substantial, independently confirmed entanglement, decouple them, and the reading
becomes indistinguishable from a lone clock that was never entangled with
anything. So the books have two columns. How much correlation a system has spent
is visible locally but never says with whom. Whether it is coupled right now, and
how fast, is also visible locally and says nothing about what it has stored.</p>

<p>The strongest result came next. The evolving system was split into two
interacting halves, making three participants, and the question was whether any
one could still be peeled away from the other two. The interaction chosen for the
halves was one-axis twisting, because it leaves the widest gap between the real
state and every unentangled imitation, and because it is the interaction the
companion study measures. At the balanced point, any state in which even one
participant is separable from the rest is capped at fidelity 0.5. The measurement
returned 0.8814, repeated on a second set of physical qubits. Two controls
behaved as required: a clock merely attached to an entangled pair stayed below
the cap, and so did a setting chosen so the state collapses into a product. The
three-part history is one quantum object. It cannot be rebuilt as a clock bolted
onto a separately entangled pair, nor as any other two-against-one
arrangement.</p>

<p>That interaction is where this study touches the ground, and it is why the
companion paper exists. One-axis twisting is what strontium-87 optical lattice
clocks, the most accurate clocks ever built, produce naturally between their
atoms, and the operations needed to steer it are the clock-laser phase shifts and
Rabi pulses those laboratories already perform daily. The companion study derives
in closed form how much coherence survives such an interaction, a product of
overlap factors, one for every extra atom that learns something distinguishing
about the pair being measured, and recovers that curve, and the exact point where
it crosses zero, on hardware. It also carries a teleportation, and that is where
I finally found an image for what a measurement does.</p>

<p>A balloon. Alice has one, filled with a gas she does not know, to a pressure
she does not know. She pops it. The balloon is gone, and a sound is left. She
sends Bob not the recording, which would be cheating, but only which of four
kinds of pop it was. Bob has a matched balloon from the same batch. With those
two bits and his matched balloon he fills to the right pressure and pops it, and
the same sound comes out. That is the whole of teleportation. The state was
destroyed at one end, two ordinary bits travelled, and the state reappeared at
the other end, and the reason two bits were enough is that the matched balloon
was already shared. The pop is what every measurement in this work does. The
balloon is gone afterwards. You get a sound, and you learn something from it,
and you can never un-pop it.</p>

<p>Which brings me to the direction of time, because a loop has none and a pop
has exactly one. Everything above is reversible. The history states run forwards
and backwards equally well, every conditioned frame is pure, and I checked with
calculation that coupling two clocks does not make them agree on a direction, and
that rotating one until it agrees changes nothing physical at all. The
orientation of a clock is a label. No arrow comes out of the construction, and I
had promised myself I would not put one in by hand. So I asked the hardware
instead, and I asked cheaply: twenty qubits, each set spinning in the same
superposition, left alone for a series of real delays out to a hundred and
seventy-five microseconds, and each one read back at every delay. Because they
never touch, one circuit reads all twenty at once, and the whole survey is
twenty-one circuits.</p>

<p>Every one of the twenty settled toward the ground state, and none moved away.
Not one exception, and the direction held before any readout correction was
applied, which was the check that mattered, because a direction that only appears
after correction is one the correction produced. That is the shared arrow: not
gravity, not the loop, but the refrigerator, colder than the qubits by a wide
margin, pulling every one of them the same way.</p>

<p>And here the balloon comes back, deflating instead of popping. I had gated the
run on entropy, expecting it to rise and stay risen. It rose and then fell, on
every qubit. A balloon let go of does the same: taut and quiet, then the rush
and noise of the air leaving, then limp and quiet again. The noise is the middle,
not the end. At this temperature the resting state of a qubit is pure, so
entropy climbs during the approach and returns toward zero on arrival. Two fast
qubits made the whole trip before my first sample and read as flat, which is how
I found out. The arrow points toward rest, not toward disorder, and near the end
those are opposite directions. I record that gate as failed, because it was
written wrong, and the correct reading as post-hoc, because it was found after.
The re-run with the right quantity took twenty-nine seconds. It was done, and
it held, twenty of twenty, with the direction standing before any correction was
applied.</p>

<p>What was achieved is narrower than showing that time itself emerges from
entanglement, and more than programming another toy clock. Apparent evolution,
local coherence, and correlations from any single configuration all turned out
to be reproducible by unentangled states once challenged properly, and each of
those retreats is documented rather than buried. What remained is a structure no
unentangled description reproduces: a clock and its system certified as one
inseparable whole; a closed loop of history with no beginning that stands still
as a whole and evolves inside; a shared tempo between coupled clocks that reports
present coupling and nothing about stored entanglement; a budget rule saying no
clock is internally coherent and externally synchronized without paying for
both; a three-part history that cannot be taken apart at any seam; and, sitting
outside all of it in the apparatus, one direction that every clock obeys because
something colder is pulling.</p>

<p>Time is relative. That is not Einstein and it is not quantum physics, it is
what the word means. I left a question open a moment ago, whether the arrow the
refrigerator supplies could be made to belong to the clocks instead by giving the
history somewhere large and varied enough to lose information into. It has an
answer now, and for a history that closes the answer is no. Anything read off the
state, entropy included, is periodic on a loop, because the last reading is the
first. Anything accumulated along the journey escapes that trap, but it is built
out of a distance, and a distance is the same in both directions, so it counts
how far and never which way. That leaves a quantity that flips sign when the loop
is run backwards, which genuinely does tell the two directions apart, and across
six hundred loops it pointed each way about equally often. Three routes, three
different reasons, all shut.</p>

<p>What does carry a direction is a history that does not close. Same bath, same
discarding, drop only the requirement that it come back to its start, and it ends
higher than it began every time. So the trade is forced rather than incidental. A
history can close on itself with no beginning, or it can have a direction, and
not both. This work built and certified the first kind, which is why the arrow it
went on to measure sits in the refrigerator, outside the clocks, exactly where the
construction says it has to sit. What is still open needs hardware rather than
calculation. An open history ought to carry an arrow in its own conditional
slices rather than borrowed from the apparatus, and nothing here has certified
one to the standard the rest of this work used.</p>

<p>The entire effort ran on donated tensor-processor time and roughly ten minutes
a month of free public quantum hardware. No privileged access, no purpose-built
apparatus, no budget worth the name. It produced a result no classical
explanation accounts for, together with the adversarial method used to be sure,
and it demonstrates that the quantum boundary is now cheap enough to go and look
at. The looking is worth doing carefully, because the first three things that
looked quantum were not, and the first arrow I measured was the wrong one.</p>
```
