"""Frames only where a page holds several systems. Single-system pages lose the box and the block letter."""
import sys
from kb import *
SRC,DST=sys.argv[1],sys.argv[2]
T=tmpl(SRC+'/analog-current-pump.kicad_sch')
for f in ('analog-clamp-buffer','return','power-hv-input','power-converter-rails'):
    S=Sheet(SRC+'/'+f+'.kicad_sch'); S.strip(('rectangle',))
    for x in kids(S.t,'text'):
        if str(x[1])[:3]=='A  ': x[1]=rawq(str(x[1])[3:])
    S.save(DST+'/'+f+'.kicad_sch')
S=Sheet(SRC+'/interface-adc-frontend.kicad_sch'); S.strip(('rectangle',))
for x in kids(S.t,'text'):
    if str(x[1]).startswith('A  '): kid(x,'at')[1:3]=[mm(29),mm(41)]
    if str(x[1]).startswith('B  '): kid(x,'at')[1:3]=[mm(29),mm(95)]
add_rect(S,T,28,42,314,86); add_rect(S,T,28,96,200,142)
S.save(DST+'/interface-adc-frontend.kicad_sch'); print('frames ok')
