# Reproduce the JWST packet replay

The test translates published brightnesses into qubit gate settings and estimates how much brightness information survives finite sampling. It uses an ideal local simulator. The reference result used Qiskit 2.4.1, 32 packets, 1,024 shots per packet and seed 19. Running it requires no cloud credentials.

1. Download and extract the ZIP from Espinoza et al.’s DREAMS **version 3** release. Within the extracted folder open `espinoza+2025/figure1/lightcurves/GPcelerite-white-light-Matern-quadratic-001/lc.dat`. The release also contains `priors.dat` and `posteriors.dat` for comparing a future transit fit. [Data and software](https://zenodo.org/records/16125662)
2. From the repository root, run the commands below. Replace the quoted path with the location of the extracted file. The optional CSV records original row index, time, visit, flux, published uncertainty, repeated shots, even outcomes and reconstructed flux.

```sh
python -m pip install "qiskit==2.4.1"
python guide/replay/replay.py "path/to/lc.dat" --output packets.csv
```

The input has 523 time-ordered rows. SHA-256 of the file is `241f1515f91854b6c9cdce11954fe18bb07bdbe5e457dbe7f9abfeb3d58c7666`. The script selects rows across the visit including the endpoints, using the integer part of i × 522 / 31 for i from 0 to 31. The release’s broadband curve has already undergone data reduction. Each selected row stands for one test packet.

For a smaller download, the authors also host the [single visit file on GitHub](https://raw.githubusercontent.com/nespinoza/TRAPPIST-1e-GTO-2025/main/espinoza%2B2025/figure1/lightcurves/GPcelerite-white-light-Matern-quadratic-001/lc.dat). Its bytes matched the SHA-256 fingerprint above when this guide was prepared.

## What the circuit measures

Let F be the released normalized flux. Set x = (F − 1) / 0.02, clip x to [−1, 1], and set θ = arccos(x). Prepare (|01⟩ + |10⟩)/√2. A Z rotation on one qubit changes the relative phase by θ up to sign. Measure both qubits in the X basis. The expected product of the two readings is cos(θ). With N shots, estimate that product as 2 × (equal bit pairs) / N − 1. Scale it by 0.02 and add 1 to recover brightness. The analytic variance of the product estimate is (1 − x²)/N for the clipped x. Timestamp and uncertainty remain classical side information.

| Metric | Reference run |
| --- | ---: |
| Total shots | 32,768 |
| Packets clipped | 0 |
| RMS error in the measured product | 0.028874 |
| Predicted RMS from finite shots | 0.030790 |
| RMS error in relative brightness | 0.00057748 |

The analytic computation gives a reference value for each input. This example measures encoding, batching and finite-shot readout. The next experiments score learning, storage and delivery separately. To move to IBM hardware, compile the same parameterized circuit for one backend, submit the angle array with one setting per sample, retain the published order and record backend, layout, calibration, counts and failures. Compare with both the analytic answer and this finite-shot control. [IBM primitive inputs and outputs](https://quantum.cloud.ibm.com/docs/en/guides/primitive-input-output)

[Replay and learning program](../stream.md) · [Program overview](../../README.md)
