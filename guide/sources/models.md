# Learning from a stream

For the first comparison, fit a predictor on earlier visits and score it on the same held-out timestamps as a persistence baseline. A model trained on measured brightness has access to the information recorded in those numbers. Recovering the original light’s quantum state would require a different instrument.

## Sources and their role

- LinOSS models sequences with oscillators. D-LinOSS adds learned damping. Use the authors’ classical implementation as a benchmark and specify how it handles time gaps. [Oscillatory State-Space Models](https://arxiv.org/abs/2410.03943) · [Learning to Dissipate Energy in Oscillatory State-Space Models](https://arxiv.org/abs/2505.12171) · [Damped-LinOSS reference implementation](https://github.com/jaredbmit/damped-linoss)

- Specify the signal space, available shifts and how each shift acts on the data. Stability results concern perturbations under stated assumptions. [STABILITY OF ALGEBRAIC NEURAL NETWORKS TO SMALL PERTURBATIONS](https://alejandroparadamayorga.com/wp-content/uploads/2020/12/conf_paper.pdf) · [Algebraic Neural Networks: Stability to Deformations](https://arxiv.org/abs/2009.01433) · [Convolutional Filters and Neural Networks With Noncommutative Algebras](https://ieeexplore.ieee.org/abstract/document/10183724)

- Before reusing a learned filter on another sensor, test whether its proposed shifts or symmetries survive the change of instrument. [Fundamental Limits of Transferability and Equivariance in Algebraic Signal Models I: Finite Dimensions](https://arxiv.org/abs/2609.36106) · [Lie Algebra Canonicalization: Equivariant Neural Operators under arbitrary Lie Groups](https://proceedings.iclr.cc/paper_files/paper/2025/hash/056521a35eacd9d2127b66a7d3c499c5-Abstract-Conference.html)

- The quantum state-space machine preprint gives a channel-based model of input, memory and readout. Specify what memory survives between samples. [Quantum State-Space Machines: A Channel-Based Framework for Learning, Memory, and Quantum Advantage](https://doi.org/10.21203/rs.3.rs-8392476/v1) · [Quantum State-Space Machines: A Channel-Based Framework for Learning, Memory, and Quantum Advantage](https://sciety.org/articles/activity/10.21203/rs.3.rs-8392476/v1)

- Feedback-driven quantum reservoirs offer an architecture with an explicit measured feedback path. [Feedback-Driven Quantum Reservoir Computing for Time-Series Analysis](https://doi.org/10.1103%2FPRXQuantum.5.040325) · [Feedback-driven quantum reservoir computing · DOI](https://doi.org/10.1103/PRXQuantum.5.040325)

- A time-series review compares quantum learning pipelines. Use it to choose baseline tasks and cost accounting. [Quantum machine learning for time series: a review and case study of a unifying hybrid pipeline](https://link.springer.com/article/10.1140/epjqt/s40507-026-00610-y)

- The tensor-network to recurrent-network mapping motivates a classically contracted control. Record bond dimensions and truncation errors. [From tensor-network quantum states to tensorial recurrent neural networks · DOI](https://doi.org/10.1103/PhysRevResearch.5.L032001) · [From tensor-network quantum states to tensorial recurrent neural networks](https://journals.aps.org/prresearch/abstract/10.1103/PhysRevResearch.5.L032001)

- Quantum autoencoders target an ensemble of quantum states. A stored classical exposure needs a byte budget, decoder and error test. [Quantum autoencoders for efficient compression of quantum data](https://arxiv.org/abs/1612.02806) · [Quantum autoencoders for efficient compression of quantum data](https://iopscience.iop.org/article/10.1088/2058-9565/aa8072)

- The proposed quantum convolutional network and a processor experiment on quantum phases motivate local filters and pooling. Account for discarded modes when scoring a recorder. [Quantum Convolutional Neural Networks](https://arxiv.org/abs/1810.03787) · [Realizing quantum convolutional neural networks on a superconducting quantum processor to recognize quantum phases](https://www.nature.com/articles/s41467-022-31679-5)

- Vanishing-gradient studies motivate small trainable circuits and logging gradient dispersion as depth increases. [A Lie algebraic theory of barren plateaus for deep parameterized quantum circuits](https://www.nature.com/articles/s41467-024-49909-3) · [Characterizing barren plateaus in quantum ansätze with the adjoint representation](https://www.nature.com/articles/s41467-024-49910-w)

- Shallow measurement protocols estimate selected properties at a sampling cost. Define the observable before choosing the readout. [Demonstration of robust and efficient quantum property learning with shallow shadows](https://www.nature.com/articles/s41467-025-57349-w)

- Reservoir studies vary the oscillator, damping, feedback or measurement. Compare useful memory with a classical delayed-input predictor at the same horizon. [Quantum reservoir computing implementation on coherently coupled quantum oscillators](https://www.nature.com/articles/s41534-023-00734-4) · [Quantum reservoir computing induced by controllable damping](https://www.nature.com/articles/s41534-026-01229-8) · [Experimental memory control in continuous-variable optical quantum reservoir computing](https://www.nature.com/articles/s41566-026-01880-9) · [Predicting chaotic dynamics on NISQ hardware with quantum reservoir networks](https://www.nature.com/articles/s42005-026-02652-1)

[Back to the program](../stream.md) · [All source collections](README.md)
