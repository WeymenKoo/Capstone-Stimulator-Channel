"""voidrule.py dir : pump void = "no plane, no foreign copper" instead of "no tracks".
(1) PUMP_VOID_CHn keepouts: tracks allowed (pours stay forbidden, vias / pads as before).
(2) STIM_Rev1.kicad_dru: inside the voids, on the inner layers, only PUMP_FLOAT nets may be routed."""
import sys; sys.path.insert(0,'.')
from pcbio import *
d=sys.argv[1]; T,tail=load(d+'/STIM_Rev1.kicad_pcb'); n=0
for z in kids(T,'zone'):
    ko=kid(z,'keepout'); nmz=kid(z,'name')
    if ko and nmz and 'PUMP_VOID_CH' in str(nmz[1]):
        t=kid(ko,'tracks'); assert t is not None
        if str(t[1])!='allowed': t[1]='allowed'; n+=1
save(d+'/STIM_Rev1.kicad_pcb',T,tail); print('keepouts changed',n)
fn=d+'/STIM_Rev1.kicad_dru'; s=open(fn).read(); TAG='# ==== Pump void'
if TAG in s: s=s[:s.index(TAG)].rstrip()+'\n'
s+=f'''
{TAG} (2026-11-29) ====================================================================================
# The rule areas PUMP_VOID_CH1..4 (In1-In4) remove the planes under each floating pump so that the high-impedance
# nodes (Q1 / Q2 bases, bias taps, PUMP_V+) do not see plane capacitance; the G1 step-response record shows the loop is
# marginal at ~700 kHz. The areas themselves only forbid copper pours. This rule adds the other half: on the inner
# layers nothing but the pump's own floating nets (class PUMP_FLOAT) may be routed inside a void.
(rule "only floating nets inside the pump void"
    (layer inner)
    (constraint disallow track)
    (condition "A.Type == 'Track' && !A.hasNetclass('PUMP_FLOAT') && (A.intersectsArea('PUMP_VOID_CH1') || A.intersectsArea('PUMP_VOID_CH2') || A.intersectsArea('PUMP_VOID_CH3') || A.intersectsArea('PUMP_VOID_CH4'))"))
'''
open(fn,'w').write(s); print('rule written')
