# Long Distance Charges May Apply

**Start with a transfer someone else can verify.** Imagine two teams exchanging one telescope exposure. The receiver can check who signed for it, which bytes arrived and which observation they came from. Our first proposed service adds a signed receipt for a quantum processor measurement. The same file and receipt can travel through every later experiment. **[Explore trusted transfers and quantum receipts →](guide/transfers.md)**

## Recent measurements

**December 2026 · We replayed a real transit through a simulated circuit.** Thirty-two published JWST brightness readings trace TRAPPIST-1e crossing its star. We changed a gate angle for each reading and recovered the light curve with a typical error, measured as root-mean-square, of 577 parts per million. The plot lets you compare each decoded point with the original. [See the light curve and reproduce the replay](guide/stream.md)

**November 2026 · We read a message from a pair of qubit measurements.** At one chosen tick of a programmed clock, the joint decoder recovered the bit in about 85% of individual shots across four test groups. A separate test detected entanglement. [Clock-message findings and evidence](guide/evidence.md#november-clock-message)

**September 2026 · We measured what happens while a chip waits.** In a test with 20 qubits, every one finished closer to its lowest-energy state than it began. That finding also held in the uncorrected readings. This gives us a practical question for a future memory: how much usable information survives the delay the instrument actually needs? [Experiment, controls and results](docs/AQ_PAGE_WOOTTERS_IBM_21B_RESULTS_2026-09-01.md)

**August 2026 · We checked three clock properties on the same preparation.** On one IBM chip we tested whether a programmed clock and its partner were entangled, how the joint state responded when advanced together, and how the partner’s reading varied with the clock tick. The measured overlap with the target state was 0.9014, above the 0.5 limit for separable states in this test. [Clock experiment and measurements](docs/AQ_PAGE_WOOTTERS_IBM_10_RESULTS_2026-08-09.md)

**June 2026 · Two frames gave us a reconstruction benchmark.** On a TPU, sending a fixed change from the first yin/yang image recovered the second at 23.27 dB. Our learned transformation scored 20.87 dB on the same scale. We can carry that comparison into a telescope exposure, where the quantities astronomers care about are a star’s brightness and the timing of an event. [See the recovered frame](guide/recorder.md) · [TPU experiment](guide/evidence.md#two-frame-simulation)

**TRC and IBM · Learning which interference to measure.** A damped oscillator model followed the order of events in noisy simulated histories. Comparisons between models helped the team design IBM tests of which clock signatures survived decoherence. A separate simulation used learned residuals to sharpen an estimate of shared loss. [See the experiments and comparison scores](guide/evidence.md#learning-from-noise-and-interference)

## Meet the models

A classical oscillator remembers a trace of earlier brightness readings. A quantum state-space machine carries a register through a sequence. An attention model chooses which question to ask of that register. The field guide shows where these layers could work together and where the data becomes a classical record. **[Explore the model field guide →](guide/models.md)** · [History states and 3D quantum memory](guide/memory.md)

## From a file on the ground to a telescope in deep space

![Four stages of a proposed space telescope mission. A telescope senses a planet crossing its star, a quantum memory stores the signal, an onboard processor extracts a pattern, and an optical link carries the result to Earth.](guide/media/observatory.png)

| Stage | Program | First measurement or deliverable |
| --- | --- | --- |
| Ground service | [Trusted transfers and quantum receipts](guide/transfers.md) | Verify a signed transfer on a second machine. Measure what adding an IBM job costs. |
| Ground experiment | [Learn from a stream of starlight](guide/stream.md) | Replay a published transit. Compare a learned prediction with a simple baseline on a separate visit. |
| Ground recorder | [Compress and recover an exposure](guide/recorder.md) | Resume an interrupted transfer. Count the bytes, check every required pixel and measure time to first science result. |
| Laboratory sensor | [Recognize a photon event](guide/detector.md) | Calibrate a cold sensor with known illumination. Measure the probability of detecting an incoming photon. |
| Proposed instrument | [Keep light coherent until measurement](guide/coherent-sensing.md) | Test whether an optical memory improves detection of a faint companion for the same incident photons. |
| Longer-term space link | [Bring observations home with light](guide/optical-link.md) | Compare useful messages delivered over a whole contact, including pair preparation, transmission and ground reception. |

In the long-range design a quantum sensor on a spacecraft would feed selected optical modes to an onboard processor. It could measure a science feature locally and send compressed bytes by laser. A second arm would encode a selected quantum output in light and use a shared-entanglement protocol with a ground station. Both arms can begin today with the same public observations, agreed science target and signed records. [How a link would work](guide/optical-link.md) · [Research sources by subject](guide/sources/README.md) · [How programs report back](guide/results.md) · [Original IBM hardware research](https://github.com/IllI/relational-time-ibm-quantum/blob/48f113826e7b3511b2dbcb8a375bc9d632b6f04f/README.md)
