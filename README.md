# Bringing telescope observations home

![An illustrated path from starlight through an orbiting telescope to a receiver on Earth.](guide/media/observatory.png)

A telescope gets one chance to collect the light from an event. It has more choices about what happens next. **What should it measure, what should it keep on board, and what should it send home first?** This research program asks how much usable science reaches Earth within a fixed observing time, storage capacity and communications budget.

Consider a faint star changing brightness. A small alert could reach astronomers first. Its detector readings could follow over several contacts. A signed record could tell another team exactly which exposure and calibration produced the alert. A different instrument might preserve a property of the arriving light long enough to measure something a conventional image misses. These are proposed experiments at different stages of the same observation.

## Choose a program

| Start with a question | Explore the experiment |
| --- | --- |
| **What can we keep?** A recorder fills between contacts with Earth. | [Onboard storage and science return](guide/recorder.md) compares ways to save an exposure and deliver its most time-sensitive science. |
| **What arrived?** A ground team needs to identify the exact file and its history. | [Trusted transfers and quantum receipts](guide/transfers.md) tests encrypted delivery with a separately verifiable receipt. |
| **What survives the journey?** Light can fade or lose the timing relationships that carry a message. | [An optical link across space](guide/optical-link.md) tests how to pair light signals and counts the messages that arrive intact. |
| **What made the detector respond?** A sensor reading needs a calibrated physical meaning. | [A transmon as a detector](guide/detector.md) asks which incoming events leave a reliable electrical signature. |
| **What can we learn before making an image?** Some measurements need light waves to keep a stable relationship. | [Coherent sensing and memory](guide/coherent-sensing.md) tests whether preserving selected light modes improves a specific astronomical measurement. |

## Why begin with a recorder?

NASA gives approximately **1.4 terabytes per day** for the Roman Space Telescope’s planned daily downlink. At 500 megabits per second, moving that amount would take about **6.2 hours** at the peak rate. Even a modest saving could free contact time for a different observation. A public, simulated Roman exposure lets a software team measure the trade-off today. [NASA ground-segment figures](https://science.nasa.gov/blogs/roman/2026/09/25/nasas-roman-team-confirms-ground-stations-receiving-data/) · [STScI exposure datasets](https://spacetelescope.github.io/roman_notebooks/markdown/simulated-data.html)

## How the work rolls out

**Start on the ground.** Build a recorder replay and a signed delivery fixture. Both can use public data. **Then test the light link.** A simulator and IBM circuits check the decoding math. An optical bench measures actual loss, background and timing. **Then evaluate an instrument.** A calibrated detector or coherent memory earns a spacecraft study by improving a named science measurement within a measured resource budget.

Each program page gives a research question, a comparison and the result that would justify a separate repository. The common report records failed tests as well as gains. This branch is the visitor guide to proposed work and prior evidence. [How findings report back](guide/results.md) · [Published sources and experiment records](guide/evidence.md) · [Original hardware research README](https://github.com/IllI/relational-time-ibm-quantum/blob/48f113826e7b3511b2dbcb8a375bc9d632b6f04f/README.md)
