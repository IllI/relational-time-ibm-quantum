# A transmon as a detector

Imagine a telescope reporting one event: “Something deposited energy here at this time.” Before astronomers can use that record, they need to know what the sensor responds to, how often it misses a photon and how often it responds in the dark. **Can a superconducting sensor produce a reliable event record in a chosen observing band?**

```mermaid
flowchart TD
    A["Energy deposited in the cold sensor"] --> B["Paired electrons can break apart"]
    B --> C["Mobile excitations can cross a tiny junction"]
    C --> D["The circuit's electrical response changes"]
    D --> E["Readout records the change"]
    E --> F["Calibration: what energy and uncertainty fit this event?"]
```

A *transmon* is a superconducting electrical circuit whose energy states can be controlled and read out. One proposed sensor, called **SQUAT**, uses changes in the circuit caused by mobile excitations called quasiparticles. Fink and colleagues proposed the design and predicted sensitivity to individual terahertz photons and very small energy deposits from vibrations. Magoon and colleagues built first-generation devices and simultaneously observed charge and quasiparticle signals. These are different milestones. The next measurement is the probability of detecting a calibrated photon in the intended observing band. [Sensor design and predictions](https://journals.aps.org/prapplied/abstract/10.1103/PhysRevApplied.22.054009) · [Prototype measurements](https://arxiv.org/abs/2601.16261)

**First experiment.** Choose one band and illuminate a ground prototype with a calibrated source. Interleave dark exposures. Compare it with a conventional detector under the same illumination, background and integration time. Measure event efficiency, false counts, time after each event when another could be missed, and the spread of energy estimates. Record refrigeration and readout requirements alongside those statistics.

**Report back.** Deliver a calibration curve and a small table of event times, energy estimates, uncertainty and instrument flags. The recorder program can test the table immediately. A detector repo earns its own research directive when a lab, operating band, reference detector and calibration dataset have been identified.

[Sensor research and flight cooling](sources/detectors.md) · [Previous · Recover an exposure](recorder.md) · **[Next · Preserve light for measurement](coherent-sensing.md)** · [Program overview](../README.md)
