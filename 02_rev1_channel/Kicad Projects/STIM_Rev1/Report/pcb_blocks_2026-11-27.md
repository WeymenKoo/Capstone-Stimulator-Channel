# PCB block staging, 2026-11-27

Board: `STIM_Rev1.kicad_pcb` (previous board in `_backup_2026-11-27/before_block_staging`; `STIM_Rev1_auto_r2.kicad_pcb` is the same file). Only the 97 footprints of sheets [2], [3], [22], [25] moved. No tracks, zones or other parts touched.

Rules: each IC is an anchor; its decoupling, reference and regulator caps sit at the pin they serve, same side, in pin order along the edge (no crossing fan-out), small value at the pin and bulk behind it; pull-ups at their pin; test points outside the caps. Courtyard gap 0.25 mm. LDO cells copy the earlier board: IC at 180 deg, same satellite offsets, one column on a 7.5 mm pitch (U3, U5, U4, U2).

Groups: `BLOCK_ISO`, `BLOCK_ADC`, `BLOCK_DAC`, `BLOCK_LDO`, each made of `CELL_<IC>` groups.

DRC (kicad-cli 10.0.6, with schematic parity): parity 0, courtyard overlaps 0, unconnected 499 (unchanged), clearance 53 (was 97), hole clearance 26 (was 74), creepage 4 (was 6). No new violation type.

## Cells

| Cell | Parts | Size (mm) |
|---|---|---|
| DAC_U8 | 22 | 17.8 x 24.5 |
| ADC_U15 | 10 | 23.5 x 16.6 |
| ADC_U16 | 19 | 25.2 x 25.3 |
| LDO_U3 | 6 | 13.2 x 6.0 |
| LDO_U5 | 6 | 13.2 x 6.0 |
| LDO_U4 | 6 | 13.2 x 6.0 |
| LDO_U2 | 8 | 17.1 x 6.2 |
| ISO_U6 | 4 | 15.2 x 12.5 |
| ISO_U7 | 5 | 15.2 x 12.5 |
| ISO_U19 | 4 | 15.2 x 12.5 |
| ISO_U20 | 3 | 12.2 x 12.5 |
| ISO_J3 | 3 | 9.9 x 46.5 |
| ISO_J4 | 1 | 3.6 x 39.1 |

## Distance from each satellite pad to the pin it serves (pad centre to pad centre, mm)

| Part | Pin | Net | Distance |
|---|---|---|---|
| C71 | U15.44 | ADCA_REFCAP | 2.71 |
| C69 | U15.36 | ADCA_REG1 | 2.67 |
| C66 | U15.48 | +5V | 2.65 |
| C72 | U15.42 | ADCA_REF | 2.11 |
| C65 | U15.37 | +5V | 2.06 |
| C70 | U15.39 | ADCA_REG2 | 1.98 |
| C64 | U15.1 | +5V | 1.98 |
| C68 | U15.23 | +3V3 | 1.98 |
| TP48 | U16.14 | Net-(U16-BUSY) | 4.83 |
| C80 | U16.44 | ADCB_REFCAP | 2.71 |
| C78 | U16.36 | ADCB_REG1 | 2.67 |
| C75 | U16.48 | +5V | 2.65 |
| R51 | U16.63 | ADC_SPARE7 | 2.44 |
| R50 | U16.61 | ADC_SPARE6 | 2.17 |
| C81 | U16.42 | ADCB_REF | 2.11 |
| C74 | U16.37 | +5V | 2.06 |
| R49 | U16.59 | ADC_SPARE5 | 1.99 |
| C79 | U16.39 | ADCB_REG2 | 1.98 |
| C73 | U16.1 | +5V | 1.98 |
| C77 | U16.23 | +3V3 | 1.98 |
| R48 | U16.57 | ADC_SPARE4 | 1.93 |
| R42 | U19.11 | ISO_CLR | 2.18 |
| C50 | U19.1 | +3V3_FPGA | 2.08 |
| C51 | U19.16 | +3V3 | 2.08 |
| R3 | U2.1 | +9V | 3.86 |
| C4 | U2.8 | +12V | 2.16 |
| C8 | U2.1 | +9V | 2.09 |
| R4 | U2.2 | LDO_P_FB | 2.05 |
| C6 | U2.6 | LDO_P_NR | 2.03 |
| C100 | U20.1 | +3V3_FPGA | 2.08 |
| C101 | U20.16 | +3V3 | 2.08 |
| R5 | U3.1 | -9V | 3.86 |
| C5 | U3.8 | -12V | 2.16 |
| C9 | U3.1 | -9V | 2.09 |
| R6 | U3.2 | LDO_N_FB | 2.05 |
| C7 | U3.6 | LDO_N_NR | 2.03 |
| R7 | U4.1 | +5V | 3.86 |
| C10 | U4.8 | +12V | 2.16 |
| C14 | U4.1 | +5V | 2.09 |
| R8 | U4.2 | Net-(U4-FB) | 2.05 |
| C12 | U4.6 | Net-(U4-NR{slash}SS) | 2.03 |
| R9 | U5.1 | +3V3 | 3.86 |
| C11 | U5.8 | +12V | 2.16 |
| C15 | U5.1 | +3V3 | 2.09 |
| R10 | U5.2 | Net-(U5-FB) | 2.05 |
| C13 | U5.6 | Net-(U5-NR{slash}SS) | 2.03 |
| R12 | U6.11 | ISO_FAULT_N | 2.18 |
| C16 | U6.1 | +3V3_FPGA | 2.08 |
| C18 | U6.16 | +3V3 | 2.08 |
| R43 | U7.13 | ISO_LDAC | 2.18 |
| R13 | U7.11 | ISO_MISO | 2.18 |
| C17 | U7.1 | +3V3_FPGA | 2.08 |
| C19 | U7.16 | +3V3 | 2.08 |
| TP46 | U8.26 | Net-(U8-OUT7) | 7.96 |
| TP47 | U8.22 | Net-(U8-TEMPOUT) | 7.96 |
| TP45 | U8.25 | Net-(U8-OUT6) | 7.21 |
| TP43 | U8.23 | Net-(U8-OUT4) | 7.21 |
| TP44 | U8.24 | Net-(U8-OUT5) | 6.94 |
| C56 | U8.40 | DAC_VCC | 4.08 |
| C57 | U8.31 | DAC_VCC | 4.08 |
| C60 | U8.39 | DAC_VSS | 3.01 |
| C59 | U8.32 | DAC_VSS | 3.01 |
| C53 | U8.38 | +5V | 2.11 |
| C62 | U8.33 | DAC_REF | 2.11 |
| C54 | U8.37 | +5V | 1.65 |
| C63 | U8.34 | DAC_REFCMP | 1.65 |
| C52 | U8.9 | +3V3 | 1.65 |
| R46 | U8.19 | DAC_RESET_N | 1.60 |
| R47 | U8.21 | ISO_FAULT_N | 1.60 |
