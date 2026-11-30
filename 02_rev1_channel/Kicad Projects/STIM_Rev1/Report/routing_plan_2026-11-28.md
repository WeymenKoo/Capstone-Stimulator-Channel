# STIM Rev1 routing plan (staged)

Stackup (as built): F.Cu signal / In1 + In2 solid ground (GND left of the barrier, ISO_GND right) / B.Cu signal.
No power plane: every rail is a trace or a local pour on F/B. Both signal layers sit on a solid ground, which is what the mixed-signal rules need.

Gate per stage: Claude shows a preview (render + DRC), Weymen approves, Claude writes it to the board (backup first), DRC with parity.

| Stage | What | Nets | Rule of thumb |
|---|---|---|---|
| S0 | LDO cells: copy U5 (Weymen's routing) to U4, U2, U3 | +5V, +9V, -9V, ±12V in, FB, NR/SS, ISO_GND | identical copies, nets mapped by pad |
| S1 | Ground returns | ISO_GND (138 open), GND (16) | a via at every ground pad, at the pad, same side as the part; isolator GND pins straight down |
| S2 | Local critical analog | ADCA/ADCB REF, REFCAP, REG1/2; DAC REF, REFCMP, VCC, VSS; CHn PUMP_REF / PUMP_OUT (U115 rewire, 4 ch) | shortest possible, cap-to-pin < 2 mm, no vias in the cap loop except to ground |
| S3 | Power distribution | ±12V (U1 to LDO in, DAC, U115), ±9V (LDO to the channel drop vias, U21-U24), +5V, +3V3 (ADC, DAC, isolators), +3V3_FPGA, VBAT | rails as short trunks on B.Cu, decap at each load; widths 0.5 (±12), 0.4 (others) |
| S4 | Digital SPI | J3 to isolators (FPGA side); isolators to J4, U15, U16, U8 | stays in the digital column (x 99 to 138); never enters the channel area |
| S5 | Long analog | DAC_CMDn, V_MONn, I_MONn, V_ELECn_MON, V_RAILP/N_MON, V_ISO5_MON, I_RET_SENSE | B.Cu bus over ISO_GND, 3w from SPI, no crossing of digital |
| S6 | HV | -HV bus to the channels (mirror of the +HV bus already drawn) | HV rules from STIM_Rev1.kicad_dru |
| S7 | Rest + audit | ENABLE, FAULT_N, ISO_EN2, U8 OUT4-7, ADC spares, stitching | mixed-signal audit, final DRC |

Not checked at any stage: SI/PI simulation, thermal, EMC.
