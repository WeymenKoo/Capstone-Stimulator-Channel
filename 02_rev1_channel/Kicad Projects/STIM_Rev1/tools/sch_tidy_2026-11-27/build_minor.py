"""Small fixes on the hand-drawn sheets: text clear of wires, frames clear of the title block, a frame on the LDO sheet."""
import sys
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
T=tmpl(SRC+'/analog-current-pump.kicad_sch')
# clamp: move the output node 4 grid units right so C127's value clears it; pull the frame and notes off the title block
S=Sheet(SRC+'/analog-clamp-buffer.kicad_sch')
for w in kids(S.t,'wire'):
    for a in kids(kid(w,'pts'),'xy'):
        if a[1]==mm(148): a[1]=mm(152)
for j in kids(S.t,'junction'):
    if kid(j,'at')[1]==mm(148): kid(j,'at')[1]=mm(152)
for tb in kids(S.t,'text_box'): kid(tb,'at')[2]=fm(float(kid(tb,'at')[2])-G)
for r in kids(S.t,'rectangle'): kid(r,'end')[2]=mm(120)
S.save(DST+'/analog-clamp-buffer.kicad_sch')
# return: J6 is drawn rotated 180, so its value text ran left out of the frame
S=Sheet(SRC+'/return.kicad_sch'); S.ptext('J6','Value',70,63.5,'right'); S.save(DST+'/return.kicad_sch')
# aux input: C3 value sat on the VBAT return wire
S=Sheet(SRC+'/power-aux-input.kicad_sch'); S.ptext('C3','Value',58,64); S.save(DST+'/power-aux-input.kicad_sch')
# LDO rails: frame and caption like the other sheets
S=Sheet(SRC+'/power-converter-rails.kicad_sch'); add_rect(S,T,96,32,250,182); add_text(S,T,'cap','A  LDO rails from +/-12 V: +9 V, -9 V, +5 V, +3V3',97,31); S.save(DST+'/power-converter-rails.kicad_sch')
print('minor ok')
# pump block A: C128's text sat on the DAC_BUF port
S=Sheet(SRC+'/analog-current-pump.kicad_sch'); S.ptext('C128','Reference',41.5,79,'right'); S.ptext('C128','Value',41.5,81,'right'); S.save(DST+'/analog-current-pump.kicad_sch')
