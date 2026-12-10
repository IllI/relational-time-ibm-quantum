# An optical link across space

A light wave has a rhythm. Its *phase* tells you where it is in that cycle. If two signals shift together, the difference between their phases can stay steady. **Can a transmitter choose pairs that preserve more readable messages over an entire pass?**

![Calculated decoding probabilities as phase errors move from opposing through independent to shared. The difference encoding improves with positive correlation and the sum encoding improves with negative correlation.](media/phase-pairs.png)

*Model prediction.* The chart assumes Gaussian phase errors with a one-radian spread on each channel and an ideal decoder. At correlation 0.8 the difference encoding gives about 91% correct per surviving pair. Independent errors give about 68%. A preference for a pairing only pays off if enough photons survive routing. Real passes require paired phase and loss measurements. [Calculation and assumptions](evidence.md#phase-pair-calculation)

**Where folding enters.** A lattice model of protein folding describes which positions along a chain become neighbors. Borrow that contact map to select *signal modes*: distinguishable ways light can travel, such as an early or late pulse. Match each candidate against adjacent pairs and ordinary mathematical matching. The lattice-cryptography papers explore the recoverability of structure in different mathematical settings. The optical comparison tests resilience to noise. The transfer service obtains its security guarantees from its encryption and signature standards. [Folding research](https://arxiv.org/abs/1908.02163) · [Anthropic’s four lattice papers](https://github.com/anthropics/formal-math/tree/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers)

**First experiment.** Blind the decoder to the test label. On a simulator and then IBM, apply shared, independent and opposing phase shifts. Test whether switching the direction of the disturbance reverses which encoding works better. The IBM chip can reproduce this logical operation. An optical bench must measure the carriers, interference and losses. Replay complete passes, including missing detections. Test the fixed decoder before comparing a learned decoder with the same inputs. If a teleportation arm is used, include its preshared pairs and classical correction messages in the budget. [Earlier IBM hardware program](evidence.md#hardware-and-simulation) · [Optical uplink emulation](https://arxiv.org/abs/2502.03556)

**Report back.** Return correct messages per pass, useful bits per second, lost signals, resource costs and uncertainty across held-out passes. Measure entanglement on separate preparations. Split out a link repo when a second team can replay its baseline and the optical team has a feasible way to collect synchronized phase and loss records.

## The longer-term ambition

Imagine a telescope holding one member of an entangled pair while a receiving station holds the other. In a teleportation experiment the telescope would combine its share with a prepared input and send its measurement outcomes over an ordinary communications channel. The station could then use those outcomes to recover the input state. The receiver must wait for that message. Ground-to-satellite teleportation has a published precedent. Our proposed return link adds different requirements, including preparing the shared pairs, storing them through the delay and checking the state that arrives. [Ground-to-satellite experiment](https://arxiv.org/abs/1707.00934) · [Teleportation protocol](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information/entanglement-in-action/quantum-teleportation)

A flight proposal would need to identify an astronomical measurement that benefits from sending its quantum state to another site. The comparison is a telescope that completes the measurement onboard and radios its answer. The deciding figures would be the science precision per observing hour and the number of verified transfers per pass, including unsuccessful attempts.

[Previous · Preserve light for measurement](coherent-sensing.md) · [How results report back](results.md) · [Program overview](../README.md)
