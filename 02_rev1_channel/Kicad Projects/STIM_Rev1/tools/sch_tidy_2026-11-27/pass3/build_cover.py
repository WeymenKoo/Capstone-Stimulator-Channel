"""Cover page: the signal-flow block diagram rebuilt to sit clear of the title block (which starts at x=174, y=191 grid units)."""
import sys,copy
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
S=Sheet(SRC+'/STIM_Rev1.kicad_sch'); t=S.t
S.strip(('wire','junction','label','polyline','no_connect'))
PUR,MAG,BLU,ORG,RED=('110','40','170'),('200','0','160'),('0','100','200'),('230','120','0'),('200','30','30')
def cw(col,*pts):
    for a,b in zip(pts,pts[1:]):
        assert a!=b and (a[0]==b[0] or a[1]==b[1]),(a,b)
        S.add(['wire',['pts',['xy',mm(a[0]),mm(a[1])],['xy',mm(b[0]),mm(b[1])]],['stroke',['width','0.3'],['type','default'],['color',*col,'1']],['uuid',U()]])
def arrow(col,tip,d):
    x,y=tip; dx,dy=d; L,W=1.57,0.63
    pts=[(x,y),(x-dx*L-dy*W,y-dy*L-dx*W),(x-dx*L+dy*W,y-dy*L+dx*W),(x,y)]
    S.add(['polyline',['pts']+[['xy',fm(px*G),fm(py*G)] for px,py in pts],['stroke',['width','0.1'],['type','solid'],['color',*col,'1']],['fill',['type','color'],['color',*col,'1']],['uuid',U()]])
def line(col,a,b,width='0.5',typ='dash'):
    S.add(['polyline',['pts',['xy',mm(a[0]),mm(a[1])],['xy',mm(b[0]),mm(b[1])]],['stroke',['width',width],['type',typ],['color',*col,'1']],['fill',['type','none']],['uuid',U()]])
SH={}
for s in kids(t,'sheet'): SH[[str(p[2]) for p in kids(s,'property') if p[1]=='Sheetname'][0]]=s
def key(pfx): return [k for k in SH if k.startswith(pfx)][0]
PINS={}
def setsheet(pfx,x,y,w,h,pins):
    s=SH[key(pfx)]; kid(s,'at')[1:]=[mm(x),mm(y)]; kid(s,'size')[1:]=[mm(w),mm(h)]
    for p in kids(s,'property'):
        a=kid(p,'at')
        if p[1]=='Sheetname': a[1:3]=[mm(x),fm(y*G-1.08)]
        if p[1]=='Sheetfile': a[1:3]=[mm(x),fm((y+h)*G+0.6)]
    have={str(p[1]):p for p in kids(s,'pin')}; assert set(have)==set(pins),(pfx,set(have)^set(pins))
    for n,(side,c) in pins.items():
        p=have[n]; a=kid(p,'at'); eff=kid(p,'effects'); eff[:]=[z for z in eff if not(isinstance(z,list) and z[0]=='justify')]
        if side=='L': pos=(x,c); a[1:]=[mm(x),mm(c),'180']; eff.append(['justify','left'])
        if side=='R': pos=(x+w,c); a[1:]=[mm(x+w),mm(c),'0']; eff.append(['justify','right'])
        if side=='B': pos=(c,y+h); a[1:]=[mm(c),mm(y+h),'270']; eff.append(['justify','left'])
        PINS[(pfx,n)]=pos
def P(pfx,n): return PINS[(pfx,n)]
T=[68,94,120,146]; EN=[v+4 for v in T]; CMD=[v+16 for v in T]
BUS=['ISO_SCLK','ISO_MOSI','ISO_MISO','ISO_CS_ADC','ISO_CS_ADC_B','ISO_CONVST','ISO_ADC_RST','ISO_BUSY']
YB={n:174+2*i for i,n in enumerate(BUS)}
# ---- blocks
setsheet('[23]',30,36,32,12,{'+HV':('R',40),'-HV':('R',44)})
setsheet('[24]',86,36,32,12,{'+12V':('R',40),'-12V':('R',44)})
setsheet('[25]',146,36,32,20,{'+5V':('R',40),'+3V3':('R',44),'+9V':('R',48),'-9V':('R',52)})
setsheet('[2]',30,68,36,104,{'ISO_ENABLE':('R',72),'ISO_CS_DAC':('R',88),'ISO_LDAC':('R',92),'ISO_CLR':('R',96),'ISO_FAULT_N':('R',100),
                             **{n:('B',60-2*i) for i,n in enumerate(BUS)}})
