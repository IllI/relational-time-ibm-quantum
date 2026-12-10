# Trusted transfers and quantum receipts

Two teams can both hold a file named “exposure 27” and still have different bytes or calibration histories. **Can a recipient check exactly which object was delivered, who authorized it and which experimental measurement was associated with it?**

```mermaid
flowchart TD
    A["Encrypt the exposure for its recipient"] --> B["Fingerprint the encrypted file"]
    B --> C["Issuer signs a transfer authorization"]
    C --> D["Ground service checks permission and delivers the file"]
    B --> E["Optional IBM job receives a short public challenge"]
    E --> F["Issuer signs the measurement receipt"]
    F --> G["Recipient compares file, transaction and receipt"]
    D --> G
```

**Three jobs.** Encryption protects the contents. A signature lets the recipient check the issuer and detect changes to the signed record. The experimental receipt links one transfer to a reported IBM run. A two-bit challenge has just four possible values. The signed record therefore includes the *full* file fingerprint and transaction identifier. Someone holding the issuer’s signing key could sign fabricated counts, so the recipient also needs a reason to trust the issuer’s account of the measurement.

**First experiment.** Encrypt a public test file, interrupt delivery, resume it, and verify it on a separate machine. Compare an RSA-signed credential, a post-quantum credential using ML-DSA, and the same ML-DSA credential with a quantum receipt. ML-KEM helps the sender and recipient establish a key for file encryption. For a telescope, compression happens before encryption. An API serving a protected file can wait for a receipt or issue it later. A recipient who already has the encrypted file and its decryption key controls when they open it. [Signature standard](https://www.rfc-editor.org/rfc/rfc9964.html) · [Encrypted message standard](https://www.rfc-editor.org/rfc/rfc9936.html)

**Report back.** Publish a sample envelope, signed receipt, independent verifier and timing breakdown. Test changed bytes, an incorrect recipient, an expired grant, a repeated authorization and an unavailable IBM worker. A service repo can split out when two implementations agree on the fixtures and measurements establish how much the receipt costs in time and resources.

## What can carry over from the clock experiment

The November run gives the service a concrete measurement to attach to a record. A joint decoder recovered a programmed bit at a chosen clock tick. A separate test measured entanglement. The recipient can later inspect the signed counts, circuit description, job reference and full file digest. The attachment stores ordinary bytes. Replaying its circuit later prepares a fresh quantum state. [Clock-message evidence](evidence.md#november-clock-message) · [History and memory](memory.md)

Use two arms with the same ciphertext, issuer policy and verifier. In the service arm, compare **a signed receipt alone** with **the same signed receipt plus the IBM measurement record**. Record verification outcome, queue time, quantum execution time, total latency and bytes. In the physics arm, send a prepared phase label through controlled interference, then an optical bench, and count correct messages per launched trial. The transfer ID and circuit version tie the records together. [Transfer standards and four lattice manuscripts](sources/transfers.md) · [Optical experiment](optical-link.md)

**[Next · Replay a JWST transit](stream.md)** · [Program overview](../README.md)
