# Architecture and quantum memory references

## Quantum sequence models

| Source | Contribution to the design |
| --- | --- |
| [QSSM preprint and DOI](https://doi.org/10.21203/rs.3.rs-8392476/v1) · [Manuscript](https://assets-eu.researchsquare.com/files/rs-8392476/v1_covered_a6561ad3-f03e-454d-a2c1-6312e1054b22.pdf) · [Version record](https://sciety.org/articles/activity/10.21203/rs.3.rs-8392476/v1) | An input-conditioned channel updates a quantum state. Specify the readout as carefully as the update. For two initial states the same channel contracts or preserves trace distance. Gradient stability for a trained controller is a separate measurement. |
| [QLAM preprint](https://arxiv.org/abs/2605.13833) · [Version 1 full text](https://arxiv.org/html/2605.13833v1) | A query-dependent observable reads a sequence encoded by parameterized updates. Compare the adaptive observable with fixed Pauli measurements at the same total shots. |
| [Measurements of quantum channels](https://pmc.ncbi.nlm.nih.gov/articles/PMC7209144/) | Burniston et al. derive conditions for physically realizable measurements of channels. This is mathematical background for specifying instruments and measurement outcomes. |
| [Overcoming the coherence time barrier](https://doi.org/10.1038/s41467-024-51162-7) · [Publication record](https://pubmed.ncbi.nlm.nih.gov/39214990/) | Feedback and measurement give a hybrid route to temporal processing. Mark every boundary at which information becomes a classical record. |
| [Hybrid reservoirs for temporal quantum inputs](https://arxiv.org/abs/2606.21327) · [Jaynes–Cummings reservoirs](https://doi.org/10.1103/ffd3-ytbt) · [Controllable damping](https://www.nature.com/articles/s41534-026-01229-8) | Reservoir dynamics, input copies and readout design determine which temporal or nonlinear properties can be estimated. Use known sequences to measure that capacity. |
| [D-LinOSS](https://arxiv.org/abs/2505.12171) · [TRC experimental record](../../docs/history/AQ_PAGE_WOOTTERS_DLINOSS_0_RESULTS_2026-06-15.md) | Learned damping describes a classical hidden state. The TRC work tests a related implementation on controlled histories. |
| [Transmon sensor design](https://doi.org/10.1103/PhysRevApplied.22.054009) · [Superconducting qubit to optical photon](https://www.nature.com/articles/s41586-020-3038-6) | Sensor readout and coherent conversion are distinct interfaces in the proposed network. Name the direction and the observable in every experiment. |

## Physical storage

- Balasubramanian, Davydova and Lin give a specific code family and thermal model for passive protection in three spatial dimensions. A later study distinguishes thermal stability without perturbations from perturbative stability at zero temperature. [3D construction](https://arxiv.org/abs/2605.10943) · [Perturbative stability](https://arxiv.org/abs/2611.21749)
- Construction matters. There are separate lifetime and thermalization results for Haah’s cubic code and other code families, with their own size and temperature regimes. Choose one family before specifying a simulation or interpreting a scaling curve. [Cubic-code study](https://doi.org/10.1103/PhysRevLett.111.200501) · [Rapid thermalization result](https://arxiv.org/abs/2609.39959) · [Code-parameter and lifetime bounds](https://arxiv.org/abs/2612.02133)

[Model field guide](../models.md) · [History and memory](../memory.md) · [Source index](README.md)
