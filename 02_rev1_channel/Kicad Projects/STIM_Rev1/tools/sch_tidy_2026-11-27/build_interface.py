"""Re-lay-out sheet [2] Interface - FPGA J3 & SPI Isolator, and merge J4+J7+JP1 into one 1x18 test header."""
import sys, copy
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
p2n=load_nets(NET)
def net(ref,pin): return short(p2n[(ref,str(pin))])
S=Sheet(SRC+'/interface-spi-isolator.kicad_sch')
P=parse(open(SRC+'/analog-current-pump.kicad_sch').read())      # style templates
T_RECT=kids(P,'rectangle')[0]
T_CAP=[x for x in kids(P,'text') if str(x[1]).startswith('B  ')][0]
T_NOTE=[x for x in kids(P,'text') if str(x[1]).startswith('Current-sense')][0]
def rect(x1,y1,x2,y2):
    n=copy.deepcopy(T_RECT); kid(n,'start')[1:]=[mm(x1),mm(y1)]; kid(n,'end')[1:]=[mm(x2),mm(y2)]; kid(n,'uuid')[1]=U(); S.add(n)
def text(tpl,txt,x,y):
    n=copy.deepcopy(tpl); n[1]=q(txt); kid(n,'at')[1:3]=[mm(x),mm(y)]; kid(n,'uuid')[1]=U(); S.add(n)

# ---------- netlist edit: one 1x18 header instead of J4 (1x10) + J7 (1x5) + JP1 ----------
J4NETS=['ISO_MISO','ISO_CS_DAC','ISO_LDAC','ISO_CS_ADC','ISO_FAULT_N','ISO_SCLK','ISO_MOSI','ISO_ENABLE',   # 1-8 unchanged
        'ISO_EN_CH2','ISO_EN_CH3','ISO_EN_CH4','ISO_CLR',                                                     # 9-12 (were J7 1-4)
        'ISO_CS_ADC_B','ISO_CONVST','ISO_ADC_RST','ISO_BUSY',                                                 # 13-16 new
        'ISO_EN2','ISO_GND']                                                                                  # 17-18: shunt here = old JP1
for i in range(8): assert net('J4',i+1)==J4NETS[i]
ls=kid(S.t,'lib_symbols')
src=[x for x in kids(ls,'symbol') if x[1]=='STIM_Rev1:Conn_01x10'][0]
def make_1x18(src,prefix):
    n=copy.deepcopy(src); n[1]=q(prefix+'Conn_01x18')
    prop(n,'Value')[2]=q('Conn_01x18'); kid(prop(n,'Value'),'at')[1:3]=['0','-25.4']
    kid(prop(n,'Reference'),'at')[1:3]=['0','22.86']
    prop(n,'Description')[2]=q(str(prop(n,'Description')[2]).replace('01x10','01x18'))
    u=kid(n,'symbol'); u[1]=q('Conn_01x18_1_1')
    rs=kids(u,'rectangle'); ps=kids(u,'pin'); body,small,pt=rs[0],rs[1],ps[0]
    u[:]=[u[0],u[1]]
    b=copy.deepcopy(body); kid(b,'start')[1:]=['-1.27','21.59']; kid(b,'end')[1:]=['1.27','-24.13']; u.append(b)
    for i in range(18):
        y=20.32-2.54*i; r=copy.deepcopy(small); kid(r,'start')[1:]=['-1.27',fm(y+0.127)]; kid(r,'end')[1:]=['0',fm(y-0.127)]; u.append(r)
    for i in range(18):
        y=20.32-2.54*i; p=copy.deepcopy(pt); kid(p,'at')[1:]=['-5.08',fm(y),'0']; kid(p,'name')[1]=q('Pin_%d'%(i+1)); kid(p,'number')[1]=q(str(i+1)); u.append(p)
    return n
