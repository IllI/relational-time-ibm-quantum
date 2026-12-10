# Trusted records, folding and lattice mathematics

A telescope file can be copied exactly. The recipient still needs to know which observation it belongs to and who authorized delivery. These sources provide the building blocks for testing that claim.

| What must be checked | Reference | Use in the experiment |
| --- | --- | --- |
| Who signed the receipt? | [NIST ML-DSA](https://csrc.nist.gov/pubs/fips/204/final) · [ML-DSA in signed web objects](https://www.rfc-editor.org/rfc/rfc9964.html) | Sign the file digest, issuer, recipient, fresh transaction ID and experimental record. Verify against an independently trusted issuer key. |
| Who may read the exposure? | [NIST ML-KEM](https://csrc.nist.gov/pubs/fips/203/final) · [ML-KEM in Cryptographic Message Syntax](https://www.rfc-editor.org/rfc/rfc9936.html) | Establish a secret and use authenticated encryption for the payload. Keep a full digest of the resulting ciphertext. |
| What time claim is justified? | [IETF time-stamp protocol](https://www.rfc-editor.org/rfc/rfc3161) | If independent evidence of time is required, have a trusted time-stamping authority attest to the digest. A programmed qubit-clock tick labels a circuit operation. |
| What does a measured receipt add? | [Archived clock experiment](../../results/hardware/ibm10/) · [Source and limits of the clock-message result](../evidence.md#november-clock-message) | Test whether a blinded verifier can match a signed job record to the right transfer. Log ordinary file verification and measurement-record verification separately. |

## How far does the mathematics carry?

A lattice folding model places successive points of a chain on permitted sites. An objective rewards contacts between selected positions. For a data experiment we can substitute measured **correlation or expected survival** for a contact reward, apply the resulting pairing to a training pass, and freeze it for a new pass. Account for the map’s bytes and compare with neighboring pairs and conventional matching. This is a candidate for mode selection. Reconstructing a classical file exactly requires an explicit invertible encoding or the residual bytes lost by a lossy transformation. [Coarse-grained folding model](https://arxiv.org/abs/1908.02163) · [Proposed optical comparison](../optical-link.md)

A cryptographic lattice is the set of integer combinations of basis vectors. Its short-vector and noisy-equation problems have different variables and objectives from a folded chain on a grid. The four November 2026 papers concern formal algorithmic bounds or reductions. A reduction transfers a claim between precisely specified problems, dimensions, noise distributions and approximation factors. Applying a reduction would require an explicit mapping that preserves those conditions. Our transfer service relies on standardized primitives. [Pinned collection of manuscripts](https://github.com/anthropics/formal-math/tree/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers)

| Manuscript | Question it addresses | Consequence for this program |
| --- | --- | --- |
| [Quasi-polynomial quantum algorithms](https://github.com/anthropics/formal-math/blob/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf) | What can an asymptotic quantum algorithm recover for certain integral and module lattices? | State the exact family and resource model before discussing practical implications. |
| [Search SVP reductions](https://github.com/anthropics/formal-math/blob/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers/02-search-svp-to-sis-and-lwe.pdf) | Under which parameters do approximate short-vector problems reduce to other lattice problems? | Specify dimension, approximation and noise when comparing hardness assumptions. |
| [Converse and equivalence](https://github.com/anthropics/formal-math/blob/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers/03-converse-of-the-dual-attack.pdf) | How are distinguishability and dual-lattice structure related under the paper’s hypotheses? | Distinguish mathematical distinguishability from a measured bit-error rate or a signature check. |
| [Public-key encryption from GapSVP](https://github.com/anthropics/formal-math/blob/44431b0b294e191241f480adc840c811fda1f44e/lattices/papers/04-pke-from-gapsvp-classical.pdf) | Under what conditions does a classical reduction relate GapSVP to decision LWE? | An existence or reduction result still needs a concrete scheme and applicable security parameters to inform deployment. |

[Trusted transfer program](../transfers.md) · [Source index](README.md)
