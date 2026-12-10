"""Replay a released DREAMS white-light curve with a local Qiskit sampler."""

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

import qiskit
from numpy.random import default_rng
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.primitives import StatevectorSampler


def read_visit(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        timestamp, flux, uncertainty, visit = line.split()
        values = tuple(map(float, (timestamp, flux, uncertainty)))
        if not all(map(math.isfinite, values)) or values[2] <= 0:
            raise ValueError("Each sample needs finite values and a positive uncertainty.")
        if rows and (values[0] <= rows[-1][0] or visit != rows[-1][3]):
            raise ValueError("Supply one strictly time-ordered visit.")
        rows.append((*values, visit))
    return rows


def run(path, packet_count, shots, seed, output=None):
    rows = read_visit(path)
    if not 2 <= packet_count <= len(rows) or shots < 1:
        raise ValueError("Use 2 to the number of available rows for packets, and positive shots.")
    indices = [i * (len(rows) - 1) // (packet_count - 1) for i in range(packet_count)]
    # Fixed scale declared for the engineering test, independent of a transit fit.
    center, scale = 1.0, 0.02
    signal = [(rows[i][1] - center) / scale for i in indices]
    targets = [max(-1.0, min(x, 1.0)) for x in signal]
    phase = Parameter("phase")
    circuit = QuantumCircuit(2)
    circuit.h(0)
    circuit.cx(0, 1)
    circuit.x(1)
    circuit.rz(phase, 0)
    circuit.h([0, 1])
    circuit.measure_all()
    bindings = [[math.acos(x)] for x in targets]
    sampler = StatevectorSampler(seed=default_rng(seed))
    measured = sampler.run([(circuit, bindings)], shots=shots).result()[0].data.meas
    errors = []
    records = []
    for i, target in enumerate(targets):
        counts = measured.get_counts(i)
        even = counts.get("00", 0) + counts.get("11", 0)
        parity = 2 * even / shots - 1
        errors.append(parity - target)
        records.append((indices[i], *rows[indices[i]], shots, even, center + scale * parity))
    if output:
        with output.open("x", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(("row", "time_days", "flux", "uncertainty", "visit",
                             "shots", "even", "decoded_flux"))
            writer.writerows(records)
    return {
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "visit": rows[0][3], "available_rows": len(rows), "packets": packet_count,
        "shots_per_packet": shots, "total_shots": packet_count * shots,
        "seed": seed, "qiskit": qiskit.__version__, "backend": "StatevectorSampler",
        "flux_center": center, "flux_scale": scale,
        "clipped_packets": sum(x != y for x, y in zip(signal, targets)),
        "rms_parity_error": math.sqrt(mean(e * e for e in errors)),
        "rms_flux_error_against_input": math.sqrt(mean(
            (scale * (err + target - original)) ** 2
            for err, target, original in zip(errors, targets, signal)
        )),
        "expected_rms_parity_from_shots": math.sqrt(mean((1 - x*x) / shots for x in targets)),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lightcurve", type=Path)
    parser.add_argument("--packets", type=int, default=32)
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--output", type=Path, help="Write each decoded packet to a new CSV file.")
    args = parser.parse_args()
    print(json.dumps(run(args.lightcurve, args.packets, args.shots, args.seed, args.output), indent=2))
