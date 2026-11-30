"""dru_add.py file.kicad_dru : append the 2026-11-29 review rules (idempotent)."""
import sys
fn=sys.argv[1]; s=open(fn).read(); TAG='# ==== Review 2026-11-29'
if TAG in s: s=s[:s.index(TAG)].rstrip()+'\n'
HV=lambda X:"("+" || ".join(f"{X}.hasNetclass('{c}')" for c in ('HV_POS','HV_NEG','HV_OUT','HV_FLT_P','HV_FLT_N','HV_ELEC'))+")"
s+=f'''
{TAG}: what the layout review found, as rules =====================================================
# Class membership, not copper moves. +HV_CH / -HV_CH (the +/-110 V rails after the 0R links R151..R451) were in no HV
# class, so no band rule applied to them. They now carry HV_POS / HV_NEG through net class directive labels on the pump
# sheet (analog-current-pump.kicad_sch, one sheet = four channels). Rule of thumb for new HV nets or parts: give the net
# a band class with a directive label in the schematic, never by widening a name pattern.
#
# The rules below are warnings: they list places to look at, they do not fail the board.
#
# Margin: HV to LV track / via pairs on the outer layers that pass the 1.0 mm band by less than 20 %.
# (physical_clearance is evaluated on its own, so it does not replace the 1.0 mm clearance error above.)
(rule "HV to LV margin under 20 percent"
    (severity warning)
    (layer outer)
    (constraint physical_clearance (min 1.2mm))
    (condition "(A.Type == 'Track' || A.Type == 'Via') && (B.Type == 'Track' || B.Type == 'Via') && A.Net != B.Net && {HV('A')} && !{HV('B')} && !B.hasNetclass('FPGA_ISO')"))

# Material group: the band rules assume FR-4 of group IIIa (CTI >= 175) and the printed-wiring creepage column. If the
# fab's laminate is IIIb, IEC 60664-1 asks 1.5 mm (122 V) and 2.2 mm (220 V) creepage at pollution degree 2. Not a DRC
# rule here: a creepage constraint at those values also fires on every via barrel next to an inner plane (about 150
# hits, tried 2026-11-29), which hides the real ones. Settle it with the laminate datasheet instead.

# Not expressible in KiCad DRC (clearance is same-layer only): L3 / L4 stacked parallel runs, return vias at layer
# changes, stitching density. Check those with tools/audit.py (coupling and via tables).
'''
open(fn,'w').write(s); print('rules appended')
