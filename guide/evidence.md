# Evidence and further reading

The chapters describe a proposed program. Here are the sources behind its premises, the results already available, and the assumptions behind the illustrations.

## Hardware and simulation

The host project studied programmed clock states on superconducting hardware. Its public IBM-10 archive contains the test definition, counts, analysis and provenance. The archived fidelity estimate is approximately 0.9014 for that preparation. A separate November clock-message run on IBM Marrakesh gave 84.78–85.78% joint single-shot accuracy at the designated clock tick across four block/family combinations. Its independent entanglement-witness criterion passed. The test of equivalence between local readouts remained unresolved. The November numbers are an author-reported aggregate from a separate local archive. IBM-10 is independently inspectable here. [IBM-10 preregistration](../results/hardware/ibm10/ibm10_prereg.json) · [IBM-10 result](../results/hardware/ibm10/ibm10_results.json) · [Companion channel research](https://github.com/IllI/twisted-spin-ptm)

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

[How results are reported](results.md) · [Program overview](../README.md)