ls.append(make_1x18(src,'STIM_Rev1:'))
ls[:]=[x for x in ls if not(isinstance(x,list) and x[0]=='symbol' and x[1] in('STIM_Rev1:Conn_01x10','STIM_Rev1:Conn_01x05','STIM_Rev1:Jumper'))]
S.L=libpins(S.t)
j4=S.syms['J4']; kid(j4,'lib_id')[1]=q('STIM_Rev1:Conn_01x18')
prop(j4,'Value')[2]=q('ISO_TEST 1x18 2.54mm')
prop(j4,'Footprint')[2]=q('STIM_Rev1:PinHeader_1x18_P2.54mm_Vertical')
prop(j4,'Description')[2]=q('pin header 1x18, 2.54 mm, vertical')
prop(j4,'Note')[2]=q('Board-side test header (replaces J4 1x10, J7 1x5 and JP1). '+', '.join('%d %s'%(i+1,n) for i,n in enumerate(J4NETS))+'. Pins 1-8 keep the old J4 order. Shunt on 17-18 pulls EN2 of U6, U7, U19 and U20 low = all board-side isolator outputs high-impedance, so the bus can be driven from this header. Open for normal (isolated) operation. No +3V3 on purpose.')
have={str(x[1]) for x in kids(j4,'pin')}
idx=max(i for i,x in enumerate(j4) if isinstance(x,list) and x[0]=='pin')
for k,i in enumerate(range(11,19)): j4.insert(idx+1+k,['pin',q(str(i)),['uuid',U()]])
S.remove_sym('J7'); S.remove_sym('JP1')
for i in range(18): p2n[('J4',str(i+1))]='/'+J4NETS[i]

# ---------- clear connectivity graphics, rebuild ----------
notes=[x for x in kids(S.t,'text') if not str(x[1]).startswith('FPGA Connector')]
S.strip(('wire','junction','label','no_connect','polyline')); S.t[:]=[x for x in S.t if not any(x is n for n in notes)]
S.pwr_pool()
OX=11; FY1,FY2=34,158
def stub(ref,pin,side,n=4,hier=True):
    p=S.pin(ref,pin); e=(p[0]-n,p[1]) if side=='L' else (p[0]+n,p[1]); S.wire(p,e)
    (S.anylabel if hier else S.label)(net(ref,pin),e,side)

# Block A: FPGA connector
jx,jy=42+OX,94
S.place('J3',jx,jy)
for pn in range(3,19): stub('J3',pn,'L' if pn%2 else 'R')
for pn in range(19,25): S.nc(S.pin('J3',pn))
for (pa,pb,by,val,sy,flag,tp) in ((1,2,jy-16,'+3V3_FPGA',-2,'#PWR057','TP13'),(25,26,jy+16,'GND',2,'#PWR064',None)):
    a,b=S.pin('J3',pa),S.pin('J3',pb); assert net('J3',pa)==net('J3',pb)==val
    S.wire(a,(jx-6,a[1]),(jx-6,by)); S.wire(b,(jx+8,b[1]),(jx+8,by))
    xs=[jx-14,jx-6,jx+1,jx+8]+([jx+14] if tp else [])
    S.wire(*[(x,by) for x in xs]); S.wire((jx+1,by),(jx+1,by+sy))
    for x in (jx-6,jx+1,jx+8)[:(3 if tp else 2)]: S.junction((x,by))
    S.pool[ 'PWR_FLAG'].remove(flag); S.place(flag,jx-14,by)
    S.pwr(val,(jx+1,by+sy))
    if tp: S.place(tp,jx+14,by)
S.ptext('J3','Reference',jx+1,jy+24); S.ptext('J3','Value',jx+1,jy+26); S.ptext('J3','MPN',jx+1,jy+28)
S.place('TP15',jx+20,jy+22); t=S.pin('TP15',1); S.wire(t,(t[0]-4,t[1])); S.label(net('TP15',1),(t[0]-4,t[1]),'L')

