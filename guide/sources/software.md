# Software for the ground experiment

The runnable example binds multiple values to one parameterized circuit. IBM specifies the shapes of the parameter arrays and the corresponding results. [Primitive inputs and outputs](https://quantum.cloud.ibm.com/docs/en/guides/primitive-input-output) · [Local replay code](../replay/replay.py)

## Sources and their role

- JAX references cover compilation, caching, installation and accelerator performance. Time warm-up and repeated runs separately. [Just-in-time compilation — JAX documentation](https://docs.jax.dev/en/latest/201/jit.html) · [Persistent compilation cache — JAX documentation](https://docs.jax.dev/en/latest/501/compilation-cache.html) · [GPU performance tips — JAX documentation](https://docs.jax.dev/en/latest/gpu_performance_tips.html) · [Installation — JAX documentation](https://docs.jax.dev/en/latest/installation.html) · [Quickstart: How to think in JAX — JAX documentation](https://docs.jax.dev/en/latest/quickstart.html)

- TensorNetwork and quimb implement contractions and optimization. Log precision, representation and maximum bond dimension. [Google TensorNetwork library](https://github.com/google/TensorNetwork) · [TensorNetwork repository alias](https://github.com/google/tensornetwork) · [quimb 1.16.1.dev31+g289fe3d1e documentation](https://quimb.readthedocs.io/en/main/) · [4. Optimization - quimb 1.16.1.dev31+g289fe3d1e documentation](https://quimb.readthedocs.io/en/main/tensor/tensor-optimization.html)

- IBM calibration and dynamic-circuit guides describe hardware-specific operations and in-circuit control. Check backend support before running on a chip. [Specially calibrated instructions | IBM Quantum Documentation](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/custom-calibration) · [Execute dynamic circuits | IBM Quantum Documentation](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/execute-dynamic-circuits)

[Back to the program](../stream.md) · [All source collections](README.md)
