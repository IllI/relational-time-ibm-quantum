# How findings report back

A program becomes an independent repository when it has a specific question, an owner role, a comparison method and a small example another team can reproduce. This guide remains the common index. A result that favors the simpler instrument or algorithm belongs here too.

```mermaid
flowchart LR
    A["Agree on the question and comparison"] --> B["Freeze inputs and scoring"]
    B --> C["Run on held-out cases"]
    C --> D["Release data, code and uncertainties"]
    D --> E["Update the guide with the decision"]
```

| Program | Proposed lead | First reproducible result |
| --- | --- | --- |
| [Trusted transfers](transfers.md) | Security and API engineers | Encrypted file, signed records and independent verification |
| [Streaming observation experiment](stream.md) | Astronomer and time-series team | Public visit, packet-to-circuit replay and a locked science comparison |
| [Onboard recorder](recorder.md) | Telescope software and ground-data team | Exact recovery and early science delivery across an interrupted contact |
| [Transmon detector](detector.md) | Detector physicist and calibration lab | Event table with measured dark counts, efficiency and energy response |
| [Coherent instrument](coherent-sensing.md) | Instrument scientist and cryogenics team | A sensitivity comparison including interface loss and memory decay |
| [Optical link](optical-link.md) | Quantum networking and optics team | Paired phase/loss replay with an equal-resource baseline |

The [model field guide](models.md), [history and memory explainer](memory.md) and [source collections](sources/README.md) serve every team. Each program carries its own source collection, data version and independent validation fixture when it moves into a new repository.

## What a result should contain

1. **Question and status.** What did you test? Identify theory, simulation, chip experiment, optical bench or flight measurement.
2. **Inputs and controls.** Give the dataset or preparation, baseline, independent trial unit, calibration, and conditions frozen before seeing the test results.
3. **Outcome and cost.** Report the metric and its uncertainty with the relevant denominator: all incident photons, launched trials, complete passes or original bytes. Include overhead, availability and the fraction of observations delivered.
4. **Handoff.** Link a dated release, code revision, small shareable fixture and expected output. State which program can consume it, what the next test can establish and what decision the evidence supports.

For example, the public IBM-10 run in the host repository offers a preregistration, counts and scored result for a programmed clock experiment. Its files show the kind of trail that future telescope work can publish. [IBM-10 archive](../results/hardware/ibm10/) · [Evidence and reading guide](evidence.md) · [Program overview](../README.md)