setsheet('[3]',90,82,26,90,{'ISO_CS_DAC':('L',88),'ISO_LDAC':('L',92),'ISO_CLR':('L',96),'ISO_FAULT_N':('L',100),**{'DAC_CMD%d'%(i+1):('R',CMD[i]) for i in range(4)},
                            'ISO_SCLK':('B',98),'ISO_MOSI':('B',100),'ISO_MISO':('B',102)})
for i in range(4): setsheet('CH%d'%(i+1),146,T[i],30,19,{'ISO_ENABLE':('L',EN[i]),'DAC_CMD':('L',CMD[i]),'I_MON':('R',EN[i]),'V_MON':('R',CMD[i])})
setsheet('[21]',206,80,24,85,{**{'V_MON%d'%(i+1):('L',CMD[i]) for i in range(4)},**{'V_ELEC%d_MON'%(i+1):('R',CMD[i]) for i in range(4)},'V_RAILP_MON':('R',118),'V_RAILN_MON':('R',120),'V_ISO5_MON':('R',122)})
setsheet('[22]',254,68,30,104,{'I_MON1':('L',72),'I_MON2':('L',74),**{'V_ELEC%d_MON'%(i+1):('L',CMD[i]) for i in range(4)},'V_RAILP_MON':('L',118),'V_RAILN_MON':('L',120),'V_ISO5_MON':('L',122),
                               'I_MON3':('L',167),'I_MON4':('L',169),'I_RET_SENSE':('R',120),**{n:('B',262+2*i) for i,n in enumerate(BUS)}})
setsheet('[20]',296,116,16,8,{'I_RET_SENSE':('L',120)})
# ---- power stubs
PW={('[23]','+HV'):'+HV',('[23]','-HV'):'-HV',('[24]','+12V'):'+12V',('[24]','-12V'):'-12V',('[25]','+5V'):'+5V',('[25]','+3V3'):'+3V3',('[25]','+9V'):'+9V',('[25]','-9V'):'-9V'}
pw={str(prop(n,'Value')[2]):r for r,n in S.syms.items() if r.startswith('#')}
for (sh,pn),val in PW.items():
    a=P(sh,pn); b=(a[0]+8,a[1]); cw(RED,a,b); r=pw[val]; S.place(r,*b)
# ---- forward path
for i in range(4):
    b=P('CH%d'%(i+1),'ISO_ENABLE'); arrow(PUR,b,(1,0))            # one enable: a trunk at x=132 with a branch into each channel
    if i==0: a=P('[2]','ISO_ENABLE'); cw(PUR,a,(132,a[1]),b); S.label('ISO_ENABLE',(a[0]+2,a[1]),'R')
    else: cw(PUR,(132,EN[i-1]),(132,EN[i]),b)
    if i<3: S.junction((132,EN[i]))
    n='DAC_CMD%d'%(i+1); a=P('[3]',n); b=P('CH%d'%(i+1),'DAC_CMD'); cw(MAG,a,b); arrow(MAG,b,(1,0)); S.label(n,(a[0]+2,a[1]),'R')
for n in ('ISO_CS_DAC','ISO_LDAC','ISO_CLR'):
    a=P('[2]',n); b=P('[3]',n); cw(PUR,a,b); arrow(PUR,b,(1,0)); S.label(n,(a[0]+2,a[1]),'R')
a=P('[2]','ISO_FAULT_N'); b=P('[3]','ISO_FAULT_N'); cw(ORG,a,b); arrow(ORG,a,(-1,0)); S.label('ISO_FAULT_N',(a[0]+8,a[1]),'R')
# ---- feedback path
for i in range(4):
    n='V_MON%d'%(i+1); a=P('CH%d'%(i+1),'V_MON'); b=P('[21]',n); cw(BLU,a,b); arrow(BLU,b,(1,0)); S.label(n,(a[0]+2,a[1]),'R')
    n='V_ELEC%d_MON'%(i+1); a=P('[21]',n); b=P('[22]',n); cw(BLU,a,b); arrow(BLU,b,(1,0)); S.label(n,(a[0]+2,a[1]),'R')
    n='I_MON%d'%(i+1); a=P('CH%d'%(i+1),'I_MON'); b=P('[22]',n); xv=(None,196,196,192)[i]
    cw(BLU,*([a,b] if a[1]==b[1] else [a,(xv,a[1]),(xv,b[1]),b])); arrow(BLU,b,(1,0)); S.label(n,(a[0]+2,a[1]),'R')
