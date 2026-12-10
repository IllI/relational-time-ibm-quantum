# Coherent sensing and memory

A faint companion beside a bright star can be hard to distinguish in an image. Before detection, the incoming light also has a spatial pattern and relative phase. **Would a different measurement on that light make the companion easier to detect for the same number of photons entering the telescope?**

```mermaid
flowchart TD
    S["Same faint source, background and observing time"] --> A["Record an image"]
    S --> B["Sort light into optical modes"]
    S --> C["Proposed: write selected modes into a memory"]
    A --> T["Estimate whether a companion is present"]
    B --> T
    C --> D["Control the stored state and measure it"]
    D --> T
    T --> E["Compare detections at the same false-alarm rate"]
```

A *coherent memory* must preserve the relationship between parts of a wave until the experiment measures them. A detector that absorbs light and records its energy has a different job. Mokeev and colleagues proposed processing selected optical amplitudes in qubits for imaging unresolved sources. Their predictions motivate a comparison on a laboratory source. [Theoretical imaging study](https://arxiv.org/abs/2509.09465)

**What a physical interface has shown.** Zhou and colleagues transferred a microwave signal between superconducting circuits in two refrigerators using transducers and one kilometre of telecom fibre. The experiment measured preservation of **classical signal coherence**. For a claim about a transferred quantum state, the next test needs input states, a declared loss rule and a benchmark that excludes measuring the input and preparing a new output. A separate rare-earth experiment demonstrated memory-assisted microwave-to-optical readout at storage times of 460 and 620 microseconds. Its material, direction of conversion and noise matter when designing an optical-input instrument. [One-kilometre photonic link](https://www.nature.com/articles/s41566-026-01866-7) · [Memory-assisted transduction](https://arxiv.org/abs/2605.01239)

**First experiment.** Compare direct imaging, conventional optical mode sorting and a model of coherent processing on the same simulated star and companion. Then insert measured write efficiency, noise, bandwidth and storage decay. Charge every lost photon against the original input. An instrument that completes the measurement locally can send a small estimate and its uncertainty to Earth. Waiting for a command from Earth after announcing successful storage would instead require about ten seconds of memory for a round trip at an illustrative 1.5 million km, before electronics.

**Report back.** Publish sensitivity at fixed false-alarm rate, useful measurements per observing hour and the memory lifetime and power needed. A coherent-instrument repo can begin when the team has chosen one observable, wavelength and physical interface with a realistic calibration plan. A future flight proposal must show which operation requires a programmable processor and whether simpler optics achieve the same science return.

[Optical interfaces and memory references](sources/interfaces.md) · [History states and 3D memory](memory.md) · [Previous · Calibrate a photon detector](detector.md) · **[Next · Explore an entangled-photon link](optical-link.md)** · [Program overview](../README.md)
