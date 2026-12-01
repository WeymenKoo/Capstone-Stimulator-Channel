# STIM channel: digitally controlled EVS current-source channel (JY063)

UBC ELEC 491 capstone, project JY063 (Project 63, *Multi-Channel Neural Interface for Immersive Virtual Reality: A
High-Speed Digital Vestibular Stimulation System*), for the UBC Sensorimotor Physiology Laboratory.

## The project

VR motion sickness comes largely from the mismatch between what the eyes see and what the vestibular system in the
inner ear reports about head motion. Electrical vestibular stimulation (EVS), a small current passed through
electrodes on the head, can create the sensation of head motion. The client's existing proof-of-concept is a
single-channel, analog-driven Howland current pump that can only produce roll (side-to-side) cues.

The project turns it into a scalable, digitally controlled multi-channel bench-top stimulator (4, then 8 channels) so
that currents balanced across an electrode array can steer the perceived rotation in pitch, yaw and roll. The main
targets from the project brief:

| Requirement | Target |
|---|---|
| Output current | up to ±5 mA per channel (stretch: 10 mA) |
| Accuracy | delivered current within ±1 % of the commanded current |
| Update rate | ≥ 1 kHz command / update rate, jitter < 100 µs |
| Control | digital (DAC / FPGA) instead of analog voltage inputs |
| Power | integrated battery-operated supply |
| Verification | simulation model before fabrication; bench tests on electronic / dummy loads only (no human testing) |

This repository holds the **hardware of the STIM Rev 1 board** (four stimulator channels) and the simulations
and bench data of the client's reference board it is built from.

## Repository map

| Folder | Contents |
|---|---|
| [`01_client_board/`](01_client_board/) | Client reference board: LTspice model, acceptance-test simulations with raw output, bench capture scripts and bench data. See its README |
| [`02_rev1_channel/`](02_rev1_channel/) | STIM Rev 1 PCB: KiCad projects and their outputs, backup power-stage calculators. See its README |
| [`03_safety_plan/`](03_safety_plan/) | System architecture and fault-protection deck, block schematic of the planned Rev 2 safety loop (`kicad/`) |

## Conventions

- **Number tags.** [DS] datasheet, [H] hand calculation, [L] LTspice, [N] ngspice, [B] bench measurement,
  [ASSUME] stated assumption. A value without a tag is a nominal design value.
- **Dates** are ISO (YYYY-MM-DD) and appear in file names where a file is a snapshot (BoM, floorplan, sourcing).
- **Simulations.** Open an `.asc` in LTspice 26.x and run it; all directives are on the sheet and results are written
  to the SPICE error log by `.meas`. The raw outputs (`.raw`, `.log`) of the acceptance-test runs are committed next
  to their schematics.
- **Code.** The only code in this repository is the lab-equipment capture code in `01_client_board/bench/`.
- **KiCad.** KiCad 10. Install the JetBrains Mono font before opening the board (silkscreen text).

## Contributions and AI-tool use

All engineering work and decisions in this repository are the channel designer's (repository owner) unless listed
below.

| Work | Done by |
|---|---|
| Project plan, test plan and acceptance criteria | channel designer |
| Simulation set-up: circuit models, test benches, stimuli, what to sweep and why | channel designer |
| Schematic, PCB design, layout, routing, design rules | channel designer |
| Part selection (pump, power, protection, switches, connectors) | channel designer |
| Selection of the command DAC (AD5761R), read-back ADCs (ADS8689) and digital isolators (ISO7741) | other JY063 team members |
| Bench work: wiring, power-up, every measurement | channel designer |
| Interpreting results, verifying every result, every engineering decision | channel designer |

**Claude (Anthropic's AI assistant)** was used as a tool to speed up an otherwise time-intensive workflow. Its role
was limited to the repetitive work: running the iterative LTspice sweeps the designer set up and processing the raw
LTspice output into tables and plots; writing and running instrument-control and data-capture scripts; converting raw
bench data, processing plots and entering logged values; and formatting documents and slide decks (`.docx`, `.pptx`),
including the formatting and the written summary of the B0 bench session record. The content of every document and
deck is the designer's. Claude made no engineering decisions. Every result it produced was
reviewed and verified by the designer against the raw data in this repository.