# Block B: isolators, 2 x 2, every cell the same geometry
CELLS={'U6':(108+OX,66,'C16','C18'),'U19':(108+OX,126,'C50','C51'),'U7':(190+OX,66,'C17','C19'),'U20':(190+OX,126,'C100','C101')}
PULL={'ISO_FAULT_N':('R12','up'),'ISO_MISO':('R13','up'),'ISO_LDAC':('R43','up'),'ISO_CLR':('R42','dn')}
for u,(cx,cy,cl,cr) in CELLS.items():
    S.place(u,cx,cy); S.ptext(u,'Reference',cx-8,cy+15,'right'); S.ptext(u,'Value',cx-8,cy+17,'right')
    for pn in (3,4,5,6): stub(u,pn,'L')
    S.nc(S.pin(u,7))
    col=0
    for pn in (14,13,12,11):
        n=net(u,pn); p=S.pin(u,pn)
        if n in PULL:
            r,d=PULL[n]; x=p[0]+(18 if col==0 else 34); col+=1; y=p[1]
            S.wire(p,(x,y),(x+4,y)); S.junction((x,y)); S.anylabel(n,(x+4,y),'R')
            if d=='up':
                S.place(r,x,y-3); assert S.pin(r,2)==(x,y) and net(r,2)==n and net(r,1)=='+3V3'; S.pwr('+3V3',(x,y-6))
                S.ptext(r,'Reference',x+1.5,y-4,'left'); S.ptext(r,'Value',x+1.5,y-2,'left')
            else:
                S.place(r,x,y+3); assert S.pin(r,1)==(x,y) and net(r,1)==n and net(r,2)=='ISO_GND'; S.pwr('ISO_GND',(x,y+6))
                S.ptext(r,'Reference',x+1.5,y+2,'left'); S.ptext(r,'Value',x+1.5,y+4,'left')
        else: stub(u,pn,'R')
    stub(u,10,'R')
    for (pn,sx,cap,rail,gnd,just) in ((1,-1,cl,'+3V3_FPGA','GND','right'),(16,1,cr,'+3V3','ISO_GND','left')):
        p=S.pin(u,pn); assert net(u,pn)==rail and net(cap,1)==rail and net(cap,2)==gnd,(u,cap)
        x=p[0]; ry=cy-20; xc=cx+sx*14
        S.wire(p,(x,ry),(x,ry-2)); S.wire((x,ry),(xc,ry)); S.junction((x,ry)); S.pwr(rail,(x,ry-2))
        S.place(cap,xc,ry+3); assert S.pin(cap,1)==(xc,ry); S.pwr(gnd,(xc,ry+6))
        S.ptext(cap,'Reference',xc+sx*2.5,ry+2,just); S.ptext(cap,'Value',xc+sx*2.5,ry+4,just); S.unhide(cap,'Value')
    for (pa,pb,gnd) in ((2,8,'GND'),(9,15,'ISO_GND')):
        a,b=sorted([S.pin(u,pa),S.pin(u,pb)]); assert net(u,pa)==net(u,pb)==gnd
        m=((a[0]+b[0])//2,a[1]+2)
        S.wire(a,(a[0],m[1]),m,(b[0],m[1]),b); S.wire(m,(m[0],m[1]+2)); S.junction(m); S.pwr(gnd,(m[0],m[1]+2))
for cx in (108+OX,190+OX):   # isolation barrier, one dashed line per column
    S.add(['polyline',['pts',['xy',mm(cx),mm(FY1+3)],['xy',mm(cx),mm(FY2-3)]],['stroke',['width','0.5'],['type','dash'],['color','255','0','0','1']],['fill',['type','none']],['uuid',U()]])

# Block C: test header
hx,hy=281+OX,98
S.place('J4',hx,hy); S.ptext('J4','Reference',hx-5,hy-22); S.ptext('J4','Value',hx-5,hy-20)
for pn in range(1,18): stub('J4',pn,'L',hier=False)
p=S.pin('J4',18); S.wire(p,(p[0]-4,p[1]),(p[0]-4,p[1]+2)); S.pwr('ISO_GND',(p[0]-4,p[1]+2))
S.drop_unused_pwr()

# frames, captions, notes
rect(16+OX,FY1,72+OX,FY2); rect(75+OX,FY1,257+OX,FY2); rect(260+OX,FY1,292+OX,FY2)
text(T_CAP,'A  FPGA connector J3',17+OX,FY1-1)
text(T_CAP,'B  SPI isolators (FPGA side left of each barrier, board side right)',76+OX,FY1-1)
text(T_CAP,'C  Test header J4',261+OX,FY1-1)
y=FY2+4
for n in notes:
    kid(n,'at')[1:3]=[mm(17+OX),mm(y)]; S.add(n); y+=2
text(T_NOTE,'J4: board-side test points. A shunt on pins 17-18 (ISO_EN2 to ISO_GND) puts every board-side isolator output in high impedance, so the bus can be driven from J4. Leave open for normal use.',17+OX,y); y+=2
text(T_NOTE,'R12, R13, R43 pull FAULT_N, MISO and LDAC high and R42 pulls CLR low while the isolator outputs are high impedance or unpowered (DAC held in clear).',17+OX,y)
S.save(DST+'/interface-spi-isolator.kicad_sch')
print('wires',S.stats['wires'],'symbols',len(S.syms),'unused hier',set(S.h)-S.hused)
