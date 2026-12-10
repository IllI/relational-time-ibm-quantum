# Onboard storage and science return

A brief brightening in a crowded field can matter more to an astronomer tonight than a full image delivered tomorrow. The full image still matters: a future observer may ask a question the first analysis overlooked. **Can we deliver an early finding and still reconstruct every required detector reading?**

```mermaid
flowchart TD
    A["One detector exposure"] --> B["Onboard recorder"]
    B --> C["Small alert and selected image regions"]
    B --> D["Complete exposure in numbered pieces"]
    C --> E["First ground contact: investigate the alert"]
    D --> F["Later contacts: resume missing pieces"]
    F --> G["Ground decoder checks pixels and instrument flags"]
```

**Where we can start.** In our TPU simulation, two frames of a rotating yin/yang symbol made a small, repeatable test. The figure shows the second target frame, its reconstruction and pixel error in the static-difference experiment. The simple method scored 23.27 dB on that frame, compared with 20.87 dB for the learned operator. Higher values indicate smaller reconstruction errors when measured on the same image scale. This is a two-frame result. Astronomical exposures need their own test. [Experiment details](evidence.md#two-frame-simulation)

![Actual TPU output, left to right: 32-by-32 target symbol, reconstructed symbol and pixel error for the static-difference method.](media/two-frame-result.png)

**First experiment.** Take one detector’s worth of a simulated Roman exposure, keep the instrument flags and metadata, and replay a missed ground contact. Compare a standard lossless compressor, a simple difference encoder and our candidate. Count the reference image, model and residual bytes needed by the ground decoder. Keep an exact-recovery path for the full exposure. For an early catalog, check the recovered brightnesses and the faint stars it missed against known sources. Hold out whole pointings when comparing methods. [Roman simulation products](https://spacetelescope.github.io/roman_notebooks/markdown/simulated-data.html) · [CCSDS lossless coding standard](https://ccsds.org/publications/allpubs/entry/3215/)

**Report back.** Deliver a replayable exposure, a ground decoder and a figure of stored bytes over time. Report the peak storage demand, time to first useful result, time to complete delivery and science errors. The proposed `telescope-telemetry-bench` repo can stand alone once another team can reproduce the round trip and its baseline.

[Verify the delivered file](transfers.md) · [See the detector that could supply event records](detector.md) · [Program overview](../README.md)
