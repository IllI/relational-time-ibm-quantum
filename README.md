# Bringing telescope observations home

In a two-frame movie, we could see exactly what our decoder lost. On a quantum chip, we could ask whether the information in a pair of readings survived long enough to recover a message. Those experiments give us a way to approach a bigger question: **how much of what a telescope observes can we reliably bring back to Earth?**

## Recent results

**November 2026 · We read a message from a pair of qubit measurements.** At one chosen tick of a programmed clock, the joint decoder recovered the bit in about 85% of individual shots across four test groups. A separate test detected entanglement. How much the individual readouts could reveal on their own remained unresolved. [Clock-message findings and evidence](guide/evidence.md#november-clock-message)

**September 2026 · We measured what happens while a chip waits.** In a test with 20 qubits, every one finished closer to its lowest-energy state than it began. That finding also held in the uncorrected readings. This gives us a practical question for a future memory: how much usable information survives the delay the instrument actually needs? [Experiment, controls and results](docs/AQ_PAGE_WOOTTERS_IBM_21B_RESULTS_2026-09-01.md)

**August 2026 · We checked three clock properties on the same preparation.** On one IBM chip we tested whether a programmed clock and its partner were entangled, how the joint state responded when advanced together, and how the partner’s reading varied with the clock tick. The measured overlap with the target state was 0.9014, above the 0.5 limit for separable states in this test. [Clock experiment and measurements](docs/AQ_PAGE_WOOTTERS_IBM_10_RESULTS_2026-08-09.md)

**June 2026 · A simple image reconstruction beat our learned one.** We used two orientations of a yin/yang symbol to test whether a decoder could recover the second frame. Sending a fixed change from the first frame produced a closer match than our learned transformation did. That simple comparison is the one a new recorder has to beat. [See the recovered frame](guide/recorder.md) · [Read the simulation results](guide/evidence.md#two-frame-simulation)

## From a file on the ground to an experiment in orbit

![Concept illustration of the longer-term goal, from light entering a telescope to an observation received on Earth.](guide/media/observatory.png)

| Stage | Discovery we’re pursuing | What we could test first |
| --- | --- | --- |
| **Ground software** | [Recover a telescope exposure](guide/recorder.md) | Interrupt a simulated downlink. Check every recovered pixel and measure how soon an astronomer could see a faint source. |
| **Ground software** | [Verify what arrived](guide/transfers.md) | Give a second team an encrypted file and a signed record. Test whether they can verify its contents and origin, then measure what an optional IBM receipt adds. |
| **Laboratory sensor** | [Recognize a photon event](guide/detector.md) | Shine a calibrated source on a cold sensor. Count genuine detections, missed photons and signals recorded in the dark. |
| **Proposed telescope instrument** | [Keep light coherent until measurement](guide/coherent-sensing.md) | Ask whether a memory helps distinguish a faint companion beside a star at the same photon budget as conventional optics. |
| **Longer-term space link** | [Communicate with entangled photons](guide/optical-link.md) | Begin with paired light signals on a bench. Count every attempt, including lost photons, before estimating how many messages a telescope could deliver per pass. |

The first experiment can start with a public, simulated Roman exposure. By the final stage, the case for flight depends on measured detector efficiency, memory lifetime and messages received over a realistic link. [Explore the recorder experiment](guide/recorder.md) · [Browse the evidence](guide/evidence.md) · [How each project reports back](guide/results.md) · [Original hardware research](https://github.com/IllI/relational-time-ibm-quantum/blob/48f113826e7b3511b2dbcb8a375bc9d632b6f04f/README.md)
