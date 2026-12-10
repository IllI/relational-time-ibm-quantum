# Evidence and further reading

The chapters describe a proposed program. Here are the sources behind its premises, the results already available, and the assumptions behind the illustrations.

## Hardware and simulation

The host project studied programmed clock states on superconducting hardware. Its public IBM-10 archive contains the test definition, counts, analysis and provenance. The archived fidelity estimate is approximately 0.9014 for that preparation. [IBM-10 preregistration](../results/hardware/ibm10/ibm10_prereg.json) · [IBM-10 result](../results/hardware/ibm10/ibm10_results.json) · [Companion channel research](https://github.com/IllI/twisted-spin-ptm)

## November clock message

A separate November clock-message run on IBM Marrakesh gave 84.78–85.78% joint single-shot accuracy at the designated clock tick across four block/family combinations. Its independent entanglement-witness criterion passed. The run used 606,208 shots on IBM Marrakesh. The tested performance figure applies to the joint readout. The author-held aggregate records the separate local-equivalence criterion as inconclusive. Its SHA-256 fingerprint is `cdc08515b4330c4a884d1df974219615015333b6ce9157c3a8bc33530a7fd7bf`. [How clock-conditioned readout works](memory.md)

## Two-frame simulation

Our Google TPU study used a 32 × 32 two-frame symbol with a known target. In the archived zero-added-noise run, depth 3, seed 11, latent dimension 16, the derived second-frame peak signal-to-noise ratio (PSNR) was 24.83 dB for the paired reference method, 23.27 dB for static delta and 20.87 dB for the learned generator. PSNR compares reconstructed and target pixel values. The fixture says nothing by itself about the number of bits needed to preserve faint stars in a telescope exposure. The published panel is the original static-delta comparison from that run. [Open comparison image](media/two-frame-result.png) · [Proposed recorder test](recorder.md)

## Phase-pair calculation

The optical-link chart is a calculation for ideal readout. Each rail acquires a zero-mean Gaussian phase error with standard deviation one radian. If their correlation is ρ, the variance of their difference is 2(1 − ρ) and the variance of their sum is 2(1 + ρ). For an encoded phase bit the ideal decoder succeeds with mean probability (1 + exp(−variance/2))/2. Routing losses reduce the number of readable pairs. The chart does not include those losses. With ρ = 0.8, a difference-encoded pair gives 0.909 correct per survivor, versus 0.684 for uncorrelated rails. A relative survival fraction below 0.752 removes that illustrative advantage. Real estimates require matched phase and survival records. [Explore the experiment](optical-link.md) · [Laboratory replay of a satellite loss profile](https://arxiv.org/abs/2502.03556)

## Three instrument papers to read together

| Study | What it supports | Open instrument measurement |
| --- | --- | --- |
| Fink et al., *Physical Review Applied* (2024) | Sensor architecture and predicted sensitivity to single terahertz photons and small energy deposits. [Paper](https://journals.aps.org/prapplied/abstract/10.1103/PhysRevApplied.22.054009) | Efficiency and energy response in the selected observing band |
| Magoon et al., arXiv:2601.16261 (2026) | Simultaneous charge and quasiparticle readout on aluminum prototype devices. [Paper](https://arxiv.org/abs/2601.16261) | Photon calibration under known illumination and backgrounds |
| Zhou et al., *Nature Photonics* (2026) | Classical signal coherence over a 1-km fibre link between superconducting circuits in two dilution refrigerators. [Paper](https://www.nature.com/articles/s41566-026-01866-7) | Quantum-state fidelity, loss and noise for the intended instrument interface |

**Astronomy and optical links.** Roman's mission figures set the storage scale. Public detector simulations enable a ground replay. Distributed telescope and coherent imaging proposals explain why access to optical modes before detection could change a measurement. [NASA Roman](https://science.nasa.gov/blogs/roman/2026/09/25/nasas-roman-team-confirms-ground-stations-receiving-data/) · [STScI fixtures](https://spacetelescope.github.io/roman_notebooks/markdown/simulated-data.html) · [Quantum-assisted telescope arrays](https://arxiv.org/abs/1809.03396) · [Coherent optical imaging](https://arxiv.org/abs/2509.09465)

**Folding, lattices and security.** Contact maps motivate a routing candidate. Theoretical lattice algorithms help frame the question of what an observer can infer from structure. The transfer design uses published standards for signatures and encrypted messages. An experimental receipt is evidence supplied by its issuer. [Folding model](https://arxiv.org/abs/1908.02163) · [Anthropic lattice papers](https://github.com/anthropics/formal-math/tree/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers) · [ML-DSA for signed objects](https://www.rfc-editor.org/rfc/rfc9964.html) · [ML-KEM for encrypted messages](https://www.rfc-editor.org/rfc/rfc9936.html)

## Learning from noise and interference

In the TRC image experiments, the model also worked with folded **complex coefficients**. These are pairs of numbers that preserve both strength and phase information about a pattern. For a single yin/yang frame, the recorded cosine similarities to the target were 0.9922 for coefficient magnitudes, 0.9906 for real components and 0.9847 for imaginary components. An earlier zero-added-noise TPU run improved reconstructed image quality from 23.18 to 26.36 dB when the encoder retained four residual coefficients instead of two. One experiment scores learned phase-sensitive features and the other scores a reconstructed image. The archived reports are `PROGRAM_AQ_YINYANG_FINDINGS_2026-06-03.md` (SHA-256 `4935c8e32f5f776e856b8295d9b6eb623be696a8dcf8af12eab6eee13ab92525`) and `PROGRAM_AQ_FFT7_REMOTE_ANALYSIS_2026-06-02.md` (SHA-256 `6ca7fb70fce4b479bf01fbfdf5e135e356b291cc7b0f9716db1706b71267bfe6`). [Two-frame comparison](#two-frame-simulation) · [Recorder design](recorder.md)

During the Google TPU Research Cloud grant, an event-damped version of D-LinOSS used a short history of changes in a simulated system to align its trajectory with a reference clock. Fixing the learned operator before scoring made it possible to test the contribution of the history itself. The reported path-level gain persisted across the tested noise levels. On IBM, the follow-on experiments varied distinguishability and decoherence and measured which interference signatures survived. The hardware archive identifies the contributing model comparisons, the physical decoders and the witness measurements. [TPU history experiment](../docs/history/AQ_PAGE_WOOTTERS_DLINOSS_0_RESULTS_2026-06-15.md) · [Lineage from TPU experiments to IBM measurements](../docs/AQ_PAGE_WOOTTERS_IBM_4_RESULTS_2026-08-07.md) · [Decoder used for IBM-18](../docs/AQ_PAGE_WOOTTERS_IBM_18_RESULTS_2026-08-19.md)

A separate author-held synthetic Bell-pair pilot tested a concrete correction task. A physics-based filter first estimated the shared loss of two qubits. D-LinOSS learned a correction to that estimate from residuals in the measured trajectories. On held-out block B at 512 simulated shots, mean absolute error in the dimensionless loss coefficient was **0.0241** for D-LinOSS, **0.0279** for ridge and **0.0419** for the direct physical fit. At 128 shots in block A, the respective values were 0.0340, 0.0319 and 0.0334. This gives a worked example of correcting an *estimate* under noise, and a reason to report each noise and shot regime separately. The source report is `AQ_DLINOSS_SHARED_LOSS_V1.md`, SHA-256 `caba97ea29cae828d6bde8d2aa3bc1d69cbf9553f3367c2099e791f8e80e4bae`. [How to test logical-state recovery](memory.md)

## JWST learning controls

The author-held D-LinOSS audit reports recovery scores of 0.9828 for an exposed WASP-39b injection, 0.9999 for a paired-copy Program 1331 injection and 0.0118 for the observable-only Program 1331 control. These controls locate where the model had access to information about the injected signal. The archive selects linear and smooth models for the astrophysical comparison. A separate DREAMS-style analysis on already extracted visit-level transit depths reproduced the direction of the published contamination result. The full extraction from detector integrations is a distinct reproducibility milestone. Source summary `README_TRAPPIST1E_DLINOSS.md`, SHA-256 `e37bc1e5fd1b65d46d6cf4f32f1f588cd29ec0470c6a10e80e761d89f04f7100`. [Published TRAPPIST-1e study](https://doi.org/10.3847/2041-8213/adf42e) · [Ground replay and holdout design](stream.md)

[Sources by program](sources/README.md) · [Model field guide](models.md) · [How results are reported](results.md) · [Program overview](../README.md)
