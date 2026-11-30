# Changelog

All notable changes to the STIM Rev 1 channel KiCad project. Format: [Keep a Changelog](https://keepachangelog.com); versions follow semantic versioning applied to hardware (nguyen-v KDT_Hierarchical_KiBot README, maskset.net "Semantic Versioning for Hardware", 2023-02-26): see the project README.

## [Unreleased] (next: 2.1.0, PRELIMINARY)

Review `SPICE_SIM/02_rev1_channel/REVIEW_2026-10-27.md` §4 applied 2026-10-28 (decision D-H). Netlist checked against the 2.0.0-dev capture: only the nets listed here change.

### Changed (2.1.0-dev, 2026-11-27 c, one enable for all channels, 1x15 test header, FPGA pin table, breakouts)

- One enable. The FPGA is out of pins, so ENABLE (J3-17) -> U6 A -> ISO_ENABLE now drives Q3 of all four channels. Nets
  ISO_EN_CH1..4 merged into ISO_ENABLE; port name = net name on every sheet. J3-14, J3-16, J3-18 are free (no-connect).
  U19 (ISO7740F) keeps only CLR: inputs A-C tied to GND, outputs A-C open. Fault was already one line (FAULT_N, J3-12).
  Per-channel enable is gone: all four electrodes switch together.
- J4 is 1x15 (was 1x18, never on the PCB): 1-8 as before, 9 ISO_CLR, 10 ISO_CS_ADC_B, 11 ISO_CONVST, 12 ISO_ADC_RST,
  13 ISO_BUSY, 14 ISO_EN2, 15 ISO_GND (shunt on 14-15). Symbol Conn_01x15 and footprint PinHeader_1x15 in the libraries;
  PinHeader_1x18 footprint left in the library unused.
- Sheet [2]: block D, a table of every Red Pitaya E1 pin, its J3 pin, net, the part it controls with a link to that page, and why.
- [3] DAC and [22] ADC: ports broken out in long columns, the longest label lined up with the outermost shelf capacitor; ADC
  reference and regulator caps wired from their pins as nested rungs; DAC spare-output test points in one column.
- Channel page drawn as a signal-flow diagram like the cover. Frames removed on single-system pages (DAC, clamp, channel,
  return, HV input, LDO); the ADC front end has one frame per system.
- Checks: netlist equals the previous export plus the edits above (membership and names), ERC 0. PCB not updated.

### Changed (2.1.0-dev, 2026-11-27 b, every sheet re-drawn to one style, port names equal net names, cover rebuilt)

- Port names now equal the net they carry. Channel sheet: CMD_IN -> DAC_CMD, EN -> ISO_EN_CH; limiter sheet: ENABLE -> ISO_EN_CH,
  V_ELEC_DIV -> V_MON. Root nets renamed to match: ISO_ENABLE -> ISO_EN_CH1 (FPGA side ENABLE -> EN_CH1, J3 pin 17),
  I_SENSE1..4 -> I_MON1..4 (the U15 output; I_SENSE inside a channel is still the load side of R24). Rule: port stem + channel
  number = root net (DAC_CMD1, ISO_EN_CH1, V_MON1, I_MON1). Six net names change, no net gains or loses a pin. TP29 value follows.
  ICD_J3.md still says ENABLE for pin 17 and needs the same edit.
- [3] DAC, [21] ADC front end, [22] ADC re-drawn by script: decoupling as rungs on a rail at the supply pins it serves (was a
  separate block), DAC supply filters R44 / R45 at the end of their rails, pull-ups R46 / R47 and TP43-TP47 on the pin they
  serve, ground pins on one bar. ADC reference and regulator caps are a labelled rung row beside the pins (four wired runs
  would be 60+ mm long). [22] frame and note box no longer sit on the title block.
- Cover: block diagram rebuilt inside the area left of and above the title block; title centred like the other sheets; SPI and
  ADC-control bus drawn under the blocks; legend, note key and mounting holes bottom left.
- Small fixes: clamp sheet frame and notes clear of the title block and C127 value clear of the output node; C128 text off the
  DAC_BUF port; J6 and C3 value text moved off a wire / the frame; LDO sheet framed.
- Checks: netlist by membership identical to the export taken before this pass, ERC 0, per-sheet style score in the report.
  PCB still not updated.

### Changed (2.1.0-dev, 2026-11-27, U15 sense input, one test header, sheet [2] and pump block C re-drawn)

- U15 (INA149 current-sense amplifier; U115 / U215 / U315 / U415) pin 2 (-IN) moved from I_SENSE to PUMP_REF. On I_SENSE its
  ~399 kOhm input path took V_electrode / 399k out of the regulated current (0.25 % per kOhm of load, 3.4 % at 13.75 kOhm). On
  PUMP_REF that current comes from U11. DC network check only; loop stability with this wiring (gate sim G3) is still open.
- J4 (1x10), J7 (1x5) and JP1 merged into one 1x18 test header J4: pins 1-8 as before, 9-11 ISO_EN_CH2..4, 12 ISO_CLR,
  13 ISO_CS_ADC_B, 14 ISO_CONVST, 15 ISO_ADC_RST, 16 ISO_BUSY, 17 ISO_EN2, 18 ISO_GND (a shunt on 17-18 does what JP1 did).
  New symbol Conn_01x18 and footprint PinHeader_1x18_P2.54mm_Vertical in the project libraries (3D model pending). MPN / LCSC TBD.
- Sheet [2] re-drawn by script (tools/sch_tidy_2026-11-27): three framed blocks, four isolator cells with the same geometry,
  decoupling as rungs at VCC1 / VCC2, R12 / R13 / R43 / R42 wired at the isolator pin they serve, C50 / C51 values shown.
  Pump sheet block C re-drawn the same way. Netlist diff against the pre-edit export: only the changes above. ERC 0.
- PCB not updated yet: Update PCB from Schematic will swap the J4 footprint, delete J7 / JP1 and move U15 pin 2 to PUMP_REF.

### Changed (2.1.0-dev, 2026-11-18 f, test points thinned, isolation barrier and L2 / L3 ground zones, silk, schematic overlaps)

- Test points removed (16): TP3 +12V, TP4 -12V, TP5 VBAT, TP9 +5V, TP10 +3V3, TP11 +9V, TP12 -9V, TP14 GND, TP20 DAC_CLAMP,
  TP26 I_SENSE, TP27 LIM_OUT, TP30 PMOS_LED_K, TP31 ELECTRODE_RET, TP33 / TP35 REFIO, TP34 U15_AIN. Each net keeps a probe point:
  an 0805 / 1206 pad (C4, C5, C3, C14, C15, C8, C9, R25, R27, C31, C38), a connector (J2, J5), a 2.54 mm SOP-4 lead (U13) or a loop
  on the same net (TP21 after the unity buffer, TP39). Six power symbols that only fed those pads went with them. Numbers are not
  closed up, so no other designator changed. Kept: 10 signal loops, 4 ISO_GND loops (TP6 / TP8 still unplaced, to be placed last),
  6 pads (TP13, TP15, TP16, TP17, TP24, TP37). Sheet notes that named a removed point now name the part to probe.
- PCB: 16 footprints deleted; the LDO block of [4] moved 1.25 mm right (J2 to C12 / C13 was 6.19 mm, the barrier needs 7.0 mm).
- PCB: rule area `ISOLATION_BARRIER` on all four copper layers (no tracks, vias or fills; pads allowed because U1 pins 3 and 5 and
  the isolator bodies sit in it). It is the FPGA island grown by 7.0 mm, so the gap is the same width everywhere. Island edge
  (board mm from the top-left corner): x 18.6 down to y 16.5, x 21.2 to y 33.5 (around J2), x 15.4 to the bottom edge.
- PCB: zones `GND_FPGA_L2_L3` (net GND) and `ISO_GND_L2_L3` (net ISO_GND) on In1.Cu and In2.Cu, thermal reliefs, filled.
  The ISO_GND zone also lies under the HV input and the pump; whether to void it under PUMP_V+ / PUMP_V- / PUMP_OUT is open.
- PCB silk: the two old barrier lines on the back removed; dashed gap edges on both sides; "ISOLATION BARRIER" (1.0 mm) twice in
  the gap, "FPGA" and "LV" either side. All 169 designators re-placed (0.8 mm) clear of pads, part outlines, other text.
- Schematics: overlap pass with a script that boxes every text, symbol outline, pin, wire and frame. 23 overlaps fixed (fields
  moved, note boxes moved, title box width, barrier line split around the sheet blocks on the cover); 23 net labels that sat
  across their own vertical wire moved onto a 2.54 mm stub; INA149 pin names hidden and OPA192 / OPA4192 supply pin names blanked
  (they collided inside the triangles; pin numbers unchanged, library and sheets edited alike). Empty "Test Points" frame on [4]
  removed. Left as drawn: U6 / U7 and their title straddle the two domain frames on [5] on purpose.
- PCB silk, second pass (after TP6 / TP8 were placed): every board text and logo is on the board again (most were still parked
  outside the 100 x 100 mm outline). Front: J1 pin labels -HV / COM / +HV and "HV IN" under the connector, VBAT / GND beside J2,
  RET / STIM beside J5 (the old RET label sat at the STIM pin), "ELECTRODES", "FPGA E1", "VBAT 9-12.6 V", new "BYPASS" at J4,
  "CLOSE=BYP" at JP1 and "CLOSE <=50V" at JP2 / JP3; HV warning lines and a triangle under J1, second triangle at the output,
  ESD logo on the FPGA island; board name and revision vertical between the LDOs and F2; FPGA | BOARD at the barrier, LV | HV at
  the HV line. Back: title block and warning block turned 90 degrees to fit. Designators re-placed around them.
- PCB silk, third pass (on the user's re-arranged labels): connector labels are knockout text against the connector body, pin
  labels 2.0 mm at J1 and 1.5 mm at J2 / J5, names 1.2-1.5 mm. Barrier: dashes 0.2 mm and no longer broken under part bodies,
  "ISOLATION BARRIER" 1.5 mm (one beside J2, one below the isolators); the 7.0 mm gap itself is unchanged. The four ISO_GND
  loops (TP6, TP7, TP8, TP18) carry a ground symbol and their designators are hidden. All text is at 0 or 90 degrees. Back:
  horizontal block with board name, company, "Rev A  PRELIMINARY", "Designed by Weymen Koo", bench-prototype and HV warnings.
  The silk says Rev A; the title-block revision field still says 2.1.0-dev.
- PCB silk, fourth pass: the isolation barrier is a solid silk fill on both sides (the 7.0 mm gap shape, cut back around pads,
  part bodies and designators) with "ISOLATION BARRIER" cut out of it. Positive pins sit on a filled band with the label cut
  out: +HV at J1, VBAT at J2 (front beside the connector, back around the pads); the other pins have plain labels. Back: J3
  pin-out beside the pins (+3V3, MISO, CS_DAC, CS_ADC2, CS_ADC, SCLK, MOSI, ENABLE, FAULT, GND), J1 / J2 / J5 pin labels and a
  line-art picture from a user-supplied image. The cut-out letters are polygon holes, not text objects. Plot option "subtract
  solder mask from silkscreen" is on.
- PCB silk and barrier, fifth pass: the barrier geometry is on a 0.25 mm grid with square corners. Island edge x 18.5 to
  y 16.5, x 21.25 to y 33.5, x 15.5 to the bottom; outer edge x 25.5 to y 9.5, x 28.25 to y 40.5, x 22.5 to the bottom. The
  gap is 7.0 mm on the straight runs and wider at the corners. Rule area and both L2 / L3 zones redrawn to it and refilled.
  The silk barrier is now plain filled rectangles (21 front, 15 back) with "ISOLATION BARRIER" as knockout text, in groups
  AUTO_BARRIER_F / _B. Pin labels sit in cells: filled with cut-out text for +HV and VBAT, outlined for the others, both
  sides (groups AUTO_LABELS_F / _B). Back: J3 and J4 pin-outs in a table on the 2.54 mm pin pitch (AUTO_TABLE_J3 / _J4).
- Checks: netlist identical apart from the 16 removed pins (150 nets); ERC 1 known warning (U8 VSS); DRC parity 0; DRC errors 4,
  all creepage: U10 pins 1-2 and 3-4 (0.67 mm, the SOIC-8, see the note in the `.kicad_dru`), U13 pins 3-4 (1.74 of 1.8 mm, the
  SOP-4), RB1 pad 1 to R19 pad 2 (1.77 of 1.8 mm, placement). 343 unconnected (not routed).

### Changed (2.1.0-dev, 2026-11-18 e, review after the re-annotation, 100 x 100 mm board, BoM, floorplan)
- **Re-annotation follow-up.** The schematic was re-annotated per sheet (user, 2026-11-18). Every note, caption, field (Note / Alternate / Description / Value) and the cover text still used the old designators; all rewritten from the symbol-UUID map. Old > new: C1>C29, C2>C1, C3>C2, C21>C30, C30>C26, C31>C27, C32>C4, C33>C8, C34>C6, C35>C5, C36>C9, C37>C7, C38>C3, C40>C28, C94>C45, C95>C46, C100>C16, C101>C18, C102>C17, C103>C19, C106>C25, C107>C23, C108>C21, C109>C22, C110>C20, C111>C24, C112>C33, C113>C31, C114>C32, C115>C35, C116>C36, C117>C34, C118>C37, C119>C40, C120>C10, C121>C12, C122>C14, C123>C11, C124>C13, C125>C15, C126>C38, C127>C39, C128>C42, C129>C43, C130>C41, C131>C44, D1>D6, D2>D7, D3>D4, D4>D5, D5>D10, D6>D9, D8>D3, D9>D8, D10>D1, D11>D2, J4>J5, J5>J4, JP1>JP2, JP2>JP3, JP7>JP1, Q1>Q2, Q2>Q1, Q20>Q3, R1>R18, R2>R19, R3>R20, R4>R21, R5>R22, R6>R23, R7>R24, R21>R28, R22>R26, R23>R1, R24>R2, R30>R3, R31>R4, R32>R5, R33>R6, R50>R30, R51>R31, R52>R32, R53>R36, R54>R41, R55>R40, R62>R11, R70>R33, R71>R34, R72>R35, R73>R38, R74>R37, R75>R39, R80>R14, R81>R15, R82>R16, R85>R29, R86>R12, R91>R7, R92>R8, R93>R9, R94>R10, R95>R13, R96>R27, R97>R17, RF3>RF1, RG3>RG1, TP2>TP1, TP4>TP2, TP5>TP3, TP6>TP4, TP7>TP5, TP8>TP11, TP9>TP12, TP10>TP6, TP11>TP7, TP12>TP8, TP13>TP19, TP14>TP29, TP15>TP20, TP16>TP21, TP17>TP25, TP18>TP24, TP19>TP22, TP20>TP23, TP21>TP26, TP22>TP27, TP23>TP32, TP24>TP31, TP25>TP28, TP26>TP30, TP27>TP39, TP28>TP38, TP29>TP37, TP30>TP34, TP31>TP33, TP32>TP17, TP33>TP16, TP34>TP13, TP35>TP14, TP36>TP9, TP37>TP10, TP38>TP15, TP39>TP36, TP40>TP35, TP41>TP18, U1>U11, U2>U10, U3>U9, U4>U12, U5>U13, U22>U18, U29>U17, U30>U2, U31>U3, U32>U1, U40>U8, U41>U15, U42>U16, U43>U6, U44>U7, U46>U4, U47>U5, U48>U14. JP4 / JP5 / JP6 are gone; R25 (0 Ohm 1206) is new; old J2 (2604-1102) was replaced by a copy of the electrode connector. Netlist unchanged by the text pass (150 nets, checked before / after).
- **J2** value was still "ELECTRODES" with the electrode pin note (copied from J5): now `VBAT_IN 2P 7.5mm push-in`, pin note 1 VBAT / 2 GND; [3] DESIGN NOTE D2 rewritten for the 2606-1102 ratings [DS].
- **R25** had no MPN / LCSC: UNI-ROYAL 1206W4F0000T5E, LCSC C17888 (LCSC page read 2026-11-18); Note says it bridges the unfitted limiter and must come off when M1 / M2 go in.
- **TP33-TP36** values `U41_* / U42_*` > `U15_* / U16_*`. [2] D2: the rail-current sentence named two test points that sit on the same side of the shunts; now "V across its pads / 10 Ohm". [8] D2: a bullet maps the LTspice S01 net names to the designators (Q2_BASE is the base of Q1).
- **DRC rules** (`STIM_Rev1.kicad_dru`) and **net-class patterns** (`.kicad_pro`) pointed at old designators, so they failed silently: "intra-package U2" exempted an LDO instead of the INA149 (now U10), "fine-pitch LDO pads" U30 / U31 / U46 / U47 > U2-U5, the U32 module rule > U1, patterns unconnected-(D1 / D2 / D9 / U2 / U43 / U44 / U32 ...) > D6 / D7 / D8 / U10 / U6 / U7 / U1. A header block in the .dru lists every designator-dependent entry. DRC errors 89 > 8, all open placement (J2 to C12 / C13 6.19 mm of 7.0 mm, RB1 / JP2 overlap, R20B1 off the board, U13 pads 3-4 1.74 mm of 1.8 mm).
- **PCB.** Fields synced from the schematic (66 fields, parity 0). All 188 designators 0.8 x 0.8 mm (was 1.0) and re-placed beside their parts by script (pads, other designators, courtyards and the board edge avoided); five in the sense block (R31, R32, R33, R37, C45) have no free silk until those parts are spread. Board Setup minimum silk text height 1.0 > 0.8 mm; JLCPCB states 1.0 mm / 0.15 mm stroke, so DRC still warns on stroke weight (JetBrains Mono ExtraBold at 0.8 mm).
- **Stack-up** confirmed signal / GND / GND / signal (In1.Cu, In2.Cu type power, JLC04161H-7628); no change needed.
- **BoM** regenerated from the netlist: 64 lines, 152 fitted parts; J2 + J5 and J3 + J4 one line each; gaps flagged (JP1, JP2 / JP3 no MPN; test loops Keystone 5001 without LCSC number).
- **Floorplan** `Documentation/rev1_floorplan_2026-11-18.png`: 100 x 100 mm zones sized from the placed clusters, connector edges, the isolation barrier drawn as a constant 7.0 mm gap around the FPGA island, HV / LV line. A proposal: nothing on the board was moved.
- **Open (user decisions).** HV bench-bias jumpers JP2 / JP3: no off-the-shelf shunt found with a DC rating >= 150 V that is also touch-safe; options in the review reply. Net names on [8] still carry the S01 names. R20A1 / R20B1 read like R20 (pump).

### Changed (2.1.0-dev, 2026-11-18 d, VBAT on the FPGA ground, U32 RECOM RS3-1212D, schematic text, LV / HV placement)

- **VBAT moves to the FPGA-side ground (D-L).** J2 pin 2, U32 pin 1 and C38 on GND instead of ISO_GND; U32 now straddles the FPGA barrier (pins 1-3 VBAT / GND, pins 5-8 ISO_GND / +/-12 V). U46 / U47 (+5V, +3V3) and the PhotoMOS LED string (D6 anode, [9]) move from VBAT to +12V. Power symbols swapped: [3] #PWR068 / #PWR069 / #PWR073 ISO_GND -> GND; [4] #PWR360 / #PWR366 and [9] #PWR053 VBAT -> +12V. +12V load ~65 mA of 125 mA [H]; U46 / U47 dissipation unchanged (0.11 / 0.22 W). LED string ~7-9 mA from a fixed 12 V (was 4-9 mA over VBAT). Net classes: VBAT and */VBAT AUX12 -> FPGA_ISO; unconnected-(U32-CTRL-Pad3) in FPGA_ISO. **Battery negative is now the Red Pitaya ground: the power team has to confirm the pack is not also tied to HV COM (ISO_GND).**
- **U32 WRA1212S-3WR2 -> RECOM RS3-1212D** (DigiKey.ca 945-1563-5-ND, 505 in stock, CAD 29.61, read 2026-11-18; Traco TMR 3-1222 as alternate, 55 in stock, 20 wk). Datasheet RS3 rev 4/2024 [DS]: 9-18 V in, +/-12 V +/-125 mA regulated, 1 kVDC, SIP-8 with no pin 4; pin-out 1 -Vin, 2 +Vin, 3 CTRL, 5 NC, 6 +Vout, 7 Com, 8 -Vout, the same as the symbol: **closes review M1**. External parts per the datasheet: input fuse required (note 6; the power board's VBAT fuse, PWR_Rev1 P6, no local fuse, Weymen 2026-11-18); C38 10 uF is the class A input cap; class B LC filter not fitted; CTRL open, never driven low; min load 10 % (-12 V ~9 mA is under it: specs, not damage). New symbol `RS3-1212D` (WRA symbol without pin 4), new footprint `Converter_DCDC_RECOM_RS3_SIP-8_P2.54mm` (1.0 mm holes, pin 1 2.00 mm from the body end, pin row 3.20 mm from the back face, body 21.8 x 9.2 mm). BoM row updated.
- **Barrier exception at U32** (`.kicad_dru`, rule "U32 module barrier, unconnected pads 3 and 5"): 3.2 mm for the pairs that include the unconnected pads 3 (CTRL) and 5 (NC) only; VBAT pad 2 to +12V pad 6 is 8.36 mm and passes the 7.0 mm rule. The board-level gap at the module is now 3.28 mm, set by the SIP-8 pitch.
- **Schematic text**: every font in the 11 live sheets, the symbol library and the title-block template is JetBrains Mono; sheet titles, block captions, cover headline and sheet names italic. Every DESIGN / LAYOUT / MISC note rewritten as bullet points (one bullet per sentence or clause; [3] D1 / L1, [4] D1 / L1 / M1 / M2, [5] L1 / D4 and [9] D2 rewritten for D-L); note boxes resized for the wider font and re-stacked; [3] D1 widened, L1 moved under the test points; [5] L3 and the colour key moved down; [7] M1 / D2 and [8] M1 / D2 widened and lifted off the circuit; [10] M1 moved left. Five captions shrunk to 1.8-2.4 mm to stay on one line. Title-block fields: comments, sheet title and file name 1.0 mm, project name 2.0 mm. [12] column 4 updated. `interface-fpga.kicad_sch` (out of the hierarchy) untouched.
- **PCB placement** (not routed): U32 centred on the barrier strip, pads 2 / 6 0.8 mm outside it; J2, C38, TP7 in the FPGA island top left. U31, U46, U47 laid out as copies of Weymen's U30 cluster (same offsets and rotations for CIN, COUT, NR/SS, FB divider), the four clusters in a 2 x 2 block right of U32 (+9 V, +5 V top; -9 V, +3V3 below); rail pads TP5 / TP6 / TP8 / TP9 / TP36 / TP37 in a row under them, TP11 ISO_GND clip and the PWR LED (R62, D8) beside them. HV input block (J1, F1 / F2, RSP1 / RSN1, D10 / D11, C2 / C3, R23 / R24) moved 36 mm left as one block, J1 centred over the pump. J3 (FPGA) and J4 (electrodes) already sat centred on the left and right edges: not moved. U32 footprint swapped on the board with its path and fields; pads re-netted to match.
- **J1 HV input -> WAGO 2606-1103** (push-in CAGE CLAMP with a lever per pole, 7.5 mm pitch, 630 V IEC 60664-1 PD2 / 600 V UL, 41 A; bare fine-stranded wire 0.2-10 mm2 without ferrule or tool, strip 11-13 mm so no copper shows [DS WAGO 2606-1103, 06.11.2026]). DigiKey.ca 2946-2606-1103-ND, 707 in stock, CAD 15.46; LCSC C3817916 (/020-000 variant, 80 pcs) as the alternate. New footprint `TerminalBlock_WAGO_2606-1103_1x03_P7.50mm_Horizontal` (two pins per pole 12.5 mm apart, 2.05 mm holes, 3.2 mm pads, pin 1 on the left seen from the wire side so +HV stays on the F1 side). Pad-to-pad gap between poles 4.3 mm (rule 2.7 mm). Placed with the wire entry on the top edge (pin row y 72.25), pole 2 near the pump; the +HV chain (F1, RSP1, D10, C2, R23) and the -HV chain (F2, RSN1, D11, C3, R24) rebuilt as two mirrored two-column blocks either side of J1 (outer column fuse / shunt / diode, inner column cap / bleeder). [2] M1 gains a wiring bullet. This also clears the old C3 / R23 HV creepage error.
- **J2 VBAT -> WAGO 2604-1102** (5 mm, lever push-in, 320 V IEC / 300 V UL, bare stranded 24-12 AWG, strip 9-11 mm; DigiKey.ca 18197 in stock, CAD 6.21; LCSC C3309286) and **J4 electrodes -> WAGO 2606-1102** (7.5 mm, as J1, 630 V IEC / 300 V UL; DigiKey.ca 6063 in stock, CAD 10.78; LCSC C3817152; /020-000 is the 600 V UL variant). New footprints `TerminalBlock_WAGO_2604-1102_1x02_P5.00mm_Horizontal` (pins 8.2 mm apart, 1.35 mm holes, 2.0 mm pads) and `TerminalBlock_WAGO_2606-1102_1x02_P7.50mm_Horizontal` (from a common generator; J1 geometry). J2 wire entry on the left edge in the FPGA island, its back pin row ends at the barrier edge (x 90.15, pads allowed in the rule area, 7 mm to board copper held by the barrier rule); C38 moved under U32 pins 1 / 2, TP7 beside it. J4 wire entry on the right edge, centred on y 115. All three field connectors are now push-in lever blocks: no crimp, no ferrule, no screwdriver. BoM: the shared J2 / J4 row split in two.
- **HV input columns re-stacked** to respect the HV / LV boundary silk line at x = 160: each rail is one column (fuse, shunt, diode, cap, bleeder, top to bottom), -HV at x 160.7-169.3, +HV at x 197.2-205.8, J1 moved 1.5 mm right (pole 2 at x 181.5). This replaces the two-column blocks above, whose -HV half crossed the line. Connector silk labels moved with their parts: -HV / COM / +HV under the J1 poles, VBAT / GND vertical in the barrier strip beside J2, "VBAT 9-12.6 V" under J2, RET / STIM beside J4, ELECTRODES above it, LV / HV boundary labels under the columns; the upper ISOLATION BARRIER label moved to y 136 (it crossed U32), the lower one to y 154.5.
- **3D bodies** for U32, J1, J2 and J4 (`lib/3d_models/Converter_DCDC_RECOM_RS3_SIP-8_P2.54mm.step`, `TerminalBlock_WAGO_2606-1103_...`, `..._2606-1102_...`, `..._2604-1102_...`), linked in the library footprints and on the board. Built with build123d from the datasheet drawings (body, pin positions and sizes, standoff, levers and their overhang, wire openings), not the manufacturer CAD: WAGO publishes STEP through CADENAS PARTcommunity (wago.partcommunity.com) and RECOM through SnapEDA, both behind an account. Replace each file with the manufacturer STEP under the same name; the footprints need no change if the origin is pad 1 (check the offset in the 3D viewer).
- **Manufacturer 3D models** replace the datasheet bodies where Weymen downloaded them (Ultra Librarian packages, 2026-11-19): RECOM RS3-1212D (U32, coloured), WAGO 2606-1103/020-000 (J1; same body as the 2606-1103 fitted) and 2606-1102 (J4), both CADENAS models delivered as one uncoloured solid (set to WAGO grey, levers not separable). Each was re-placed into the footprint frame from its own pin positions (U32: (X,Y,Z) -> (X+8.9, -(Z+1.4), Y); WAGO: (X,Y,Z) -> (Z - Z_pin1, X, Y)) and checked: pins land on the pads, bodies match the footprint outlines; the UL footprints in the packages agree with ours (pads, body 6.85 mm beyond pin 1, 3.5 mm beyond the last pin). J2 2604-1102 keeps the datasheet body. CADENAS terms of use apply to the WAGO files (https://www.cadenas.de/terms-of-use-3d-cad-models): decide before pushing them to a public repository.
- **3D models for every connector**: J3 / J5 IDC 2x13 pointed at a missing project file: copied the KiCad stock `IDC-Header_2x13_P2.54mm_Vertical.step` into `lib/3d_models/` and pointed the library footprint and the board at it. JP1 / JP2 / JP4 / JP5 / JP6 (`PinHeader_1x02_P5.08mm_Vertical`, no MPN yet) had no model: new generic body (2.54 mm housing of a 1x03 header, two 0.64 mm pins at 0 / 5.08 mm). Logos, mounting holes and bare test pads stay without a body.
- **New symbols `Terminal_PushIn_01x02` / `_01x03`** (spring-clamp graphic with a lever per pole) replace `Screw_Terminal_01x02` / `_01x03` on J1, J2 and J4; pins are at the same positions, netlist unchanged. J1 / J2 value and MPN fields right-aligned clear of the body.
- **Connector rating notes**: [2] D3 (J1), [3] D2 (J2, badge beside J2), [9] D5 (J4, badge beside J4): IEC 60664-1 and UL 1059 / CSA ratings from the WAGO datasheets, the voltage each connector sees on this board, wire range, strip length.
- Schematic titles moved away from the frame: sheet title boxes y 16.51 -> 20.32 on every page; cover header (board name, date, variant, revision, subtitle) down 6.35 mm.
- Checks (kicad-cli 10.0.6): ERC 0 errors, 1 warning (U40 VSS, known). Netlist against the 2026-11-18 c save: only the nets listed above change (U32 pin 4 gone). DRC after the J1 swap: errors are the pre-edit set minus the C3 / R23 creepage; parity 0. DRC with schematic parity: 0 parity issues; errors are the same as on the pre-edit board (U2 intra-package creepage x2, the HV input C3 / R23 pair, RB1 / JP1, the parked [9] parts); no barrier, clearance or courtyard error from the new placement. Silkscreen overlaps 66 -> 85 (references in the new clusters, not tidied). Pre-edit files: local backup `2026-11-18d_pre-layout`. Schematic PDF re-plotted.

### Changed (2.1.0-dev, 2026-11-18 c, one SPI bus again, J3 pinned to the placement)

- **SPI split reverted (D-J revised):** the FPGA team confirmed a shared bus is fine. Back to the two isolators of the 05:18 UTC save: U43 ISO7741FDWR and U44 ISO7741DWR. U49, U50, C132-C135, R98 and R99 are gone; [6], [10] and the cover are back to ISO_SCLK / ISO_MOSI / ISO_MISO / ISO_CS_DAC / ISO_CS_ADC / ISO_CS_ADC2. Everything else in entry b stays: review repairs, BoM fields, HV jumpers, design rules, PCB font.
- **J3 / J5 stay 2x13 on the Red Pitaya E1 pin-out, re-pinned for the board as placed** (J3 pin 1 down on the left edge, odd row facing the isolators): 1-2 +3V3_FPGA, 5 SPI_MISO, 7 SPI_CS_DAC, 9 SPI_CS_ADC2, 11 SPI_CS_ADC, 12 FAULT_N, 13 SPI_SCLK, 15 SPI_MOSI, 17 ENABLE, 25-26 GND; J5 has the same pins with ISO_ nets and ISO_GND (1-2 NC). Pins 17 ... 5 run top to bottom in the order of U43 A-D then U44 A-D, so the FPGA side routes on F.Cu without a via or a crossing; FAULT_N leaves the back row between pins 11 and 13. Pins 3 / 4 (Red Pitaya external trigger in / trigger out) and the other DIO_N lines are free. FAULT_N reaches J3 for the first time.
- **Isolator channels re-ordered to match:** U43 A ENABLE, B MOSI (was SCLK), C SCLK (was MOSI), D FAULT_N; U44 A CS_ADC (was CS_DAC), B CS_ADC2 (was CS_ADC), C CS_DAC (was CS_ADC2), D MISO. The chip selects now leave U44 in the order of the converters on the board (U41, U42, U40). Default states unchanged: ENABLE / SCLK / MOSI low, chip selects high. U43 `Alternate` corrected: ISO7742F does not fit (three forward channels used).
- [5] notes D1-D4, L3, M1, M2 rewritten for the bus and the pin order; J3 / J5 descriptions say 2x13; [10] note D1 and the U42 field: CS_ADC2 on J3 pin 9. Net classes as before entry b (SPI_ISO on the shared ISO_* names); unconnected J3 pins in FPGA_ISO. `.kicad_dru` barrier comment: two isolators.
- BoM regenerated: `Manufacturing/Assembly/STIM_Rev1_BoM_2026-11-18.csv`, 187 references, 64 lines.
- Checks (kicad-cli 10.0.6): ERC 0 errors, 1 warning (U40 VSS read as a ground pin, false positive). Netlist against the 05:18 UTC save: 0 mismatches, the same 183 parts; only J3 / J5 / U43 / U44 pins move and FAULT_N / ISO_FAULT_N gain J3 / J5 pin 12; the new nets are the unconnected J3 / J5 pins. Every schematic symbol keeps the UUID path of its footprint on the 06:31 board, so Update PCB keeps the placement. Pre-edit files: local backup `2026-11-18c_pre-spi-revert`. Schematic PDF re-plotted.
- PCB not updated: Update PCB from Schematic deletes U49, U50, C132-C135, R98, R99 (tick "delete footprints with no symbol") and re-nets the J3 / J5 / U43 / U44 pads.

### Changed (2.1.0-dev, 2026-11-18 b, one SPI port per converter, J3 2x13, review repairs, BoM, design rules, PCB font)

- **SPI split (D-J).** One isolated SPI port per converter instead of one bus with three chip selects. [5] rebuilt: U43 ISO7741FDWR (default low) is the control isolator (A ENABLE, B SPARE1, C unused on both sides so an ISO7742F drops in, D FAULT_N back); U44 (DAC U40), new U49 (ADC 1 U41) and new U50 (ADC 2 U42) are ISO7741DWR (default high) with A SCLK, B MOSI, C CS forward and D MISO back. New parts: U49, U50, C132-C135 (100 nF at each VCC pin), R98 / R99 (100k MISO pull-ups, as R95). FPGA-side nets SPI_DAC_* / SPI_ADC1_* / SPI_ADC2_*, ENABLE, FAULT_N, SPARE1; board-side nets ISO_DAC_* / ISO_ADC1_* / ISO_ADC2_*, ISO_ENABLE, ISO_FAULT_N, ISO_SPARE1. Hierarchical labels renamed on [6] and [10]; cover pins and wires redrawn (block positions kept, [10] block resized).
- **J3 / J5: 2x8 -> 2x13 IDC, pin for pin the Red Pitaya E1 header**: 1-2 +3V3_FPGA, 3 SPARE1, 4 nc, 5-8 DAC SCLK / MOSI / MISO / CS, 9-12 ADC 1, 13-16 ADC 2, 17 ENABLE, 18 FAULT_N (new on the connector), 19-24 nc, 25-26 GND. J5 is the board-side twin (1-2 nc, 25-26 ISO_GND). Part On Shore 302-S261 (DigiKey ED10526-ND) / BOOMELE C9040; new footprint `IDC-Header_2x13_P2.54mm_Vertical`, symbol `Conn_02x13_Odd_Even`. `../../ICD_J3.md` rewritten. **One board now uses 14 of the 16 E1 DIO lines: a second board on the same Red Pitaya does not fit pin for pin (ICD question 3).** A joint bus is made in the FPGA, not in the cable: each MISO is a push-pull isolator output.
- **Review repairs.** Cover: stray VMID_REF sheet pin on [11] removed (the net never left the sheet; it is a local label and TP29). JP1 / JP2 / JP4 / JP5 / JP6 moved from 2.54 mm headers (0.84 mm pad gap, up to 210 V across JP4-JP6 when open) to the new footprint `PinHeader_1x02_P5.08mm_Vertical`. Seven dangling SPICE model references removed (D1-D4, D9, Q1, Q2: the model files are not in this project; D3 / D4 / D9 named BZX84C6V2): `Sim.*` fields dropped, parts excluded from simulation, ERC warnings 8 -> 1. Stale VMID figures in the U41 / U42 notes corrected to 2.55 V. Overlapping field text moved on [10] (C114, C127) and [7] (TP13). [12] revision-history column for this revision filled.
- **Limiter: not removed, on hold (D-K open).** M1 / M2 / RLIM1 stay DNP with JP4 as the bypass until the limit precision question is decided.
- **BoM consolidated**: `Manufacturing/Assembly/STIM_Rev1_BoM_2026-11-18.csv`, 64 lines, 195 references, with LCSC / JLCPCB and DigiKey.ca numbers and the stock read on 2026-11-18. Part changes from the stock check: D5 SMBJ100CA-13-F (Diodes, out of stock) -> Littelfuse SMBJ100CA C1972909; R30 / R32 66.5k UNI-ROYAL (100 left) -> Yageo RC0603FR-0766K5L C137691; LCSC numbers filled or corrected on the 1 uF 0603 caps, D3 / D4, D9, D10 / D11, R51, R91, R93, R96 and the four LDOs (TPS7A4901DGNR C16430, TPS7A3001DGNR C33835). `Alternate` field added on U43 (ISO7742FDWR), U48, U32, J1, J2 / J4, J3 / J5. Open sourcing flags are in the CSV `Flags` column: D9 BZX84C36LT1G 20 pcs at LCSC; U32 85 pcs (and pin-out M1 still open); U48 AQY414SX DigiKey only; INA149, OPA4192, TPS7A49 / 30 and ISO7741 at 0 on DigiKey.ca (LCSC only today). DigiKey stock was read for the ICs and connectors only: passives, diodes, transistors, fuse and LM4040 are marked "DigiKey not checked".
- **Design rules** (`STIM_Rev1.kicad_dru` rewritten, `.kicad_pro` constraints). JLCPCB capabilities page read 2026-11-18: board minimums track / space 0.127 mm (fab 0.09), via 0.6 / 0.3 mm, annular ring 0.15 mm, hole to copper 0.3 mm, hole to hole 0.5 mm, copper to edge 0.5 mm, silk 0.15 mm line / 1.0 mm text / 0.15 mm to pads, mask web 0.1 mm; net-class vias 0.7 / 0.3 mm. HV by the IEC 60664-1 voltage-block method with an IPC-2221B cross-check, functional insulation, pollution degree 2, material group IIIb (laminate CTI not confirmed), x1.2 fab tolerance: 220 V pairs (+HV to -HV, rail to output) clearance 1.5 mm / creepage 2.7 mm; 110 V pairs (HV or output to ISO_GND and LV) 1.5 / 1.8 mm; same-rail net to net 0.8 mm; inner layers 0.5 mm; FPGA barrier 7.0 mm. The old file had 1.5 mm for everything: creepage is new. Creepage in KiCad is tested per net pair, so the parts whose own land pattern sets the distance (Q1 / Q2 DPAK 2.0 mm, R2 / R5 / RB1 / RB2 1206) have net-pair rules; U2 INA149 pins 1-2 and 3-4 (0.67 mm, <= 110 V, the SOIC-8 package) are to be marked as DRC exclusions once placed. Table and sources are in the file header. Net classes: SPI_ISO patterns follow the new ISO_* names; SPARE1 and the unconnected J3 / isolator side-1 pins are in FPGA_ISO.
- **PCB text font**: every text in `STIM_Rev1.kicad_pcb` (2000) and in the 36 footprints of `lib/lib_fp` set to JetBrains Mono ExtraBold (was JetBrains Mono + bold on 843, KiCad stroke font on the rest); `(bold yes)` and the cached glyph outlines dropped so KiCad redraws them (file 12.7 MB -> 1.0 MB). Nothing else in the board file was touched. The font file is in `~/Library/Fonts`: another machine needs it installed too. DRC `text_thickness`: at 1.0 mm silk height 95 references have strokes under 0.15 mm, at 1.2 mm 36 (the 6 / 8 junctions).
- Checks (kicad-cli 10.0.6): ERC 0 errors, 1 warning (U40 VSS on -9V read as a ground pin, false positive). Netlist against the 05:18 UTC save by design intent (`expect.py`): 0 mismatches; the only new single-pin nets are the unconnected J3 / J5 pins, U43 INC / OUTC and U49 / U50 EN1. DRC on the unplaced board with the new rules: rule set loads, HV exceptions behave; placement findings not reviewed (layout is WIP). Pre-edit files: local backup `2026-11-18b_pre-spi-split`. Schematic PDF re-plotted.
- PCB not updated: Update PCB from Schematic adds U49, U50, C132-C135, R98, R99, swaps J3 / J5 to 2x13 and JP1 / JP2 / JP4 / JP5 / JP6 to 5.08 mm, and renames the SPI nets (tick "replace footprints with those specified by symbols").
- Open: board outline (proposal 160 x 100 mm, or 100 x 100 mm to stay in the low-price tier); J4 electrode connector (4 mm sheathed jacks Cal Test CT3151SP-2 / -0 as the bench option, footprint not drawn); the 5.08 mm jumper headers have no MPN yet.

### Changed (2.1.0-dev, 2026-11-18, VBAT input, U32 WRA1212S-3WR2, [5] re-laid out, net colours)

- Input: J2 takes the 3S pack (VBAT, 9.0-12.6 V, after the power board's BMS, fuse and switch) instead of +12 V (D-I). Net and power symbol +12V_IN -> VBAT on [3], [4], [9] (library, notes, fields, AUX12 net-class pattern); J2 value VBAT_IN 3S 2P 5.08mm; TP7 value VBAT. The power-team ask is row P6 of `../../PWR_Rev1/README.md`.
- [3] U32 A1212S-2WR3 (10.8-13.2 V in, unregulated) -> WRA1212S-3WR2 (YLPTEC C5369658, Mornsun copy): 9-18 V in, starts at <= 9 V, regulated +/-12 V +/-125 mA, 3 W, SIP-8 22.0 x 9.5 x 12.0 mm [DS]. New symbol with the same pin positions (left VIN 2 / CTRL 3 / GND 1, right +VO 6 / 0V 7 / -VO 8, NC 4 / 5 hidden) and footprint `Converter_DCDC_WRA_S-3WR2_SIP-8_P2.54mm` (pads 1-8, no 3D model). CTRL open (= on) with a no-connect flag. **Pin-out and pin-row offset are [ASSUME] (Mornsun SIP-8 convention): review M1 stays open; check the YLPTEC drawing before the order.** A1212S-2WR3 stays in the library. Note D1 rewritten; D1 / L1 moved under the frame (L1 sat on the title block).
- [4] note D1 and U46 / U47 dissipation at 12.6 V (0.11 / 0.23 W); [9] note D2: LED string ~4-9 mA over 9.0-12.6 V [H] (AQY operate <= 3 mA).
- [5] re-laid out, no net change: three frames (J3 + test points | isolators | J5 / JP7 and pull-ups) centred on the sheet; tints for the two domains (teal FPGA side, blue board side) split at the U43 / U44 barrier; one header per side; notes in one column per kind (D, L, M) under the frames, sized so none overflows (D3 and L2 did); R86 moved 7.62 mm left (its value ran into R95); colour key under the notes.
- Net classes (`.kicad_pro`): new SPI_ISO (navy, Default PCB rules, wire width as FPGA_ISO) on /ISO_SCLK, /ISO_MOSI, /ISO_MISO, /ISO_CS_DAC, /ISO_CS_ADC, /ISO_CS_ADC2, /ISO_ENABLE, */ISO_EN2, */ISO_FAULT_N; +5V / +3V3 into LOGIC5 (olive; its PCB track width is 0.4 mm, Default was 0.2). Cover file untouched; its ISO_* wires turn navy from the class.
- Checks (kicad-cli 10.0.6): ERC the same 8 warnings. Netlist against the 2026-11-18 01:40 save: same 187 parts and 119 nets with the same pins once U32's pins are mapped (old 1 / 2 / 4 / 5 / 6 -> new 2 / 1 / 8 / 7 / 6) and +12V_IN is read as VBAT; the only new nets are U32 pins 3-5, unconnected. Pre-edit files: local backup `2026-11-18_pre-spi-relayout`. Schematic PDF re-plotted.
- PCB not updated: Update PCB from Schematic swaps U32 to the SIP-8 footprint, renames +12V_IN -> VBAT and applies the new net classes.

### Changed (2.1.0-dev, 2026-11-17, page re-cut, ground names, rail symbols)

- Pages renumbered by position on the cover, top left to bottom right, cover = 1: [3] HV input -> [2]; [4] -> [3] Aux Input & +/-12 V Module; [13] -> [4] LDO Rails; [5] FPGA + [10] SPI isolator -> [5] FPGA J3 & SPI Isolator; [11] DAC -> [6]; [6] clamp -> [7]; [7] pump -> [8]; [8] output -> [9]; [12] ADC -> [10]; [9] sense -> [11]; [2] revision history -> [12]. Sheet references in notes and symbol fields follow; the entries below keep the old numbers.
- Grounds: board GND -> ISO_GND (triangle), FPGA-side GND_FPGA -> GND (three-bar symbol) on every sheet, in the symbol library, notes and fields. TP10-TP12 and TP41 values ISO_GND, TP35 GND. Net classes: GND -> ISO_GND (patterns ISO_GND, */ISO_GND); FPGA_ISO patterns GND, */SPI_*, */ENABLE (the SPI nets now live on [5]). `.kicad_dru` comments only; no rule names a ground net.
- Rail symbols (+/-HV, +/-HV_IN, +12V_IN, +/-12V, +/-9V, +5V, +3V3, +3V3_FPGA) drawn as a bar instead of an arrow.
- [3] keeps J2, U32, C38 and the +12V_IN / +/-12 V / ISO_GND test points (TP10-TP12 now at 12.7 mm pitch). U30 / U31 with R30-R33, C32-C37, the PWR LED (R62, D8) and TP8 / TP9 moved to [4] (now A3) beside U46 / U47; the LDO inputs are +12V / -12V power symbols (#PWR377, #PWR378) instead of a wire from U32. One layout note L1 covers all four LDOs; the old [13] M1 is M2.
- [5]: J3 and its two PWR_FLAGs moved in from the FPGA sheet; SPI_* / ENABLE are local labels; +3V3_FPGA and GND power symbols (#PWR379, #PWR380) replace the J3 ports. The FPGA sheet's notes D1 / L1 / M1 are D4 / L3 / M2. `interface-fpga.kicad_sch` is out of the hierarchy (still on disk: delete it with the commit).
- Cover: block positions as Weymen drew them. [5] block and its +3V3_FPGA / GND_FPGA symbols deleted; every sheet pin rewired with the HEAD label names; [5] -> [6] ISO_SCLK / ISO_MOSI / ISO_CS_DAC run straight across ([5] ISO pins re-ordered, [6] inputs moved 1.27 mm); +9V / -9V pins moved from [3] to [4].
- ISO_GND labels are longer than GND: duplicate labels hidden on #PWR031, #PWR039, #PWR340, #PWR353; #PWR318, #PWR334, #PWR338, #PWR347, #PWR351 label moved 1.27 mm.
- PCB (WIP, not reviewed): nets GND -> ISO_GND and GND_FPGA -> GND renamed in one pass, zones GND_PLANE -> ISO_GND_PLANE and GND_FPGA_PLANE -> GND_PLANE; footprint paths of the 17 moved parts (U30, U31, R30-R33, C32-C37, R62, D8, TP8, TP9, J3) and every sheet name updated so Update PCB keeps their placement. Silkscreen texts "GND" / "GNDF" left as drawn.
- Checks (kicad-cli 10.0.6): ERC 0 errors, the same 8 warnings as 2026-11-16. Netlist against the 2026-11-16 export: same 187 parts and 119 nets with the same pins; only net names (GND, GND_FPGA, sheet prefixes, SPI nets now under [5]) and the five test-point values change. DRC parity on the edited board: the 153 net conflicts are those renames plus the 2026-11-16 changes; 7 footprints to add (D9, D10, D11, R96, R97, TP41, U48). Pre-edit files: local backup `2026-11-17_pre-restructure`.
- Open: on the cover, [9], its RET_SHUNT / V_ELEC_DIV / VMID labels and three notes sit past the right edge of the A3 frame.

### Changed (2.1.0-dev, 2026-11-16, pre-order fixes from `../../REVIEW_2026-11-15.md`)

- [6] RG3 DNP: U3 is a unity buffer (G = 1) for the AD5761R +/-5 V range (review M2; closes the ICD_J3 "DAC range vs RG3" item). D3 / D4 BZX84C6V2 -> BZX84C7V5: the C6V2 sat at its knee at the 5 V full scale; the clamp ceiling is now 7.5-8.7 mA (S2). TP13 DAC_CMD bare pad -> Keystone loop, plus a new TP41 GND loop (#PWR376) beside it: generator input when R97 is lifted (M3). Notes D1, D2, M1 updated.
- [11] R97 0 Ohm 0603 (UNI-ROYAL 0603WAF0000T5E, LCSC C21189) between U40 VOUT and DAC_CMD (M3). U40 note: VDD / VSS are +/-9 V (was +/-12 V). Note D1 updated.
- [7] D9 BZX84C36 (SOT-23), anode Q1_BASE, cathode Q2_BASE: holds U1 / U2 at ~35 V [N] if JP1 / JP2 are left closed above +/-50 V (65 V without it) (M5). C40 100n 50 V 0603 -> 100n 250 V 1206, the C1 part, LCSC C282822 (S3). JP1 / JP2 notes and MISC NOTE M1 give one rule: close only at <= +/-50 V. Note D2: compliance without the Darlington is hFE-dependent [H].
- [8] U48 AQY414S (PhotoMOS 400 V Form B, same SOP-4 footprint as U4 / U5) + R96 100k 200 V 1206 from I_SENSE to GND: output park while ENABLE is low (M4; G3 [N]: enable dump 37 mA -> 0.03-0.95 mA). Its LED is the fourth in the U4 / U5 string (local labels PMOS_LED_M1 / PMOS_LED_M2), ~8 mA [H]. New library symbol AQY414S (normally closed contact). Notes D2, D3 updated.
- [9] R51 14.7k -> 6.04k: VMID 1.658 -> 2.554 V, the middle of the ADS8689 0-5.12 V range; I_RETURN span +/-12.7 mA (S1). Notes D1, D3 and the R50 / R51 notes updated. Firmware takes the new VMID offset (ICD_J3).
- [3] D10 / D11 S2J (600 V 2 A, SMB) reverse-polarity shunts across C2 / C3 after F1 / F2 (S4). New library symbol D (rectifier, pin 1 = K to match D_SMB pad 1). C2 / C3 fields moved left of the parts. MISC NOTE M1 updated.
- [13] U47 note: the removed U45 is no longer listed.
- Not changed: U32 pin-out (review M1) is still unverified. The symbol has pin 1 = +VIN; Mornsun's SIP drawings put GND on pin 1. Check the YLPTEC drawing (LCSC C5369434) before the order.
- LCSC numbers opened by this change: D3 / D4 BZX84C7V5LT1G, D9 BZX84C36LT1G, D10 / D11 S2J, R51 6.04k 0603, R96 100k 1206, U48 AQY414SX.
- Edited as text (KiCad closed), backup of the pre-edit files in `_superseded_2026-11/kicad/pre-fix_2026-11-16/` (local). Checked with kicad-cli 10.0.6 (macOS): ERC 0 errors, 8 warnings (7 simulation-model library paths, D9 inheriting D3's, and 1 ground_pin_not_ground; the 2026-11-15 run had 6 + 1). Netlist diff against the 2026-11-15 export: only these nets change: +HV + D10, -HV + D11, GND + D10 / D11 / TP41 / U48, I_SENSE + R96, Q1_BASE / Q2_BASE + D9, DAC_CMD split by R97, the U4-U5 LED net split by U48, new Net-(U48-OUT1). 187 netlist components (was 180). Schematic PDF re-plotted. **PCB not updated:** run Update PCB from Schematic (7 new footprints; C40 0603 -> 1206 and TP13 pad -> loop; RG3 DNP).

### Changed (2.1.0-dev, 2026-11-12, compact re-placement; unrouted)

- Outline 138 x 100 -> **100 x 74 mm** (-46 % area). Corners filleted R4 concentric with H1-H4 (M3, 3.4 mm NPTH, unchanged footprint). Scripts: `tools/pcb_place_2026-11-12/` (`place.py`, `finish.py`, `sch_testpads.py`; record only, do not re-run over a routed board). Picture: `Documentation/rev1_placement_2026-11-12.png`. The 2026-11-10 board is kept in `STIM_Rev1-backups/` (gitignored).
- Floorplan: LV supplies along the top left (rail test pads in one labelled column on the left edge), DAC top middle, ADCs under it, read-back amplifier U22 / VMID reference below them; HV input top right; pump under the HV input; PhotoMOS switches aligned with J4 pins at the right edge, limiter and bypass jumpers under them. FPGA island moved to the bottom left; the barrier is now L-shaped (vertical leg x = 19 mm through U43 / U44, horizontal leg y = 30 mm above the island, 7.1 mm both, rule area ISOLATION_BARRIER on all copper layers). The J3 pin legend sits in the copper-free horizontal leg.
- Howland pump laid out after TI SLYY054 Fig. 4: MJD340 Q2 above the INA149 with its emitter leg on pin 7 (V+), MJD350 Q1 below with its emitter leg on pin 4 (V-), collector tabs facing out into the +HV (top) and -HV (bottom) copper; bias string in one column to the right, top to bottom R1 R2 R3 D1 [R7 at PUMP_OUT] D2 R4 R5 R6, 3.3 mm row pitch wherever an HV_POS / HV_NEG pad sits over an HV_OUT pad (1.75 mm pad + 1.5 mm rule); second column JP1, RB1 (vertical), U1, C40, C1, RB2 (vertical), JP2, oriented so the bench-bias nets face their own rail. U2 pins 2 / 3 (GND, DAC_BUF) exit to the left towards the buffer U3; Q2 base and Q1 base reach the column on opposite sides of the emitter legs, so one of the two base nets needs a B.Cu crossing when routing. SLYY054 has no layout figure; its layout guidance is DPAK transistors into PCB copper, no heat sinks, for HV safety.
- Collector copper, F.Cu + B.Cu mirror, filled with the HV clearances: +HV 228 + 340 mm^2, -HV 226 + 258 mm^2. **F.Cu alone is below the >= 300 mm^2 note on Q1 / Q2**; F + B passes only once stitching vias are routed (DRC flags the B.Cu mirrors as isolated until then). Open, decision for Weymen: does the note mean one layer or the total? 300 mm^2 on F.Cu alone costs roughly 5-6 mm of board height.
- V_ELEC divider R20A1 / R20B1 / R21 in one line (STIM | VDIV_MID | V_ELEC_DIV | VMID) so the HV_OUT and LV ends never sit side by side; C21 beside R21.
- Layers: In2.Cu renamed PWR -> GND2 (type power). In1 and In2 are both solid GND (zone GND_PLANE, whole board) with GND_FPGA (zone GND_FPGA_PLANE) on the island only. Board setup copper-to-edge clearance 0.3 -> 0.5 mm (`STIM_Rev1.kicad_pro`, `min_copper_edge_clearance`), so every pour is pulled back 0.5 mm.
- Test points: loops kept only where a scope hook is needed: GND clips TP10 (pump), TP11 (supplies), TP12 (output / read-back); TP14 ISO_ENABLE (trigger); TP16 DAC_BUF, TP17 PUMP_OUT, TP19 / TP20 bootstrapped PUMP_V+ / PUMP_V-; TP23 ELECTRODE_STIM, TP25 RET_SHUNT; TP27 I_RETURN_ADC, TP28 V_ELEC_ADC. The other 26 (TP2, TP4-TP9, TP13, TP15, TP18, TP21, TP22, TP24, TP26, TP29-TP40) are now `STIM_Rev1:TestPoint_Pad_D1.2mm` (new footprint in the project library: 1.2 mm SMD pad, 2.2 mm courtyard), in_bom / in_pos_files off, Description "test pad 1.2 mm (bare copper)". Changed in the schematic too, so Update PCB keeps them. TP30 / TP39 share nets with TP27 / TP28 (candidates to delete: decision for Weymen).
- Silkscreen redrawn: net names beside every test point (references on F.Fab), terminal-block pin names on the block bodies, J3 pin legend in the copper-free barrier leg, HV triangles at the HV input and over the -HV collector copper, ESD mark, title. 18 references found no free silkscreen spot and are on F.Fab only (JP4, JP5, C32, C37, C40, C102, C103, C107, C108, C110, C117, C119, C120, C127, C128, R20A1, RB2, RLIM1).
- DRC (kicad-cli 10.0.6, macOS, project rules loaded): 0 courtyard overlaps; 5 errors, the same 5 as on the 2026-11-10 board under the same rules: JP6 RET_SHUNT to ELECTRODE_RET 0.84 mm (open item, 2.54 mm header) and U2 pins 1-2 / 3-4 creepage 0.67 mm (the intra-package U2 exception in the .kicad_dru does not stop the creepage check on this build; the INA149 pin pitch is fixed). No new HV clearance, creepage or isolation-barrier errors. Warnings: 2 isolated copper (B.Cu collector mirrors), JetBrains Mono stroke weight, a few silkscreen clearances; 340 unrouted. Schematic parity: only empty Description fields on the sheet 10-13 parts from the 2026-11-10 sync script (F8 fills them). ERC unchanged by the test-pad edit (41 unresolved drawing-sheet variables on the macOS install + the known U40 VSS warning; same on the pre-edit files).
- Script note: `pcbnew.SaveBoard()` rewrites the `.kicad_pro` beside the output board; a board loaded without its project file writes one back with no net classes. Both scripts now refuse to run without the net classes loaded.

### Changed (2.1.0-dev, 2026-11-10, PCB synchronised and placed; unrouted)

- PCB brought up to the 2026-11-09 netlist by script (kicad-cli has no Update PCB from Schematic): 61 footprints added, J3 2x5 -> 2x8, QD1 / QD2 / D1B1 / D2B1 / JP3 / TP1 / TP3 removed, nets renamed. 180 schematic footprints + 3 board-only silkscreen symbols. Footprint paths are the schematic UUIDs, so F8 in KiCad should report no changes: run it once to confirm.
- Outline 138 x 100 mm (was 100 x 70; above the 100 x 100 promo tier), 4 layers, everything on the top side. FPGA island (J3, TP34 / TP35 / TP38, C100 / C102) left of a full-height barrier at x = 22 mm; U43 / U44 are the only parts across it. Rule area ISOLATION_BARRIER, 7.1 mm, no tracks / vias / fills on all four copper layers. In1 ground plane split into GND_FPGA and GND.
- LV power top left, HV input top right, pump under the HV input, output and J4 bottom right, read-back and converters in the middle. Existing groups moved as groups (aux + LDOs, clamp / buffer, output); in the HV input group C2 / C3, R23 / R24 and TP2 / TP4 traded places (+HV and -HV crossed over) and the fuses / shunts moved 0.6 mm outwards (fused-rail pad to the C2 / C3 GND pad was 1.0 mm against the 1.5 mm rule).
- F.Cu pours Q1_COLLECTOR_-HV and Q2_COLLECTOR_+HV, 315 mm^2 each (note on Q1 / Q2: >= 300 mm^2).
- `.kicad_dru`: U46 / U47 added to the fine-pitch LDO exception; `(layer outer)` on "HV to LV creepage" (it fired on the In1 plane antipads); new rule "Isolation barrier FPGA to board" 7.0 mm with netclass FPGA_ISO in the project file. 7.0 mm is the land-pattern gap, not an insulation rating.
- Silkscreen in JetBrains Mono: barrier lines, FPGA / board side, J3 and J5 pin legends, J1 / J2 / J4 pin names, net name beside every test loop, jumper functions, two high-voltage triangles, ESD mark, title, JLCJLCJLCJLC order-number spot. Footprints Symbol_HighVoltage_Triangle_6x6mm_SilkScreen and ESD-Logo_6.6x6mm_SilkScreen copied into the project library.
- DRC (kicad-cli 10.0.7): 0 courtyard overlaps; open: JP6 pin 1 RET_SHUNT to pin 2 ELECTRODE_RET 0.84 mm against the 1.5 mm HV-to-LV rule (2.54 mm header; decision for Weymen), 3 silkscreen clearances of 0.08-0.14 mm, the JetBrains Mono stroke-weight warnings (same class as before), 336 unrouted connections.
- Scripts kept for the record in `tools/pcb_place_2026-11-10/` (do not re-run over a routed board). Picture: `Documentation/rev1_placement_2026-11-10.png`.

### Added (2.1.0-dev, 2026-11-09, CPEN review of the SPI interface)

- [10] R95 100k 0603 (same part as R86, LCSC C25803) pulls ISO_MISO up to +3V3, with #PWR374 and a local ISO_MISO label beside R86 in the "Spare reverse channel FAULT_N and MISO pull-ups" frame. CPEN asked for a MISO pull-up: between frames U40 SDO and U41 / U42 SDO-0 are all high-Z (SDO leakage +/-1 uA [DS AD5761R]; "SDO-x pins go to tri-state when CS is high" [DS ADS8689]), so the ISO7741 input IND sees an open node. The ISO7741 function table treats an open input as the default state (high for the non-F part) [DS], so the pull-up is belt and braces; it also defines J5 pin 7 in bypass. Note D3 extended. 176 references now.
- Not changed, answered to CPEN (see `02_rev1_channel/ICD_J3.md` 2026-11-09): no RESET or LDAC line on J3. One DAC per board, LDAC tied low = "DAC register is updated when the input register is updated" [DS AD5761R pin 11]; RESET, CLEAR, LDAC have internal pull-ups [DS] (R80 / R81 keep the nets probe-able); hardware RST on the ADS8689 "can be tied to DVDD" in the standard SPI configuration [DS 7.4.2.1, Figure 7-25] and is pulled up by R85. Both parts have software resets over SPI (AD5761R software data / full reset, DS p. 32-33; ADS8689 RST_PWRCTL_REG 04h with WKEY 69h). A hardware RESET_N / LDAC_N pair needs a third isolator and a 2x10 J3: Rev 2, `03_safety_plan/parking-lot.md` 2026-11-09.
- Checked with kicad-cli 10.0.7 on Windows: ERC 0 errors, 7 known warnings; netlist diff vs the 2026-11-08 export = R95 added to /ISO_MISO and +3V3, nothing else. Update PCB from Schematic still pending.

### Changed (2.1.0-dev, 2026-11-08, power-rail simplification)

- +/-12V is no longer a load rail: it now only feeds the +/-9V LDOs U30 / U31 (U32 -> C32 / C35, TP5 / TP6). Datasheet basis: AD5761R bipolar ranges need VDD 4.75-16.5 V, VSS -16.5-0 V, with 1 V of output headroom for specified performance (+/-5 V and +/-3 V fit on +/-9V; the unused +/-10 V range is specified at +/-11 V). OPA4192 runs from +/-2.25 V to +/-18 V. On +/-9V a saturated U22 stays inside the ADS8689's +/-11 V input absolute max with AVDD floating.
- [11] U40 VDD (pin 8) +12V -> +9V, VSS (pin 6) -12V -> -9V; C107 / C108 / C109 / C110 move with them. Note D2 updated.
- [9] U22 V+ (pin 4) +12V -> +9V, V- (pin 11) -12V -> -9V; C94 / C95 move with them.
- [8] D6 OUT EN / PhotoMOS LED string anode +12V -> +12V_IN (same nominal 12 V, RLED1 unchanged).
- [7] TP20 value corrected to PUMP_V- (it sits on PUMP_V-, the value read PUMP_V+).
- [4] Note D1 updated (-12 V load now ~9 mA, all through U31). +/-9V load is now ~14 mA / ~9 mA (U3, U22, U40, LM4040 bias, PWR LED, feedback dividers), well inside the TPS7A4901 150 mA rating (U31 TPS7A3001 dropout is specified up to 200 mA).
- Netlist diff vs the 2026-11-08 capture: 11 pin moves (listed above), no other net changes. Update PCB from Schematic not yet run.
- Checked with kicad-cli 10.0.7: ERC 0 errors, 7 warnings (the 6 missing simulation-model libraries, and "VSS not on a ground net" on U40, which is correct: VSS = -9V). Exported netlist: +12V = U32.6, U30.5/8, C32, TP5; -12V = U32.4, U31.5/8, C35, TP6; +9V and -9V now also carry U22, U40 and their decoupling; D6 sits on +12V_IN. R73.2 is on /VMID with U22.13/14 (the local and hierarchical VMID labels on [9] join, so the adder isn't open).
- [11] Note D2 box height 17 -> 19 mm: the longer text pushed its last line below the box edge.
- Documentation: `Documentation/rev1_block_diagram.pdf/.png` (team block diagram: power tree, command and read-back datapath, part numbers, supply currents tagged [DS]/[H]), generated by `tools/block_diagram_rev1.py` from the netlist and design notes. Re-run the script after schematic changes.

### Added (2.1.0-dev, 2026-11-07, revised 2026-11-08)

- [11] DAC: U40 AD5761RBRUZ (16-bit, +/-5 V range on VDD/VSS = +/-12 V, internal 2.5 V reference, DVCC = +3V3). LDAC to DGND; CLEAR / RESET / ALERT pulled up by R80-R82 10k (TP33 ALERT); C106 10 nF on VREFOUT (TP32); C107-C111 decoupling. SDO shares ISO_MISO with the ADC (tri-state while SYNC high). DAC_CMD +/-5 V means RG3 on [6] DNP (G = 1); open decision: range +/-3 V with RG3 fitted instead.
- [12] ADCs (decision 2026-11-08): two ADS8689IPWR (16-bit SAR, range 0-5.12 V, internal 4.096 V reference, AVDD = +5V, DVDD = +3V3), U41 on I_RETURN_ADC (CS = ISO_CS_ADC, J3 pin 11) and U42 on V_ELEC_ADC (CS = ISO_CS_ADC2, J3 pin 15). I and V sampled in the same instant, no analog switch in the path, same driver twice. Per ADC: 10 nF on AIN, 10 uF on REFIO, 1 uF + 10 uF on REFCAP, 1 uF + 10 uF on AVDD, 1 uF on DVDD (C112-C119, C126-C131), TP on the input and the reference (TP30/TP31, TP39/TP40); shared RST pull-up R85. VMID_REF is a DC constant: measured once on TP29 [9], no longer wired to [12] (NC on the cover). The 2026-11-07 draft (one ADS8689 + CD74HC4052 mux, GPO / GPIO selects, R83/R84) is withdrawn. DVDD could be 5 V [DS], 3.3 V is kept so the SPI stays at Red Pitaya levels for the J5 bypass.
- [10] Isolators (revised 2026-11-08, Weymen's ISO7741 table): two TI ISO7741 (3 fwd + 1 rev each, 5 kVrms, SOIC-16 DW, output enables). U43 ISO7741FDWR (default output LOW): ENABLE, SCLK, MOSI -> board, reverse channel = FAULT_N board -> FPGA (spare, ISO_FAULT_N pulled up by R86 100k, FPGA side on TP38 because J3 has no free pin). U44 ISO7741DWR (default HIGH): CS_DAC, CS_ADC, GPIO -> board, reverse = MISO. Chip selects on the default-high part so nothing is selected or driving MISO when the FPGA side is unpowered; ISO_ENABLE falls low when J3 is unplugged. Side 1 from +3V3_FPGA / GND_FPGA, side 2 from +3V3; C100-C103 100 nF drawn at the VCC pins. TP34 +3V3_FPGA, TP35 GND_FPGA. Replaces the 2026-11-07 draft with three ISO7742 (U45, R87-R90, C104, C105 removed).
- [10] Bypass provision: J5 2x8 IDC (same part as J3) on the board side with the ISO_* nets on pins 3-15 and GND on the even pins (pin 1 NC); JP7 pulls EN2 of U43 and U44 low (side-2 outputs high-impedance) so the ribbon can move from J3 to J5 without removing parts. JP7 open by default.
- [13] Power - Converter Rails (new sheet, `power-converter-rails.kicad_sch`): U46 TPS7A4901 +5V (R91 32.4k / R92 10.0k, ADC AVDD) and U47 TPS7A4901 +3V3 (R93 17.8k / R94 10.0k, isolator side 2, ADC / DAC logic, mux), both from +12V_IN (raw J2 input, same GND) so U32's 2 W budget is untouched; C120-C125; TP36 +5V, TP37 +3V3. Same LDO as U30/U31: no new extended part type, LCSC number still open with U30.
- [5] J3 pin 15 is now SPI_CS_ADC2 (was NC): FPGA -> U44 -> ISO_CS_ADC2 -> U42 CS on [12]. Cover: [5], [10], [12] gained the SPI_CS_ADC2 / ISO_CS_ADC2 pins, [11] gained ISO_MISO, [12] lost VMID_REF, [13] added in the power row with +5V / +3V3 symbols.
- Library: symbols AD5761R, ADS8689, ISO7741, +5V, +3V3 (CD74HC4052 drawn on 2026-11-07, removed 2026-11-08); footprints TSSOP-16_4.4x5mm_P0.65mm, SOIC-16W_7.5x10.3mm_P1.27mm, SOT-223-3_TabPin2 (unused, kept for an AMS1117 fallback) and their STEP models copied from the KiCad 10 libraries into `lib/`.
- Sourcing snapshot (LCSC API and DigiKey Canada web, 2026-11-07/08) in `Documentation/sourcing_converters_isolators_2026-11-07.csv`. Open LCSC numbers: 32.4k, 17.8k 0603, 1 uF 0603 (TBD in the fields), 2x8 IDC header (J3 and J5), TPS7A4901.
- Decoupling is drawn at each IC pin in layout order (rail symbol -> bulk 10 uF -> 1 uF / 100 nF -> pin), not in side groups (2026-11-08).
- 175 references now (was 116 in the kicad-cli netlist): +59 (5 ICs: U40-U44, 2 LDOs, 9 resistors, 30 capacitors, J5, JP7, 11 test loops TP30-TP40). R83, R84 and the mux are gone; the R numbers are not reused. ERC with kicad-cli 10: 0 errors, 7 warnings (6 pre-existing missing simulation-model libraries, 1 "VSS not on a ground net" on U40 which is correct: VSS = -12V). PCB not yet updated: run Update PCB from Schematic.
- Sheets 10-13 were generated by `tools/gen_sheets_10-13_2026-11-07.py` (one-shot, kept for the record; do not re-run: the KiCad files are the source).

### Changed (2.1.0-dev, 2026-11-04)

- J3 [5] re-pinned for the SPI path: 2x8 IDC (Conn_02x08_Odd_Even, IDC-Header_2x08 footprint and STEP added to the project libraries; LCSC part still to pick, C225520 was the 2x5). 1 +3V3_FPGA, 3 SPI_SCLK, 5 SPI_MOSI, 7 SPI_MISO, 9 SPI_CS_DAC, 11 SPI_CS_ADC, 13 ENABLE, 15 spare GPIO (NC), even pins GND_FPGA. The analog pins (DAC_CMD, I_RETURN_ADC, V_ELEC_ADC, VMID_REF) are gone from J3: [11] drives DAC_CMD, [12] reads the [9] outputs. [ASSUME] isolator side 1 is powered from the FPGA over J3 (ICD_J3 said no power on J3: open decision). New power symbols +3V3_FPGA and GND_FPGA (FPGA side of the barrier); PWR_FLAGs on both at J3.
- [10] SPI isolator placeholder: ENABLE in (FPGA side) / ISO_ENABLE out (board side) added; ISO_ENABLE drives the PhotoMOS sheet [8] (its ENABLE port is unchanged). Six channels now.
- Power sheets [3] and [4] export their rails as hierarchical ports (+HV, -HV, +12V, -12V, +9V, -9V); the global power symbols for those rails sit on the cover. Other sheets still use the power symbols directly; GND stays global everywhere.
- Cover re-laid: row 1 power ([3], [4] with the rail symbols), row 2 FPGA [5] -> isolator [10] -> DAC [11], row 3 clamp [6] -> pump [7] -> limiter [8] -> sense [9] -> ADC [12]; isolation barrier drawn through [10]. Sheets 10-12 were off the A3 page. Every sheet pin is wired to a stub with a net label; same-name labels join the long nets (ISO_*, DAC_CMD, ISO_ENABLE).
- J3 photo removed from [5] (it showed the 2x5 part). PCB not yet updated: run Update PCB from Schematic (J3 footprint 2x5 -> 2x8).

### Added (2.1.0-dev, 2026-11-03)

- Sheets [10] Interface - SPI Isolator, [11] Interface - DAC Command, [12] Interface - ADC Read-back: ports only, no parts yet (hierarchical labels and a design note each; parts to be selected). Isolator: SPI_SCLK / SPI_MOSI / SPI_CS_DAC / SPI_CS_ADC in, SPI_MISO out on the FPGA side; ISO_SCLK / ISO_MOSI / ISO_CS_DAC / ISO_CS_ADC out, ISO_MISO in on the isolated side. DAC: ISO_SCLK / ISO_MOSI / ISO_CS_DAC in, DAC_CMD out. ADC: I_RETURN_ADC / V_ELEC_ADC / VMID_REF and ISO_SCLK / ISO_MOSI / ISO_CS_ADC in, ISO_MISO out. Placed as a third row on the cover (mounting holes and the note legend moved down to make room). J3 on [5] keeps its analog pinout until the parts are placed, so DAC_CMD has two sheet outputs until then.

### Removed (2.1.0-dev, 2026-11-03)

- Sheet 7 Darlington driver stage (D-05): QD2 MMBTA42 / QD1 MMBTA92 and the second-VBE diodes D1B1 / D2B1. Q2 / Q1 bases now sit directly on the R2-R3 / R4-R5 bias-string nodes with one BAS16 (D1 / D2) between each node's divider and PUMP_OUT. Nets QD2_BASE / QD1_BASE merge into Q2_BASE / Q1_BASE; BIAS_D1_D1B and BIAS_D2_D2B are gone; BIAS_D2B_R4 renamed BIAS_D2_R4. 122 references (89 parts) now. Footprints QD1, QD2, D1B1, D2B1 remain on the PCB until the next Update PCB from Schematic.

### Added (2.1.0-dev, 2026-10-28)

- R23, R24 200k 1 % 200 V 1206 HV bleeders across C2 and C3 (ELE-02): tau = 0.2 s, 50 mW at 100 V. These are the bleeders the 2.0.0 entry below credited to R60/R61; R60/R61 and D7 HV LIVE were never captured, and D7 stays out (the bleeders are the safety item).
- RF3 40.2k 0.1 % / RG3 10.0k 0.1 % (0603): U3 becomes a non-inverting stage, G = 1 + RF3/RG3 = 5.02 with RG3 fitted (Red Pitaya OUT1/OUT2 are +/-1 V, so +/-1 V -> +/-5 mA), unity with RG3 DNP (+/-5 V DAC). New net DAC_BUF_FB. RF3 LCSC C723489 (YAGEO RT0603BRD0740K2L).
- JP4 limiter bypass (I_SENSE to LIM_OUT), JP5 across U4 (LIM_OUT to ELECTRODE_STIM), JP6 across U5 (ELECTRODE_RET to RET_SHUNT): 2-pin headers. JP5/JP6 OFF by default; with ENABLE low an ammeter across JP5 is the stimulating-line current loop.
- TP13 on DAC_CMD (the sheet 6 probe note referenced it; it was missing from the capture). 29 test loops now.

### Changed (2.1.0-dev, 2026-10-28)

- F1, F2: Littelfuse 0451.500MRL (NANO2 451, 500 mA fast, 125 VAC/VDC, LCSC C142836), replacing the SST0500 placeholder (no DC rating). 125 VDC covers a rail-to-GND fault; a +HV to -HV short at +/-100 V can put 220 V across one fuse (open item, sheet 3 note D1). Check the 451 land pattern against Fuse_2410.
- M1, M2 and RLIM1 DNP at assembly: the DN2540s are paired and RLIM1 selected from an E96 kit at bring-up (R2). JP4 stays ON until then.
- Sheet 6 notes D1/D2 and the U3 note: with G = 5 the D3/D4 clamp no longer sets the command ceiling; U3 saturating at ~+/-9 V (~9 mA) does, with the limiter behind it.
- Field notes on R23, R24, JP4-JP6, M1, M2, RLIM1 corrected (they were copied from other parts). JP4 note: OPEN AT HV, never bypassed at +/-100 V. RG3 note: caution on the G = 5 command ceiling.
- Stale "BoM update: P4 row has ..." suffixes removed from 30 Note fields on all sheets (leftovers of the 156-part capture; TP13/TP15/TP16 named RAILOK/GATE). R21 note now points at R23/R24, not R60/R61.

### Removed (2.1.0-dev, 2026-10-28)

- JP3 current-loop header in series with the stimulating line (ELECTRODE_SW net). Its job moves to JP5 with ENABLE low.

### Changed (2.0.0-dev, 2026-10-25)

- Rev 1 cut to the analog path for bench bring-up (rev1-minimal-design-definition.md): HV input and fusing, clamp, buffer on the +/-9 V LDOs, Howland pump, DN2540 limiter, two PhotoMOS switches driven by ENABLE, TVS, current and electrode-voltage read-back for the FPGA ADC. 115 parts (was 156) at capture; 126 references at 2.1.0-dev (93 parts, 29 test loops, 4 mounting holes).
- FPGA connector J3 pinout: DAC_CMD, ENABLE, I_RETURN_ADC, V_ELEC_ADC, VMID_REF and grounds; no power.
- Rail shunts RSP/RSN 10 Ohm (current measurement; were 47 Ohm for the removed over-current trip).
- Descriptive net names (BLOCK_FUNCTION), values with tolerance / rating / size, every symbol and footprint in the project libraries, op amps drawn with their supply pins, power rails as power symbols, sheets left-to-right in stage order, top sheet unwired (sheet pins only).
- PCB: 4-layer JLCPCB JLC04161H-7628 stackup and cited HV design rules.
- Low-voltage input J2: one +12 V (+12V_IN) on a 2P 5.08 mm screw terminal; +/-12 V now made on the board (U32); +5 V removed, R50 (LM4040 bias) fed from +9 V and re-valued 5.1k (D-20).
- U1, U3: OPA171 -> OPA192 (KPI 1 passes without the zero calibration; D-21).
- AQY214S symbol: pins visible (they were hidden), datasheet link to LCSC C719755.
- 3D models stored in lib/3d_models and referenced through ${KIPRJMOD}; every footprint except the mounting holes has a body.
- Document formatting after the FoC Motor Controller and EPFL Xplore AMULET schematics: cover page with page index, view frames and notes; grey block frames with captions on every circuit sheet; Revision History page in dated columns. Root sheet UUID realigned so page numbers follow the [n] sheet titles.
- PCB and footprint text in JetBrains Mono (silkscreen bold); board set to embed its fonts.
- RLED1 931 -> 750 Ohm (D6 in series with the PhotoMOS LED string).
- Passives resized: 0603 by default; 0805 for R3/R4 (54 mW), R7/R70 (precision current set), RLIM1 (select on test) and the 10 uF 25 V MLCCs; 1206/2512 only for voltage or power (bias string, HV dividers, RLED1, rail shunts). One part per value spec, larger size wins (R21 -> 1206, same part as the R23/R24 bleeders). Every passive now has an LCSC part.

### Added (2.0.0-dev)

- Bench bias jumpers JP1/JP2 (41.2k across each half of the bias string) for +/-15..30 V bench supplies; current-loop header JP3 in the stimulating line (removed in 2.1.0-dev); 28 test loops (TP13 added in 2.1.0-dev); M3 mounting holes H1-H4; read-back stage (OPA4192: x20.1 on the return shunt, VMID adder, divider buffer, VMID buffer); CHANGELOG.md; Report/; U32 A1212S-2WR3 isolated DC-DC (12 V -> +/-12 V) with input capacitor C38 and its SIP-6 footprint; red indicator LEDs D6 OUT EN (PhotoMOS on) and D8 PWR (R62 15k), with LABEL fields printed on the silkscreen (D7 HV LIVE was planned but never captured).

### Removed (2.0.0-dev)

- +5 V rail and the -12 V / +5 V pins of J2.
- Over-current sense, return-mismatch trip, trip comparators, fault latch, POR, rail monitors, enable logic, parking switch U6, threshold ladders (all stay simulated in 03_sim/rev1.py for Rev 2).

## [1.0.0] - 2026-10-23

### Added

- Initial capture of the full Rev 1 channel (P5) from expected_netlist.csv and BOM.csv (P4): 14 sheets, 156 parts, 0 netlist differences, ERC clean.

## 2026-11-27 d: PCB, channels 2-4 replicated from channel 1
- `tools/pcb_blocks_2026-11-27/replicate_ch1.py <in> <out> R150`: CH2-4 footprint poses, tracks, vias and zones of the 32 per-channel nets copied from CH1 at 24 mm pitch (2 footprints moved, 176 -> 177 segments, 10 vias, 150 zones per channel).
- R150 not copied: its CH1 position (159.25, 59.5) repeated at 24 mm lands on R151/R251/R351 (+HV pad on -HV pad). R250/R350/R450 stay parked.
- DRC with parity: parity 0, shorts 0, courtyard overlaps 0, unconnected 499 (unchanged). Open: Q2_BASE via at (155.25, 64.25 + 24k) is 0 mm from zone ISO_GND_L2_L3 (rule 'HV inner layers' 0.3 mm), in all four channels.
- Backup: `_backup_2026-11-27/before_replicate_ch1`.

## 2026-11-27 e: PCB arrangement candidates (new files, live board untouched)
- `STIM_Rev1_arrange_A/B/C.kicad_pcb` (+ .kicad_pro/.kicad_dru copies). Built by `tools/pcb_arrange_2026-11-27/` (stretch.py 3 7 14, plan.py, apply_poses.py).
- Stretch: channel pitch 24 -> 27 mm, board 124 -> 138 mm tall (bottom edge y 176 -> 190), channels + return cluster 7 mm towards the panel edge. Jack front pin row to board edge 23 -> 16 mm; CT3151 panel inner face is 18.9 mm from that row, so the panel sits 2.9 mm outside the edge.
- Common to A/B/C: J4 5 mm left; C18/C19/C51/C101 +0.2 mm (barrier pad gap 6.85 -> 7.05 mm); R250/R350/R450 placed as copies of R150; monitor buffers U21-U24 + decaps at each channel's divider tap; HV fusing row above J1 with rail dividers at both ends; C3 at U1.
- Column order top to bottom: A LDO, DAC, ADC1, ADC2. B DAC, ADC1, ADC2, LDO. C ADC1, DAC, ADC2, LDO. Scores in scores.json.
- DRC with parity and zone refill, all three: 0 shorts, 0 clearance, 0 courtyard overlaps, parity 0, unconnected 492.

## 2026-11-28: PCB, arrangement B adopted into STIM_Rev1.kicad_pcb
- Arrangement B with two changes (`tools/pcb_arrange_2026-11-27/plan_b2.py`): U8, U15, U16 centres on one line at x = 121.75; LDOs 2x2 below the isolators (U5 +3V3 and U4 +5V at the barrier, U2 +9V and U3 -9V on the right). Board width unchanged.
- Includes the stretch of entry 2026-11-27 e (27 mm channel pitch, 138 mm tall, channels + return 7 mm towards the panel).
- DRC with parity and zone refill: 0 shorts, 0 clearance, 0 courtyard overlaps, parity 0, unconnected 492.
- Backup: `_backup_2026-11-28/before_arrangement_B`. The files STIM_Rev1_arrange_A/B/C.* are superseded and can be deleted.

## 2026-11-28 b: prototype boards deleted
- Deleted STIM_Rev1_arrange_A/B/C.* and STIM_Rev1_auto_r2.* (superseded placement candidates). STIM_Rev1.kicad_pcb is the only board in the project root.

## 2026-11-28 c: PCB cleanup and isolation barrier redrawn
- Removed: all Cmts.User staging notes and boxes, the stale J3/J4 silk tables (AUTO_TABLE_J3/J4, wrong pins after the moves), old barrier silk lines and text, JP1-era labels (CLOSE=BYP, BYPASS), stray F.SilkS labels (GND, 3V3, FPGA E1, VMIN/VMAX), an unused off-board silk box, and the horizontal rule area ISOLATION_BARRIER_1.
- Isolation barrier: rule area ISOLATION_BARRIER now x 92.1-99.1 mm (7.0 mm), full board height, centred on the isolator bodies. GND_FPGA_L2_L3 ends at 92.1, ISO_GND_L2_L3 starts at 99.1. Dashed silk on both band edges (broken at parts) and "ISOLATION BARRIER 7 mm" in the band, both sides. U1 moved +1.0 mm in x so its +12 V pin sits outside the band; only its unconnected CTRL/NC pins are inside. No connected copper in the band.
- Silk placed on the board: front ID strip on the FPGA side (board name, company, BENCH PROTOTYPE / NOT FOR USE ON PEOPLE) with the ESD logo; HV triangle and "HIGH VOLTAGE ±110 V DC / DO NOT TOUCH WHEN POWERED" above TP4; back ID block (old layout) above J4; J3 pin names (back, odd/even columns), J4 pin names with the 14-15 shunt note (back), "RED PITAYA E1" and "VBAT 9-12.6 V" (front). Each set is a group (SILK_*, ISO_BARRIER_SILK).
- All 377 reference designators and the 5 LED labels re-placed by script (clear of pads, silk, edge and each other; channels 2-4 identical to channel 1). H1-H6 references hidden. All silk text switched from JetBrains Mono ExtraBold to the KiCad stroke font (TrueType strokes failed the 0.15 mm minimum).
- DRC (parity, refilled zones): parity 0, silk overlap 398 -> 0, silk over copper 172 -> 0, text thickness 199 -> 0, unconnected 492 (unrouted). Left: 10 silk_edge_clearance on the panel-mount jacks (intended overhang), 8 via_dangling (the ±9 V drop vias in each channel, waiting for the supply route).
- Zones are not filled in the file: press B after opening. Backup: `_backup_2026-11-28/before_board_cleanup`.

## 2026-11-28 d: routing S0, LDO cells
- Weymen's U5 (+3V3) routing copied to U4 (+5V), U2 (+9V), U3 (-9V, input -12V): 153 items (tracks, vias, pours, teardrops), nets mapped pad by pad (`tools/pcb_cleanup_2026-11-28/replicate_cell.py live out U5 1.0 U4 U2 U3`).
- DRC (parity, refill): 0 shorts/clearance, unconnected 444 -> 405. 12 new dangling vias = the rail drops of each cell, used in S3.
- Plan: Report/routing_plan_2026-11-28.md. Backup: _backup_2026-11-28/before_S0_ldo_copy.

## 2026-11-28 e: routing S1, ground returns
- 75 ISO_GND + 16 GND pad vias (0.6/0.3, stub <= 0.3 mm), U15/U16 centre F.Cu ISO_GND pours (GND_CENTRE_U15/U16) with 3x3 vias and 58 inward pin stubs, U8 EP 4 vias + 5 pin ties (`s1_ground.py`).
- DRC (parity, refill): 0 shorts/clearance; unconnected 405 -> 252; ground left: TP8 (parked off board).
- Backup: _backup_2026-11-28/before_S1_ground.

## 2026-11-28 f: routing S1b, PUMP_OUT driven guard
- In1/In2 zones GUARD_CHn_0 (net /CHn/.../PUMP_OUT, priority 1) under each channel's floating pump and limiter (U110/U111, C147/C128, Q101/Q102, bias string, D106-D108 incl. NC pins, R124, M101-RLIM-M102); ISO_GND_L2_L3 fills around it at the HV-LV 1.0 mm rule. Electrode side of the PhotoMOS stays over ISO_GND.
- Outline: 0.5 mm grid, 0/45/90 deg edges only, no holes; single tie at TP125 (next to R124), mid-trace PUMP_OUT via kept out. `s1b_guard2.py`.
- Rule for later stages: ground-referenced traces do not cross the guard.
- DRC (parity, refill): 0 shorts/clearance, unconnected 252 (unchanged). Backup: _backup_2026-11-28/before_S1b_guard.

## 2026-11-28 g: Routing S2, local critical analog (approved)
- Moved C62 -1.0 mm and C63 -0.5 mm in x (their ground stubs and vias moved with them) so the DAC_VSS pin can get out between the REF and VCC pins. This adds 2 courtyard overlaps (C63 with C62, C63 with C54); copper clearance is OK.
- DAC81408: REF, REFCMP, VSS, VCC, RESET_N routed on F.Cu.
- AD7606B A/B: REFCAP, REF, REG1, REG2 routed to their caps.
- U115 sense lines PUMP_OUT/PUMP_REF routed once on CH2, cleared against every channel's surroundings, and copied to CH1/3/4 (1 via per channel).
- DRC: 0 clearance errors; unconnected 252 -> 221. Backup: _backup_2026-11-28/before_S2. Tools: tools/pcb_cleanup_2026-11-28/{router,s2_local,nudge}.py

## 2026-11-28 h: S2 trimmed to analog channels only (user)
- Removed the 61 DAC81408/AD7606B tracks and vias added in S2, and put C62/C63 back where they were (+1.0 / +0.5 mm, with their ground stubs). The user will route the DAC/ADC.
- Kept the U115 PUMP_OUT/PUMP_REF sense routes in CH1-4. The edit was applied to the user's KiCad-saved file, so his save is kept.
- DRC: 0 clearance, 0 courtyard; unconnected 244. Backup: _backup_2026-11-28/before_S2_trim.

## 2026-11-28 i: Routing S3, 6-layer conversion and power distribution (approved)
- Stackup 4 -> 6 layers (JLC 1.6 mm, 7628; dielectric thicknesses are estimates, match them to the JLC stackup at order time):
  L1 F sig / L2 In1 GND + PUMP_OUT guard / L3 In2 +3V3_FPGA | +3V3 | +9V + 0.6 mm +12V track / L4 In3 VBAT | +5V | -9V + 0.6 mm -12V track / L5 In4 GND + guard / L6 B sig.
- Ground planes GND_FPGA / ISO_GND moved to In1 + In4 (renamed *_L2_L5). Guard zones moved from In2 to In4. ISO_GND / GND fill on L3/L4 where there is no rail.
- NORAIL_CHn rule areas on In2/In3 under each guard: no pours, no tracks; vias allowed.
- ISOLATION_BARRIER and the mounting-hole keep-outs now cover all 6 copper layers.
- 85 rail drop vias (tools/pcb_cleanup_2026-11-28/s3_drop.py). DAC/ADC pins (U8, U15, U16, R44, R45) were left to the user.
- +-12V: straight trunk at y 164.4 under CH4's keep-out, vertical spine at x ~208, >= 1.5 mm from every keep-out, short branches (s3_spine2.py). 7 F.Cu escapes: U22-U24 pin 2, U115-U415 supply pins.
- DRC: 0 errors; unconnected 244 -> 154 (no rail opens apart from the DAC/ADC pins). Backup: _backup_2026-11-28/before_S3_6layer.

## 2026-11-28 j: Routing S4, digital SPI / control (approved)
- J3 (Red Pitaya E1) pin order changed so the FPGA-side fan is planar. FPGA XDC must follow:
  pin 3 ENABLE, 4 SPI_MOSI, 5 SPI_SCLK, 6 FAULT_N, 7 SPI_CS_ADC, 8 SPI_LDAC, 9 SPI_CS_DAC, 10 SPI_MISO, 11 SPI_CS_ADC_B, 12 SPI_CLR, 13 ADC_CONVST, 15 ADC_RST, 17 ADC_BUSY.
- J4 (ISO test header) pin order: 1 ISO_ENABLE, 2 MOSI, 3 SCLK, 4 FAULT_N, 5 CS_ADC, 6 LDAC, 7 CS_DAC, 8 MISO, 9 CLR, 10 CS_ADC_B, 11 CONVST, 12 ADC_RST, 13 BUSY, 14 ISO_EN2, 15 ISO_GND.
  Schematic: only the connector stub labels changed (interface-spi-isolator.kicad_sch).
- Isolator channels unchanged on purpose: ENABLE / CLR stay on the fail-low parts (U6 ISO7741F, U19 ISO7740F), chip selects / LDAC on the fail-high parts (U7, U20).
- FPGA and ISO buses on F.Cu, no vias, >= 0.5 mm between bus tracks. ISO_EN2 B.Cu bus with a via at each pin 10.
- ISO_ENABLE: B.Cu, around the ADC column, straight trunk under CH4 (y 164.2) and spine at x 211 (right of the +HV bus); short branches per channel. Kept >= 1 mm off the U8/U15/U16 courtyards and 1.5 mm off the guard.
- TP15 moved to (84.5, 108.75), beside FAULT_N. DAC/ADC pins (U8, U15, U16) left for the user.
- DRC: 0 errors, parity clean; unconnected 154 -> 118. Backup: _backup_2026-11-28/before_S4_spi (board + sheet).

## 2026-11-28 k: S3 rework after user review (approved)
- Base: the user's save (16 LDO-area drop vias removed by hand).
- Inner-layer net zones (planes, rail pours, fills; not the guards): 0.5 mm clearance, solid pad connection, solid outline; L3/L4 fills min width 0.5 mm (no slivers).
- +-12V rebuilt (tools/pcb_cleanup_2026-11-28/s3fix.py): octilinear zones over the LDO-input via clusters (L3 +12V: U5+U4 and U2; L4 -12V: U3);
  straight trunk at y 164.4 under CH4; spine moved to the far right under the banana jacks (+12V x 228.8, -12V x 234.4) so the +-9V pours stay whole;
  all 90-degree corners chamfered to 45; branch ends snapped onto the trunk/spine centreline; trunk/spine trimmed to their last junction.
  Branches join the spine directly (comb, one per row), never chain channel to channel, so no rail track runs vertically through the +-9V pours.
- DRC: 0 errors; unconnected 118 (DAC/ADC only). Backup: _backup_2026-11-28/before_S3_rework.

## 2026-11-28 l: S3 rework 3 + S5 local (user-approved "write it")
- Base: the user's 19:06 save (zones refilled only). The L-shaped 12V pour was previewed and dropped.
- L3/L4 zones explicit and non-overlapping, outlines 0.5 mm apart (measured 0.5 mm on the refilled plot):
  removed ISO_GND_FILL_L3_L4 and GND_FPGA_FILL_L3_L4; added ISO_GND_BOT_L3_L4, GND_FPGA_L3_TOP / _BOT (In2), GND_FPGA_L4 (In3);
  +-9V outlines moved 0.5 mm off +3V3 / +5V. Stale fills stripped from In2/In3 zones (refill with B).
- +-12V tracks rebuilt (s3T.py): trunk y 163.8, spines x 228.8 (+12V) / 234.4 (-12V), one branch per via row from the via centre;
  LDO-input octagons kept; every bend/junction a shared vertex, every end on a via or pin centre, angles 0/45/90 (0 loose ends).
- S5 local (s5_local2.py): V_MONn -> U21-U24 input, V_ELECn_MON feedback under the package (same shape x4), V_ISO5_MON R58-R59, D3-R11;
  all vertices on pad centres. U21 pin 2: -9V via under the body removed, escape copied from U22.
  Not routed (end on U8/U15/U16, user): DAC_CMD1-4, I_MON1-4, V_ELECn_MON to ADC, rail monitors.
- DRC: 0 errors, parity clean; unconnected 118 -> 108. Backup: _backup_2026-11-28/before_S3rework3_S5.

## 2026-11-28 m: Layout review rework (user-approved "write it"); base = the user's 20:38 save
- Replicated the user's channel 1 to CH2-4 (rep2.py): poses, channel-net copper, in-band ISO_GND / +-9V / +-12V / +HV copper and vias,
  +-12V inner branches, V_ELECn_MON feedback, teardrops. CH1 has no PUMP_OUT guard / NORAIL any more, so CH2-4 lost theirs too.
- Two geometry changes to make CH1 replicable (prefix.py): CH1 PUMP_REF top run on B.Cu dips to y 56.65 for x 160.6-165
  (copy was 0.1 mm from the next channel's I_SENSE); +HV bus on B.Cu moved from x 208.2 to 208.3 (copied cap vias were 0.90 mm away).
- Track continuity repair (cont.py): ends onto pad / via centres, T junctions as shared vertices, collinear merge. Loose ends 403 -> 162
  (left: ~100 S4 SPI ends inside pads, ~50 ground stubs into the U15/U16 centre pours).
- Removed the leftovers of the deleted ISO_ENABLE trunk: 3 dangling vias, 6 segments (prune.py).
- Rules: "FPGA barrier" 7 mm clearance rule removed (rule area ISOLATION_BARRIER stays). Net class PUMP_FLOAT added (extra class, cyan)
  for PUMP_OUT, PUMP_REF, I_SENSE, PUMP_V+/-, Q1/Q2_BASE, BIAS_R3_D1, BIAS_D2_R4, LIM_SRC_A/B, LIM_OUT.
- Mounting holes H1-H6: keep-out re-centred on the hole (H2/H3/H6 were 14 mm off), mask opening = keep-out dia 6.5 mm (bare FR4 ring).
- ISO_GND test points parked below the board: TP118/130, 218/230, 318/330, 418/430, TP3, TP4, TP6, TP7, TP8. TP31 left in place.
- DRC: 0 errors, parity clean; unconnected 112 -> 124 (= the 12 newly parked test points). 2 connection-width warnings at U6 pins 3 / 5.
- Backup: _backup_2026-11-28/before_review_rework (pcb, pro, dru). Tools: tools/pcb_review_2026-11-28/.


## 2026-11-28 (n) Re-replicate CH1 (user's 21:08 save) + bottom mounting holes
- rep2.py (live -> CH2-4, skip TP118/TP130): poses, channel nets, shared-net band (ISO_GND, +-9V, +-12V, +HV, ISO_ENABLE, F/B only). Inner +-12V spine/branches left as routed by user (inner() disabled).
- cont.py continuity pass.
- fix_q.py: D209/D309/D409 +12V In2 branches moved to the replicated via (y 101+27k) with one 45 deg jog at the x 228.8 spine; ISO_GND via at (208.5, 75.575+27k) removed (shorted the +HV B.Cu bus at x 208.3), its F.Cu stub re-run 45 deg to the ISO_GND via at (210.25, 75.75+27k), all 4 channels.
- move_holes.py: H2 (76,186), H6 (154.5,186), H3 (233,186); keepouts moved with the holes.
- DRC: 0 shorts, 124 unconnected (= before), 0 dangling. Backup: _backup_2026-11-28/before_rep3_holes/

## 2026-11-28 (o) LDO cells rotated 180 deg + +-12V spine at x 231.25
- rot_cells.py: U5/U4/U2/U3 cells (LDO + Cin/Cout/NR + FB divider, their F/B copper, vias, pours, teardrops) rotated 180 deg about their own centres (109.375,153.5) (109.375,162.5) (127.875,153.5) (127.875,162.5). +-12V inputs now on the left. D3/R11 unchanged. +12V In2 strip shared by U5/U4 split per cell.
- LDO +-12V feeds left OPEN for the user: In2 (100.05,180.35)-(113.5,166.9)-(113.5,166.0) stub; In2 (147,165.5)-(134.5,153) stub; In3 (143.5,162)-(134.5,162) and (132,170)-(132,166) stubs.
- spine231.py: CH1 +-12V inner shape copied to CH2-4; one spine per rail at x 231.25 (+12V In2, -12V In3), old 228.8 / 234.4 spines removed, 45 deg into the y 165.5 trunks.
- DRC: 0 shorts/clearance; unconnected 124 (121 before + the 3 open LDO feeds); 4 dangling = the cut feed stubs.
- TEMP net colours (+12V magenta, -12V orange; net_color_mode ALL). RESTORE on approval: net_colors null, .kicad_prl board.net_color_mode 1.
- Backup: _backup_2026-11-28/before_ldo_rot_spine231/

## 2026-11-28 (p) ADC B cell = ADC A cell, fiducials, DAC/ADC channel order reversed
- rep_adc.py: U15 cell (C64..C72 poses, 151 copper items on +5V, +3V3, ISO_GND, ADCA_*) copied to U16 (C73..C81, ADCB_*), offset (0, +29.94). U16 spare-input parts R48..R51, TP48..TP52 not moved.
- sch_swap_fid.py (schematic, hierarchical-label names only, no geometry moved):
  - DAC U8: OUT0..OUT3 = DAC_CMD4..DAC_CMD1 (was CMD1..CMD4). OUT3 = CH1, OUT0 = CH4.
  - ADC U15: V1..V8 = I_MON4, V_ELEC4, I_MON3, V_ELEC3, I_MON2, V_ELEC2, I_MON1, V_ELEC1 (was CH1..CH4).
  - ADC U16: V1 = V_ISO5_MON, V2 = V_RAILN_MON, V3 = V_RAILP_MON, V4 = I_RET_SENSE (was I_RET, RAILP, RAILN, ISO5).
  - FPGA firmware must follow: DAC channel address and ADC frame order per stimulator channel are reversed.
  - Design notes P1 / P2 updated. Netlist diff vs before = exactly these 16 pins + FID1..3.
  - Root sheet: FID1..FID3 (STIM_Rev1:Fiducial -> STIM_Rev1:Fiducial_1mm_Mask2mm); symbol + footprint added to lib/.
- pcb_swap_fid.py: U8/U15/U16 pad nets follow the schematic; FID1 (81,58), FID2 (228,58), FID3 (81,184), top side, three corners.
- DRC with parity: 0 parity issues, 0 shorts/clearance; unconnected 243 -> 206.
- TEMP net colours (channel nets red/orange/green/blue = CH1..4, ADC B monitors magenta, ADCB_* yellow; net_color_mode 0). RESTORE on approval: net_colors null, .kicad_prl board.net_color_mode 1.
- Backup: _backup_2026-11-28/before_adcB_fid_chswap/

## 2026-11-29 (q) SPI stage 1: J4 -> U15 -> U8 on L6
- spi1.py, 86 segments + 14 vias, 0.2 mm, explicit lanes (no autorouter):
  - L6 trunks MISO / SCLK / MOSI: west of J4 (x 105.75-106.75), jog east above pin 1, north at x 107.5 / 108.3 / 109.1, rows y 64.1-65.3 over U8. Tap vias at (107.5,96) (108.3,94.5) (109.1,97.5) with F.Cu stubs to U15 pins 24 / 12 / 29.
  - L6 lanes CS_DAC 109.9, LDAC 110.55, CLR 111.2, FAULT_N 111.85 to U8; CS_ADC 112.5 to U15 pin 13.
  - LDAC, FAULT_N, CS_ADC enter their lane through a short F.Cu hop + via at J4 (pins 6, 4, 5): keeps the L6 lane order planar without changing the J4 pin order.
- DRC: no new violations, parity 0, unconnected 50 -> 39. (2 HV-to-LV clearance errors at (150.5,170.97) ISO_GND via vs -HV track were already there.)
- NOT routed yet (stage 2): CONVST, ADC_RST, BUSY, and SCLK / MOSI / MISO to U16.
- TEMP net colours on the 8 routed nets, net_color_mode 0. RESTORE on approval: net_colors null, .kicad_prl board.net_color_mode 1.
- Backup: _backup_2026-11-29/before_spi_stage1/

## 2026-11-29 (r) SPI stage 2 (0.25 mm grid) + curved teardrops
- spi2.py, all new vertices on the 0.25 mm grid (pad centres excepted), 0.2 mm tracks:
  - BUSY: L6 west of J4 (x 107.0 / 105.5 / 104.25 / 106.5), via (106.5,95.25), F.Cu stub y 95.25 to U15 pin 14.
  - CONVST: L6 J4.11 -> U16 via (121.5,124.5); branch at (113.75,128.5) north on x 113.75, over U15 at y 93.25, via (121.5,95.5).
  - ADC_RST: L6 J4.12 -> U16 via (120.5,125.25), loop east of the CONVST via, north on x 114.5, y 93.75, via (120.75,96.25).
  - SCLK -> U16: via (116.0,94.5) on the U15 tap stub, L6 x 115.25, via (119.75,122.5), F.Cu between CS_ADC_B and ADC_RST to pin 12.
  - MOSI -> U16: via (113.0,104.25) on the U15 tap stub, L6 x 113.0, via (113.0,126.75), F.Cu x 111.5 to pin 29.
  - MISO -> U16: F.Cu hop from J4.8, via (112.25,121.5), L6, via (112.25,127.5), F.Cu to pin 24.
  - CS_ADC (user's): L6 lane moved x 114.5 -> 116.0 (hop via now (116.0,113.25)) to open two lanes west of it.
- td_curved.py: 178 vias had no teardrop block (KiCad skips those) -> added; curved_edges yes on all 1672 pad / via blocks.
  Teardrops regenerated by kicad-cli (drc --refill-zones --save-board): 1478 -> 1710, all curved.
- DRC: no new violations, parity 0, unconnected 39 -> 31. Not routed: ISO_ENABLE J4.1 -> B.Cu trunk at (138,112).
- TEMP net colours on 7 nets, net_color_mode 0. RESTORE on approval: net_colors null, .kicad_prl board.net_color_mode 1.
- Backup: _backup_2026-11-29/before_spi_stage2/

## 2026-11-29 (s) SPI J4 -> ADCs re-routed systematically (replaces stage 2 and the U15 taps)
- spi3.py: ripped 103 items (all J4 -> U15 / U16 SPI copper, user's taps, CS_ADC, CS_ADC_B, TP48 track, U16 CONVST / RST vias). Kept: isolator stubs, L6 trunks and lanes to U8, U8 fan-out, LDAC / FAULT_N hop vias.
- Order routed: MOSI, MISO, SCLK (3 loads) -> CONVST, ADC_RST (2 loads) -> CS_ADC, CS_ADC_B, BUSY, TP48.
- Scheme: each J4 pin reaches its L6 lane by a straight top-layer hop at the pin's own y; L6 lanes 0.75 mm apart, x 113.0-116.75 beside J4 and 115.0-117.25 past U15 (under the left pin row);
  ADC top pins by a top-layer fan, rows 0.75 mm apart (U15 y 93.5-96.5, U16 y 126.5-129.5); MOSI J4.2 -> U15.29 direct on top; CONVST / ADC_RST J4 -> U16 are the fan rows themselves.
- All vertices on the 0.25 mm grid (pad centres excepted). Teardrops regenerated by kicad-cli, curved.
- DRC: identical to before (2 old HV-to-LV errors, 30 unconnected), parity 0. ISO_ENABLE J4.1 still open.
- TEMP net colours on 8 nets, net_color_mode 0. RESTORE on approval: net_colors null, .kicad_prl board.net_color_mode 1.
- Backup: _backup_2026-11-29/before_spi_systematic/

## 2026-11-29 (t) Pump copper void copied to CH2-CH4
- rep_void.py: the CH1 inner-layer keep-out (In1..In4, no pours / tracks, 869 mm2, x 150.5-205.5, y 58-79.5) named PUMP_VOID_CH1 and copied at +27 / +54 / +81 mm as PUMP_VOID_CH2..4.
- Zones refilled by kicad-cli. DRC identical to before (27 unconnected, 1 isolated copper, 2 old HV-to-LV errors): no rail or pad lost its connection.
- Between two voids a 6 mm rib of plane remains (y 79.5-85.0 etc.): this is where the -HV and monitor lines are planned on L3 / L4.
- Backup: _backup_2026-11-29/before_pump_voids/

## 2026-11-29 (u) Silkscreen, designators, barrier lines, 3D bodies
- silkfix.py (two passes against DRC):
  - 36 reference designators moved next to their parts (off pads, off other silk, off each other).
  - J3 / J4 bottom-side pin labels rewritten from the real pad nets (21 were wrong: they still showed the pin order from before the J3 / J4 reorder). J4 label column moved from x 109.0 to 109.9, off the pads.
  - Isolation barrier dashed lines regenerated: top side broken only where a courtyard crosses (U6, U7, U19, U20, U1); bottom side continuous except under U1's pins.
  - Banana-jack silk outside the board outline removed (J105..J405, J6: 35 segments).
- 3D: U15 / U16 -> LQFP-64_10x10mm_P0.5mm.step, U8 -> QFN-40-1EP_6x6mm_P0.5mm_EP4.6x4.6mm.step (KiCad stock models copied to lib/3d_models); same model line added to the two library footprints.
- DRC: silk_overlap 24 -> 0, silk_over_copper 40 -> 0, silk_edge_clearance 10 -> 0. Electrical results unchanged.
- tp_find.py: candidate spots for the 11 parked ISO_GND test pins (reported only, not placed).
- hvn.py: -HV L4 comb attempt, NOT applied (no legal via spot at R151 / R251 / R351, see chat).
- Backup: _backup_2026-11-29/before_silk_3d/

## 2026-11-29 (v) -HV stage 1 of 3 (-HV > analog monitors > +/-9 V)
- hv2.py (TX 139.5, RY 84.25): -HV on L4 (In3), 0.5 mm, ~189 mm. Via 0.8/0.4 at (166.5,163.25) + F stub to R451.2; trunk y 164 west, x 139.5 north to y 84.75; rows y 84.25 / 111.25 / 138.25 east, 45 deg up to vias (166, 82 / 109 / 136); 1 mm F stubs to R151 / R251 / R351 pad 2.
- B.Cu jogs (0.5 mm) for 1.5 mm HV-HV clearance at those vias: I_SENSE CH1-3 (y 81.25 > 79.8 from x 162.5), PUMP_REF CH2-4 (y 84.25 to x 167.7, then up to 81.85).
- Trunk x 141.5 rejected: shorts TP119..TP419 (DAC_CMD, x 141.0).
- Zones refilled and teardrops regenerated by kicad-cli (--save-board).
- DRC: unconnected 43 -> 40; clearance 2 (pre-existing HV to LV at (150.5,170.965)); shorts 0.
- Net colours set for review: -HV magenta, moved I_SENSE / PUMP_REF cyan (net_color_mode 0). To be cleared at the next stage.
- ana.py: full analog + -HV prototype, NOT applied (superseded for -HV by hv2.py; analog lanes to be re-planned around the trunk).
- Backup: _backup_2026-11-29/before_hv_minus/

## 2026-11-29 (w) Re-replicate CH1 (user's 22:24 save, after the user's -HV rework)
- User rework noted: -HV L4 trunk now 1.0 mm at x 141.0 from the (152,174.465) vias, rows y 84.25 / 111.25 / 138.25; R451 fed by the existing F track; TP219 / TP319 / TP419 parked off-board (their old spot x 141 is under the trunk); -12V L4 re-run.
- pre_pref.py: CH1 PUMP_REF B.Cu takes the -HV-clearing jog (155.85,61.4)>(160.0,57.25)>(167.7,57.25)>(170.1,54.85), 0.3 mm, so replication keeps the 1.5 mm HV-HV gap at the -HV vias in CH2-4.
- rep3.py (= rep2 + DAC_CMD nets and ISO_ENABLE left alone; skip TP118 TP130 TP119) + cont.py. No footprint moved. PUMP_REF 0.3 mm and I_SENSE jog now identical in all channels.
- Zones refilled / teardrops regenerated (kicad-cli --save-board). Net colours cleared.
- DRC: unconnected 43 = before; clearance: the pre-existing HV to LV spot at (150.5,170.965) only; 0 shorts, 0 new dangling.
- Backup: _backup_2026-11-29/before_rep4/

## 2026-11-29 (x) Analog monitor lines, stage 2 of 3: all on B.Cu (L6)
- Context: user moved the pump nets (PUMP_REF, PUMP_OUT, PUMP_V+/-, I_SENSE, Q1/Q2_BASE) from B.Cu to In2 in all channels (22:41 save), freeing L6.
- mon6.py (RV 83.5, RI 84.0): V_ELEC1..4_MON, I_MON1..4, 0.2 mm. U15 pin > F stub > via (134.0, pin y) > B.Cu lanes x 142.0 / 143.5 / 145.25 / 146.25 > rib rows y 83.5 / 84.0 (+27k) > vias (205.5, 81.0+27k) V and (196.0, 81.75+27k) I > F stubs to U2x.4 / Ux15.6. CH1 runs along y 59.75 / 60.25, steps to 59.25 / 59.75 at x 157 (H5 keepout vs PUMP_OUT via), then y 57.0 / 57.5 from x ~174.5.
- REMOVED for now (user): +HV B.Cu rib runs x 170.8 - 197.45 at y 57.2 / 84.2 / 111.2 / 138.2 and their vias at x 170.8. Bus x 208.3 and its diagonals kept (dangling). The 4 +HV drops are OPEN and must be re-routed.
- mon.py: L3 variant of the same plan, NOT applied.
- Zones refilled / teardrops regenerated (kicad-cli --save-board).
- DRC: unconnected 43 -> 39 (-8 monitor nets, +4 +HV drops); 0 shorts; clearance: pre-existing HV to LV spot at (150.5,170.965) only; 8 track_dangling = +HV stubs.
- Net colours for review: V_ELECn_MON cyan, I_MONn amber. To be cleared at the next stage.
- Backup: _backup_2026-11-29/before_analog_L6/

## 2026-11-29 (y) Layer swap (user plan): signals L6 -> L4, HV L4 -> L6, +/-12V distribution taken out
- rm12.py: +12V In2 tracks (42 segments, ~576 mm) and -12V In3 tracks (40 segments, ~520 mm) REMOVED for now (user: non-critical). Their vias, the LDO-cell F/B copper and the zones stay. Old routes are in the backup below.
- s3prep.py + mon6.py (MONLAYER=In3.Cu, RV 83.0, RI 83.5): the 8 monitor lines regenerated on In3 (same lanes x 142.0 / 143.5 / 145.25 / 146.25, rib rows 0.5 mm further north to pass the +HV via at (170.8, 84.2+27k)); +HV B.Cu rib runs x 170.8 - 197.45 and their vias restored.
- swap46.py (-HV, HVNUDGE 140.75): B.Cu -> In3: ISO_ENABLE, I_RET_SENSE, V_RAILP_MON, V_RAILN_MON. In3 -> B.Cu: -HV, trunk moved x 141.0 -> 140.75 (1.0 mm HV-LV rule vs ISO_GND vias at x 142.75). SPI at the isolators stays on B.Cu.
- Trial results kept for the record: with -12V on B.Cu it crosses +HV 7x (once per channel is topologically forced); with -12V on In3 it crosses the moved signals 24x.
- xing.py: own same-layer different-net touch check (kicad-cli DRC missed track crossings in one run). Result: 0 on F / In2 / In3 / B.
- Zones refilled / teardrops regenerated (kicad-cli --save-board).
- DRC: unconnected 39 -> 52 (+17 removed 12 V links, -4 +HV drops reconnected); clearance: only the pre-existing ISO_GND via (150.5,170.965) vs -HV, now on F.Cu and B.Cu.
- OPEN: +12V / -12V distribution to re-route; +/-9V; ISO_GND and DAC_CMD test points; ISO_GND via at (150.5,170.965).
- Net colours for review: -HV magenta, +HV orange, monitor lines cyan, ISO_ENABLE white.
- Backup: _backup_2026-11-29/before_layer_swap/

## 2026-11-29 (z) +/-9V and +/-12V distribution, stage 3 of 3 (option A, hybrid)
- Base: user's 23:17 save (monitor lines re-drawn on In3 by the user, I_MON vias at x 135, +HV B.Cu re-drawn, TP119 parked).
- pwrA.py (+ pchk.py own clearance check incl. through-hole pads, xing.py, then DRC):
  - +12V (In2): old U1 > LDO inputs > DAC wall x 138.25 > R44 restored from _backup/before_layer_swap; east spines x 202.25 (side-step to 203.25 below y 164) and x 211.0; bottom row y 180.0 to the old y 182.25 piece at U1.
  - -12V: In3 links at U1 / U3 restored (as before); new via (119.0,159.5); In2 from there: DAC wall x 137.0 to R45, east spine x 194.5 (195.0 below y 164), bottom row y 178.75 to (123.5,173).
  - +9V: In2 west spine x 145.25 (U109..U409) to the LDO output (131.25,163); In2 east spine x 207.25; B.Cu row y 177.5 from via (207.25,177.5) to (131.25,164).
  - -9V: In2 west spine x 147.75 to (131.25,172); In2 east spine x 213.5; B.Cu row y 178.5 from via (213.5,178.5) to (131.25,173).
  - Taps <= 1 mm to the existing drop vias. All four bottom rows step north (x 173 - 184.5) around the HV input connector pads at (175.75 / 181.8, 180.0).
- ~1460 mm track, 0.5 mm (restored pieces keep 1.0 / 0.5), 3 new vias.
- DRC: unconnected 53 -> 20 (left: ISO_GND test points / U8 pads 15, DAC_CMD test points 4, one DAC-sheet net); 0 shorts; no new clearance errors; own crossing check 0 on F / In2 / In3 / B.
- KNOWN: 8 new items_not_allowed: the -12V spine (x 194.5) and +12V spine (x 202.25) cross the four PUMP_VOID keepouts (tracks not allowed, In1-In4). The user's pump nets on In2 already give 160 of the same. Keepout policy to be decided.
- KNOWN: +/-9V rows on B.Cu (HV layer) at the bottom edge; ~0.24 mm margin over the 1.0 mm rule at the HV source vias.
- Zones refilled / teardrops regenerated (kicad-cli --save-board). Net colours for review: +12V red, -12V blue, +9V amber, -9V teal.
- Backup: _backup_2026-11-29/before_power/

## 2026-11-29 (aa) Layout review (mixed signal + HV) and rule set v2: findings as rules, no copper moved
- Review of the 23:54 save with tools/audit.py, DRC and the IEC 60664-1 / IPC-2221B spacing calculation. Board file unchanged by this entry.
- Finding: +HV_CH / -HV_CH (the +/-110 V rails after the 0R links R151..R451) were in no HV net class, so no HV band rule applied to them.
  - hvdir.py: net class directive labels on the pump sheet (analog-current-pump.kicad_sch, at (207.01, 55.88) HV_POS and (207.01, 162.56) HV_NEG; one sheet = four channels). The same assignment is cached in STIM_Rev1.kicad_pro (netclass_assignments), which is what eeschema writes on save. Checked: netlist export gives class HV_POS / HV_NEG for all 8 nets.
  - Effect in DRC: 12 new clearance errors, all -HV_CH to ISO_GND on F.Cu, same in every channel: R151 pad 1 to the ISO_GND via at (167.8, 78.2) 0.575 mm; to the ISO_GND track at (169.0, 78.2) 0.625 mm; Q102 pad 2 to C149 pad 1 0.95 mm (rule 1.0 mm). +HV_CH passes. Copper NOT moved (user decision: rules first).
- dru_add.py: STIM_Rev1.kicad_dru gets a "Review 2026-11-29" block: warning rule "HV to LV margin under 20 percent" (physical_clearance 1.2 mm, tracks / vias, outer layers; 26 warnings now); notes on material group (IIIb would need 1.5 / 2.2 mm creepage; not a DRC rule because it fires ~150 times on via barrels) and on what KiCad DRC cannot express (L3 / L4 stacked runs, return vias, stitching).
- Still reported, unchanged: ISO_GND via (150.5, 170.965) 0.70 mm from -HV on F.Cu and B.Cu; 160 items_not_allowed (pump nets on In2 inside PUMP_VOID_CHn: policy to be discussed).
- CORRECTION to the review as first reported: "I_MON runs through the pump voids" and "the +/-12 V spines cross the voids" were wrong. audit.py had used the voids' bounding boxes; the user's reshaped 24-point void polygons do not contain those tracks (and DRC agrees). audit.py should use the polygons (to fix).
- DRC now: errors: 160 items_not_allowed, 16 unconnected (15 ISO_GND test points / U8 pads, 1 DAC-sheet net), 14-15 clearance (12 new + the -HV / ISO_GND via spot). Warnings: 26 margin.
- Backup: _backup_2026-11-29/before_rules_v2/