for n in ('V_RAILP_MON','V_RAILN_MON','V_ISO5_MON'):
    a=P('[21]',n); b=P('[22]',n); cw(BLU,a,b); arrow(BLU,b,(1,0)); S.label(n,(a[0]+2,a[1]),'R')
a=P('[20]','I_RET_SENSE'); b=P('[22]','I_RET_SENSE'); cw(BLU,a,b); arrow(BLU,b,(-1,0)); S.label('I_RET_SENSE',(b[0]+2,b[1]),'R')
# ---- SPI bus and ADC control under the blocks
TO2={'ISO_MISO','ISO_BUSY'}
for n in BUS:
    y=YB[n]; a=P('[2]',n); b=P('[22]',n); pts=[a,(a[0],y)]
    if n in ('ISO_SCLK','ISO_MOSI','ISO_MISO'):
        d=P('[3]',n); pts.append((d[0],y)); cw(PUR,d,(d[0],y)); S.junction((d[0],y))
        arrow(PUR,d,(0,-1)) if n not in TO2 else None
    pts+=[(b[0],y),b]; cw(PUR,*pts); S.label(n,(70,y),'R')
    arrow(PUR,a if n in TO2 else b,(0,-1))
# ---- barrier, Red Pitaya
line(('230','0','0'),(40,58),(40,65)); line(('230','0','0'),(40,68),(40,190))
line(PUR,(16,120),(28,120),'0.3','solid'); arrow(PUR,(30,120),(1,0))
# ---- text
def move(prefix,x,y,new=None):
    c=[n for n in kids(t,'text') if str(n[1]).startswith(prefix)]; assert len(c)==1,(prefix,len(c)); n=c[0]; kid(n,'at')[1:3]=[mm(x),fm(y*G)]
    if new: n[1]=q(new)
    return n
ti=move('STIM Rev 1',165.35,18); e=kid(ti,'effects'); e[:]=[z for z in e if not(isinstance(z,list) and z[0]=='justify')]
move('+/-100 V',165.35,25); move('POWER, pages',200,45); move('FORWARD',72,63); move('FEEDBACK',200,63)
move('FPGA side',18,63); move('isolated side',42,63); move('ISOLATION BARRIER',39,193); move('7.0 mm',39,195)
move('Red Pitaya',16,118); move('(26-way',16,123.2)
for i,(pg,el) in enumerate((('pages 4-7','-> electrode E1'),('pages 8-11','-> electrode E2'),('pages 12-15','-> electrode E3'),('pages 16-19','-> electrode E4'))):
    move(pg,152,T[i]-1); move(el,146,T[i]+21)
move('ISO_EN_CH1-4',88,71,'ISO_ENABLE: one enable line for all four channels (PhotoMOS on)')
n=copy.deepcopy(move('ISO_ENABLE: one',88,71)); n[1]=q('one fault line for all 4 channels'); kid(n,'at')[1:3]=[mm(67),fm(103.4*G)]; kid(n,'uuid')[1]=U(); kid(kid(kid(n,'effects'),'font'),'color')[1:4]=list(ORG); S.add(n); move('SPI bus',286,178,'SPI bus + ADC control')
for i,pfx in enumerate(('OUTPUT','E1-E4','-> head','-> return','-> [20]','-> I_RET')): move(pfx,292,98+2*i)
for i,pfx in enumerate(('Wire colours','magenta','purple','orange','blue','red  ','Arrowheads')): move(pfx,72,211+1.8*i)
for i,tb in enumerate(kids(t,'text_box')): kid(tb,'at')[1:3]=[mm(72+32*i),mm(196)]
for i,h in enumerate(('H1','H2','H3','H4')): S.place(h,20+12*i,208)
S.save(DST+'/STIM_Rev1.kicad_sch'); print('cover ok')
