"""Pump sheet: U15 -IN from I_SENSE to PUMP_REF, block C redrawn with decoupling as rungs at U15's supply pins."""
import sys, copy
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
p2n=load_nets(NET)
def net(ref,pin): return short(p2n[(ref,str(pin))])
S=Sheet(SRC+'/analog-current-pump.kicad_sch')
X0=262
def gx(n):
    a=kid(n,'at')
    if a is None: a=kids(kid(n,'pts'),'xy')[0]
    return float(a[1])/G
S.t[:]=[x for x in S.t if not(isinstance(x,list) and x and x[0] in('wire','junction','label','no_connect') and gx(x)>X0)]
T_NOTE=[x for x in kids(S.t,'text') if str(x[1]).startswith('Current-sense')][0]
S.t[:]=[x for x in S.t if x is not T_NOTE]
def text(txt,x,y):
    n=copy.deepcopy(T_NOTE); n[1]=q(txt); kid(n,'at')[1:3]=[mm(x),mm(y)]; kid(n,'uuid')[1]=U(); S.add(n)
S.pool={}
for r,n in list(S.syms.items()):
    if r.startswith('#PWR') and gx(n)>X0: S.pool.setdefault(str(prop(n,'Value')[2]),[]).append(r)
S.pool['-12V'].sort(key=lambda r: kid(S.syms[r],'at')[3]!='180')      # prefer the one already drawn pointing down
S._newpwr=96001
p2n[('U115','2')]=p2n[('U111','1')]      # ---- the netlist edit: -IN to PUMP_REF ----
assert net('U115',2)=='PUMP_REF'

# sense resistor row
y=52
S.place('TP125',280,y); S.place('R124',287,y); S.place('TP126',294,y)
S.ptext('TP125','Reference',279,y-5.5,'right'); S.ptext('TP125','Value',279,y-3.5,'right')
a,b=S.pin('R124',1),S.pin('R124',2); assert net('R124',1)=='PUMP_OUT' and net('R124',2)=='I_SENSE'
S.wire((275,y),(280,y),a); S.label('PUMP_OUT',(275,y),'L'); S.junction((280,y))
S.wire(b,(294,y),(299,y)); S.junction((294,y)); S.hlabel('I_SENSE',(299,y),'R')

# amplifier
ux,uy=287,98
S.place('U115',ux,uy)
for pn in (3,2):
    p=S.pin('U115',pn); S.wire(p,(p[0]-4,p[1])); S.label(net('U115',pn),(p[0]-4,p[1]),'L')
p=S.pin('U115',6); S.wire(p,(p[0]+4,p[1])); S.hlabel('I_MON',(p[0]+4,p[1]),'R')
S.nc(S.pin('U115',8))
xc=299
p=S.pin('U115',7); assert net('U115',7)=='+12V' and net('C150',1)=='+12V' and net('C150',2)=='ISO_GND'
ry=p[1]-10
S.wire(p,(p[0],ry),(p[0],ry-2)); S.junction((p[0],ry)); S.wire((p[0],ry),(xc,ry)); S.pwr('+12V',(p[0],ry-2))
S.place('C150',xc,ry+3); assert S.pin('C150',1)==(xc,ry); S.pwr('ISO_GND',(xc,ry+6))
S.ptext('C150','Reference',xc+2.5,ry+2,'left'); S.ptext('C150','Value',xc+2.5,ry+4,'left')
a,b=S.pin('U115',5),S.pin('U115',1); assert net('U115',5)==net('U115',1)=='ISO_GND'
m=((a[0]+b[0])//2,a[1]+2); S.wire(a,(a[0],m[1]),m,(b[0],m[1]),b); S.junction(m); S.wire(m,(m[0],m[1]+2)); S.pwr('ISO_GND',(m[0],m[1]+2))
p=S.pin('U115',4); assert net('U115',4)=='-12V' and net('C151',1)=='-12V' and net('C151',2)=='ISO_GND'
ry=p[1]+10
S.wire(p,(p[0],ry),(p[0],ry+2)); S.junction((p[0],ry)); S.wire((p[0],ry),(xc,ry)); S.pwr('-12V',(p[0],ry+2))
S.place('C151',xc,ry+3); assert S.pin('C151',1)==(xc,ry); S.pwr('ISO_GND',(xc,ry+6))
S.ptext('C151','Reference',xc+2.5,ry+2,'left'); S.ptext('C151','Value',xc+2.5,ry+4,'left')
S.drop_unused_pwr()
S.ptext('C128','Reference',41.5,79,'right'); S.ptext('C128','Value',41.5,81,'right')   # was on top of the DAC_BUF port
for i,l in enumerate(['Current-sense amplifier, gain 1: I_MON = 1 V/mA.',
                      '-IN reads PUMP_REF (U11 copy of I_SENSE), so the 399k',
                      'input load of U15 is carried by U11, not the electrode.',
                      'Gate sim G3: DC check done, loop stability pending.']):
    text(l,266,62+2*i)
S.save(DST+'/analog-current-pump.kicad_sch')
print('wires',S.stats['wires'],'symbols',len(S.syms))
