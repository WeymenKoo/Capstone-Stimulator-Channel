"""Channel page as a signal-flow diagram in the cover's style: coloured paths, arrowheads, inputs left, outputs right, no frame."""
import sys,copy
from kb import *
SRC,DST=sys.argv[1],sys.argv[2]
S=Sheet(SRC+'/channel.kicad_sch'); t=S.t; C=parse(open(SRC+'/STIM_Rev1.kicad_sch').read())
tpl=[x for x in kids(C,'text') if str(x[1]).startswith('FORWARD')][0]
S.strip(('wire','junction','label','polyline','rectangle'))
keep=[x for x in kids(t,'text') if kid(kid(kid(x,'effects'),'font'),'size')[1]=='7']
t[:]=[x for x in t if not(isinstance(x,list) and x[0]=='text') or any(x is k for k in keep)]
SH={[str(p[2]) for p in kids(s,'property') if p[1]=='Sheetname'][0]:s for s in kids(t,'sheet')}; PINS={}
def P(k,n): return PINS[(k,n)]
MAG,BLU,PUR,RED=COL['MAG'],COL['BLU'],COL['PUR'],COL['RED']
y0=58
setsheet(S,PINS,SH['Input Clamp & Buffer'],'clamp',56,50,30,18,{'DAC_CMD':('L',y0),'DAC_BUF':('R',y0)})
setsheet(S,PINS,SH['Howland Current Pump'],'pump',106,50,30,18,{'DAC_BUF':('L',y0),'I_SENSE':('R',y0),'I_MON':('R',64)})
setsheet(S,PINS,SH['Limiter & PhotoMOS'],'lim',158,50,32,24,{'I_SENSE':('L',y0),'ISO_ENABLE':('L',70),'V_MON':('R',64)})
XL,XR=34,212
def port(name,p,side):
    S.hlabel(name,p,side)
# forward path
a=P('clamp','DAC_CMD'); cwire(S,MAG,(XL,y0),a); arrowhead(S,MAG,a,(1,0)); port('DAC_CMD',(XL,y0),'L')
a,b=P('clamp','DAC_BUF'),P('pump','DAC_BUF'); cwire(S,MAG,a,b); arrowhead(S,MAG,b,(1,0)); color_text(S,tpl,'DAC_BUF',a[0]+2,y0-0.6,MAG,'1.0')
a,b=P('pump','I_SENSE'),P('lim','I_SENSE'); cwire(S,RED,a,b); arrowhead(S,RED,b,(1,0)); color_text(S,tpl,'I_SENSE (HV)',a[0]+2,y0-0.6,RED,'1.0')
b=P('lim','ISO_ENABLE'); cwire(S,PUR,(XL,80),(148,80),(148,b[1]),b); arrowhead(S,PUR,b,(1,0)); port('ISO_ENABLE',(XL,80),'L')
# feedback
a=P('pump','I_MON'); cwire(S,BLU,a,(146,a[1]),(146,44),(XR,44)); arrowhead(S,BLU,(XR,44),(1,0)); port('I_MON',(XR,44),'R')
a=P('lim','V_MON'); cwire(S,BLU,a,(XR,a[1])); arrowhead(S,BLU,(XR,a[1]),(1,0)); port('V_MON',(XR,a[1]),'R')
color_text(S,tpl,'-> electrode jack J5 to the head (PhotoMOS closed while ISO_ENABLE is high)',158,79,RED)
color_text(S,tpl,'FORWARD: DAC_CMD -> clamp + buffer -> Howland pump -> limiter + PhotoMOS -> electrode',34,40,MAG,'1.6')
color_text(S,tpl,'FEEDBACK: I_MON (1 V/mA) and V_MON (V_electrode / 101) -> ADC',34,88,BLU,'1.6')
for i,(txt,col) in enumerate((('One channel, placed 4 times (CH1-CH4). ISO_ENABLE is one line shared by all four channels.',('0','0','0')),('The return electrode is shared and never switched (Return sheet).',('0','0','0')),
                             ('Wire colours:  magenta DAC command,  red stimulation current (HV),  purple isolated digital,  blue measurement feedback',('90','90','90')))):
    color_text(S,tpl,txt,34,94+2.4*i,col)
S.save(DST+'/channel.kicad_sch'); print('channel ok, unused ports',set(S.h)-S.hused)
