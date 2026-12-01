# JY063: multi-channel digital vestibular stimulator

UBC ELEC 491 capstone, project JY063 (*Multi-Channel Neural Interface for Immersive Virtual Reality: A High-Speed
Digital Vestibular Stimulation System*), for the UBC Sensorimotor Physiology Laboratory.

![STIM Rev 1 board](02_rev1_channel/JY063_Rev1_hero_4K.jpg)

VR motion sickness comes largely from the mismatch between what the eyes see and what the inner ear reports about head
motion. Electrical vestibular stimulation (EVS), a small current passed through electrodes on the head, can create the
sensation of head motion. The client's proof-of-concept is a single-channel, analog-driven current pump that can only
produce roll (side-to-side) cues.

This project turns it into a digitally controlled, four-channel bench-top stimulator. With currents balanced across an
electrode array, it can steer the perceived rotation in pitch, yaw and roll.

![System block diagram](02_rev1_channel/fig1_system.png)

A lab PC sends waveforms over Ethernet to a Red Pitaya, whose FPGA runs the 1 kHz update and drives the board over SPI
through a 7.0 mm isolation barrier. On the isolated side, a DAC81408 commands four Howland current-pump channels
(each with a current limiter and an output switch) that drive electrodes E1–E4 against a shared return electrode,
and an ADS8688A reads back each channel's current and voltage. A 3S Li-ion battery powers both sides through an
isolated flyback (±102.5 V rails) and an isolated DC-DC converter (±12 V, 5 V, 3.3 V).

| Requirement | Target |
|---|---|
| Output current | up to ±5 mA per channel (stretch: 10 mA) |
| Accuracy | within ±1 % of the commanded current |
| Update rate | ≥ 1 kHz, jitter < 100 µs |
| Control | digital (FPGA and DAC) |
| Power | battery operated, isolated |
| Verification | simulation before fabrication; bench tests on dummy loads only (no human testing) |
