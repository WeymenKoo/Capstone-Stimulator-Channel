# STIM Rev 1 PCB

Four-channel, digitally controlled ±100 V stimulator board. Each channel is a bootstrapped Howland current pump
(INA149, 1 mA/V) with a PhotoMOS output switch and park, on shared ±100 V rails with one always-connected return
electrode. Command from a DAC81408 8-channel DAC, read-back through on-board ADCs, SPI and enable from the FPGA (Red
Pitaya) through ISO7740 / ISO7741 digital isolators, ±12 V from an isolated RECOM RS3-1212D. 165 × 138 mm, 6 layers.
Bench prototype for dummy loads only; not a safety sign-off.

## KiCad projects

Open in KiCad 10. Install the JetBrains Mono font first (silkscreen).

| Folder | Board |
|---|---|
| `Kicad Projects/STIM_Rev1/` | Main board, read-back on two AD7606B ADCs |
| `Kicad Projects/STIM_Rev1_ADS8688/` | Variant with two ADS8688 ADCs (U15 fitted, U16 DNP); CH3 / CH4 and the rail monitors not fitted |

Each project folder holds only the files below (the output folders exist so far for `STIM_Rev1` only):

| Path | Contents |
|---|---|
| `STIM_Rev1.kicad_pro`, `.kicad_sch` (+ sheet files), `.kicad_pcb`, `.kicad_dru` | Project, hierarchical schematic, board, design rules |
| `lib/` | Project symbol, footprint and 3D-model libraries (`sym-lib-table`, `fp-lib-table`) |
| `Templates/` | Drawing-sheet template (KDT Hierarchical KiBot, licence included) |
| `fabrication-toolkit-options.json` | Settings for the JLCPCB Fabrication Toolkit plugin |
| `Schematic/STIM_Rev1.pdf` | Schematic PDF export |
| `Report/STIM_Rev1-erc.txt` | ERC report |
| `Manufacturing/Assembly/` | BoM, DNP and hand-solder lists (2026-11-25) |
| `production/` | Fabrication Toolkit output (Gerber zip, BoM, CPL, IPC netlist) |

## Backup power stage

`PWR_Rev1/calc/` holds the filled TI design calculators for a backup ±100 V flyback (solution A LM5155 CCM, B LM3481
CCM, C DCM per SLPC017); the `.zip` files next to it are the blank calculators as downloaded.

## Contributions

Schematic, PCB design, layout, routing and part selection by the channel designer; the DAC, ADCs and digital
isolators were selected with the other JY063 team members. Claude (Anthropic's AI assistant) was used for scripted
board edits the designer specified and reviewed; every design decision is the designer's.
