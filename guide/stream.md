# Can a small circuit follow a dip in starlight?

When TRAPPIST-1e passes in front of its star, the telescope records a drop in brightness. Each row in the published light curve tells us when JWST looked, how bright the star appeared and how uncertain the reading was. We can replay those rows on Earth today. A future onboard learner would have to earn its place by preserving a measurement astronomers care about while using fewer resources.

![A line joins 32 measured brightnesses through a transit. Crosses show the same samples recovered from simulated qubit measurements.](media/trappist-replay.png)

**Ground result · December 2026.** We replayed 32 samples spanning visit 001 from Espinoza et al.’s public TRAPPIST-1e release. For each brightness we prepared the same pair of simulated qubits, changed a gate angle and read the pair 1,024 times. The root-mean-square difference between the input and decoded brightness was **577 parts per million** in relative flux. The ideal shot-noise prediction was **616 parts per million** on this scale. All 32 inputs fit the declared encoding range. This measures the cost of reading a known value back from a circuit. The transit was already in the published data. [Paper](https://doi.org/10.3847/2041-8213/adf42e) · [Frozen data release](https://zenodo.org/records/16125662) · [Reproduce the result](replay/README.md)

## From a row to a gate setting

```mermaid
flowchart TD
    A["An archived time, brightness and uncertainty"] --> B["Keep time and uncertainty in the packet header"]
    A --> C["Convert brightness to a gate angle"]
    C --> D["One setting per packet, many shots per setting"]
    D --> E["Count how often the two output bits agree"]
    E --> F["Recover brightness and compare with the original"]
    B --> F
```

A *shot* is one fresh preparation and measurement. A time index chooses the angle for a group of shots. A cloud job can take many such angles together. Each group starts afresh. To test memory later, either store a previous estimate in the classical controller or put a short sequence of inputs into **one** circuit before measuring the memory qubits. Log which method was used, actual elapsed time between samples, gaps, circuit depth, calibration and hardware queue time. Replaying archived rows emulates the observation order. JWST’s original onboard packet boundaries and network delays require separate telemetry records. [IBM inputs and outputs](https://quantum.cloud.ibm.com/docs/en/guides/primitive-input-output) · [Software references](sources/software.md)

## What would count as learning?

| Experiment | What the model sees | How to decide |
| --- | --- | --- |
| Reproduce the astronomy reference | All released timestamps, brightnesses and uncertainties for one visit, using the authors’ transit and baseline assumptions | Fit the transit midpoint and compare it with the released posterior and uncertainty. Repeat by wavelength before making a statement about a spectrum. |
| Forecast a new observation | Earlier measured samples, real time gaps and instrument flags. The target is the next measured brightness. | Use visits 001 and 002 for training, 003 for selecting settings, and 104 as a locked test. Compare with the last measured value, a smooth classical predictor and a model using elapsed time. Publish error weighted by measurement uncertainty, residuals through transit, gaps and uncertainty by visit. |
| Test a quantum memory model | Identical inputs and split, with a fixed shot and circuit-depth budget | Compare a classical damped oscillator, its tensor-network simulation where applicable, and a small quantum reservoir. Remove feedback or damping in controls. Record prediction quality, time, shots and bytes. |
| Test compression and delivery | The same packets and metadata at several byte budgets | Fit the reference transit to the reconstructed curve. Count indices, parameters, residuals and receipt overhead. Compare transit timing and depth shifts with their fitted uncertainty. Verify the full exposure separately on the exact-recovery path. |

Freeze transforms on training visits. Keep published posteriors, transit labels and future samples out of predictor inputs. Use the published transit as a scoring reference after prediction. With one locked visit, report performance for that visit. A population-level claim needs more independent visits. [DREAMS analysis and release](https://zenodo.org/records/16125662) · [Model literature](sources/models.md)

**What earlier work contributes.** Our JWST audit supplies controlled injections, an observable-only test and classical comparison models. A separate analysis on extracted visit spectra reproduced the direction of the published contamination result. For the new program we can score the same sequence three ways: measured brightness after transport, a held-out forecast, and the astronomer’s fitted transit parameters. [Control results and provenance](evidence.md#jwst-learning-controls) · [Meet the models](models.md)

**How the algebra helps.** Define a shift as moving a brightness sequence back one sample and masking a gap. Applying the shift twice should agree with two successive one-step shifts under the same boundary rule. This is a small algebraic identity that can be checked before learning a filter. A damped state-space model supplies a different operation, a memory update whose decay depends on elapsed time. For a quantum memory the update is a physical channel acting on the previous state, and the measurement returns samples. The models can share inputs and scoring even when their internal states use different mathematics. The DIII-D material supplies examples of validating a learned observer against a known solver. [Algebra and reservoirs](sources/models.md) · [DIII-D and plasma methods](sources/plasma.md) · [Formal checks and Lean](sources/verification.md)

[Previous · Trusted transfers](transfers.md) · **[Next · Compress and recover an exposure](recorder.md)** · [Program overview](../README.md)
