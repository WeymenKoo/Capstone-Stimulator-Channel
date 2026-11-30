"""Sheet [2] (pass 3): one enable. U19 A-C unused (inputs to GND, outputs open). J3 14/16/18 free. J4 is 1x15."""
import sys, copy
from kb import *
from intent import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
net,p2n=netfn3(NET)
S=Sheet(SRC+'/interface-spi-isolator.kicad_sch'); T=tmpl(SRC+'/analog-current-pump.kicad_sch')
# header 1x18 -> 1x15
ls=kid(S.t,'lib_symbols'); src=[x for x in kids(ls,'symbol') if str(x[1]).startswith('STIM_Rev1:Conn_01x')][0]
ls.append(make_conn(src,15,'STIM_Rev1:Conn_01x15')); ls[:]=[x for x in ls if not(isinstance(x,list) and x[0]=='symbol' and x[1]=='STIM_Rev1:Conn_01x18')]
S.L=libpins(S.t)
j4=S.syms['J4']; kid(j4,'lib_id')[1]=q('STIM_Rev1:Conn_01x15'); prop(j4,'Value')[2]=q('ISO_TEST 1x15 2.54mm')
prop(j4,'Footprint')[2]=q('STIM_Rev1:PinHeader_1x15_P2.54mm_Vertical'); prop(j4,'Description')[2]=q('pin header 1x15, 2.54 mm, vertical')
prop(j4,'Note')[2]=q('Board-side test header. '+', '.join('%d %s'%(i+1,n) for i,n in enumerate(J4N))+'. Pins 1-8 keep the old J4 order. Shunt on 14-15 pulls EN2 of U6, U7, U19 and U20 low = all board-side isolator outputs high-impedance, so the bus can be driven from this header. Open for normal (isolated) operation. No +3V3 on purpose.')
j4[:]=[x for x in j4 if not(isinstance(x,list) and x[0]=='pin' and int(str(x[1]))>15)]
notes=[x for x in kids(S.t,'text') if kid(kid(kid(x,'effects'),'font'),'size')[1]=='1.27']
S.strip(('wire','junction','label','no_connect','polyline','rectangle')); S.t[:]=[x for x in S.t if not any(x is n for n in notes) and not(isinstance(x,list) and x[0]=='text' and str(x[1])[:3] in('A  ','B  ','C  '))]
S.pwr_pool()
OX=11; FY1,FY2=34,152
def st(ref,pin,side,hier=True): return stub(S,net,ref,pin,side,hier=hier)
# A: FPGA connector
jx,jy=42+OX,94
S.place('J3',jx,jy)
for pn in range(3,25):
    if net('J3',pn).startswith('unconnected'): S.nc(S.pin('J3',pn))
    else: st('J3',pn,'L' if pn%2 else 'R')
for (pa,pb,by,val,sy,tp) in ((1,2,jy-16,'+3V3_FPGA',-2,'TP13'),(25,26,jy+16,'GND',2,None)):
    a,b=S.pin('J3',pa),S.pin('J3',pb); assert net('J3',pa)==net('J3',pb)==val
    S.wire(a,(jx-6,a[1]),(jx-6,by)); S.wire(b,(jx+8,b[1]),(jx+8,by))
    xs=[jx-14,jx-6,jx+1,jx+8]+([jx+14] if tp else [])
    S.wire(*[(x,by) for x in xs]); S.wire((jx+1,by),(jx+1,by+sy))
    for x in (jx-6,jx+1,jx+8)[:(3 if tp else 2)]: S.junction((x,by))
    S.pwr('PWR_FLAG',(jx-14,by)); S.pwr(val,(jx+1,by+sy))
    if tp: S.place(tp,jx+14,by)
S.ptext('J3','Reference',jx+1,jy+24); S.ptext('J3','Value',jx+1,jy+26); S.ptext('J3','MPN',jx+1,jy+28)
S.place('TP15',jx+20,jy+22); t=S.pin('TP15',1); S.wire(t,(t[0]-4,t[1])); S.label(net('TP15',1),(t[0]-4,t[1]),'L')
# B: isolators
CELLS={'U6':(108+OX,66,'C16','C18'),'U19':(108+OX,126,'C50','C51'),'U7':(190+OX,66,'C17','C19'),'U20':(190+OX,126,'C100','C101')}
PULL={'ISO_FAULT_N':('R12','up'),'ISO_MISO':('R13','up'),'ISO_LDAC':('R43','up'),'ISO_CLR':('R42','dn')}
for u,(cx,cy,cl,cr) in CELLS.items():
    S.place(u,cx,cy); S.ptext(u,'Reference',cx-8,cy+15,'right'); S.ptext(u,'Value',cx-8,cy+17,'right')
    tied=[pn for pn in (3,4,5,6) if net(u,pn)=='GND']
    for pn in (3,4,5,6):
        if pn not in tied: st(u,pn,'L')
    if tied:                                               # unused inputs: one bar to GND
        ps=[S.pin(u,pn) for pn in tied]; bx=ps[0][0]-4
        for p in ps: S.wire(p,(bx,p[1]))
        S.wire(*[(bx,p[1]) for p in ps]); S.wire((bx,ps[-1][1]),(bx-10,ps[-1][1]),(bx-10,ps[-1][1]+2))
        for p in ps[1:]: S.junction((bx,p[1]))
        S.pwr('GND',(bx-10,ps[-1][1]+2))
    S.nc(S.pin(u,7))
    col=0
    for pn in (14,13,12,11):
        n=net(u,pn); p=S.pin(u,pn)
        if n.startswith('unconnected'): S.nc(p); continue
        if n in PULL:
            r,d=PULL[n]; x=p[0]+(18 if col==0 else 34); col+=1; y=p[1]
            S.wire(p,(x,y),(x+4,y)); S.junction((x,y)); S.anylabel(n,(x+4,y),'R')
            if d=='up':
                S.place(r,x,y-3); assert S.pin(r,2)==(x,y) and net(r,2)==n and net(r,1)=='+3V3'; S.pwr('+3V3',(x,y-6))
                S.ptext(r,'Reference',x+1.5,y-4,'left'); S.ptext(r,'Value',x+1.5,y-2,'left')
            else:
                S.place(r,x,y+3); assert S.pin(r,1)==(x,y) and net(r,1)==n and net(r,2)=='ISO_GND'; S.pwr('ISO_GND',(x,y+6))
                S.ptext(r,'Reference',x+1.5,y+2,'left'); S.ptext(r,'Value',x+1.5,y+4,'left')
        else: st(u,pn,'R')
    st(u,10,'R')
    for (pn,sx,cap,rail,gnd,just) in ((1,-1,cl,'+3V3_FPGA','GND','right'),(16,1,cr,'+3V3','ISO_GND','left')):
        p=S.pin(u,pn); assert net(u,pn)==rail and net(cap,1)==rail and net(cap,2)==gnd,(u,cap)
        x=p[0]; ry=cy-20; xc=cx+sx*14
        S.wire(p,(x,ry),(x,ry-2)); S.wire((x,ry),(xc,ry)); S.junction((x,ry)); S.pwr(rail,(x,ry-2))
        S.place(cap,xc,ry+3); assert S.pin(cap,1)==(xc,ry); S.pwr(gnd,(xc,ry+6))
        S.ptext(cap,'Reference',xc+sx*2.5,ry+2,just); S.ptext(cap,'Value',xc+sx*2.5,ry+4,just)
    for (pa,pb,gnd) in ((2,8,'GND'),(9,15,'ISO_GND')):
        a,b=sorted([S.pin(u,pa),S.pin(u,pb)]); assert net(u,pa)==net(u,pb)==gnd
        m=((a[0]+b[0])//2,a[1]+2)
        S.wire(a,(a[0],m[1]),m,(b[0],m[1]),b); S.wire(m,(m[0],m[1]+2)); S.junction(m); S.pwr(gnd,(m[0],m[1]+2))
for cx in (108+OX,190+OX):
    S.add(['polyline',['pts',['xy',mm(cx),mm(FY1+3)],['xy',mm(cx),mm(FY2-3)]],['stroke',['width','0.5'],['type','dash'],['color','255','0','0','1']],['fill',['type','none']],['uuid',U()]])
# C: test header
hx,hy=281+OX,98
S.place('J4',hx,hy); S.ptext('J4','Reference',hx-5,hy-22); S.ptext('J4','Value',hx-5,hy-20)
for pn in range(1,15): st('J4',pn,'L',hier=False)
p=S.pin('J4',15); S.wire(p,(p[0]-4,p[1]),(p[0]-4,p[1]+2)); S.pwr('ISO_GND',(p[0]-4,p[1]+2))
S.drop_unused_pwr()
for n in list(S.h):                                        # ports that no longer exist
    if n not in S.hused:
        for node in S.h[n]: S.t[:]=[x for x in S.t if x is not node]
add_rect(S,T,16+OX,FY1,72+OX,FY2); add_rect(S,T,75+OX,FY1,257+OX,FY2); add_rect(S,T,260+OX,FY1,292+OX,FY2)
add_text(S,T,'cap','A  FPGA connector J3',17+OX,FY1-1); add_text(S,T,'cap','B  SPI isolators (FPGA side left of each barrier, board side right)',76+OX,FY1-1); add_text(S,T,'cap','C  Test header J4',261+OX,FY1-1)
y=FY2+3
for n in notes:
    s=str(n[1])
    if s.startswith('J4:'): n[1]=q('J4: board-side test points. A shunt on pins 14-15 (ISO_EN2 to ISO_GND) puts every board-side isolator output in high impedance, so the bus can be driven from J4. Leave open for normal use.')
    kid(n,'at')[1:3]=[mm(17+OX),mm(y)]; S.add(n); y+=2
add_text(S,T,'note','ENABLE: one line for all four channels (the FPGA ran out of pins). J3 pins 14, 16, 18 are free; U19 keeps only CLR, its A-C inputs are tied to GND and outputs left open.',17+OX,y)

# D: FPGA interface table (grid of text boxes; the "goes to" cell links to its page)
TB=copy.deepcopy(kids(parse(open(SRC+'/analog-current-pump.kicad_sch').read()),'text_box')[0])
ROWS=[('Red Pitaya E1','Board pin','Net (FPGA side)','Goes to (part it controls, page)','Why',None),
 ('3V3 (pins 1, 2)','J3-1, J3-2','+3V3_FPGA','U6, U7, U19, U20 VCC1 (this page)','powers the FPGA side of the four isolators','#2'),
 ('DIO0_P (pin 3)','J3-3','ADC_BUSY  in','U15 BUSY (page 22)','conversion finished','#22'),
 ('DIO0_N (pin 4)','J3-4','ADC_RST  out','U15, U16 RESET (page 22)','ADC reset after power-up','#22'),
 ('DIO1_P (pin 5)','J3-5','SPI_MISO  in','U8 SDO (page 3); U15, U16 DOUTA (page 22)','SPI read data, one shared line','#3'),
 ('DIO1_N (pin 6)','J3-6','SPI_CS_ADC_B  out','U16 CS (page 22)','selects ADC B','#22'),
 ('DIO2_P (pin 7)','J3-7','SPI_CS_DAC  out','U8 CS (page 3)','selects the DAC','#3'),
 ('DIO2_N (pin 8)','J3-8','ADC_CONVST  out','U15, U16 CONVST (page 22)','starts one simultaneous sample on both ADCs','#22'),
 ('DIO3_P (pin 9)','J3-9','SPI_LDAC  out','U8 LDAC (page 3)','updates all DAC outputs together','#3'),
 ('DIO3_N (pin 10)','J3-10','SPI_CLR  out','U8 CLR (page 3)','low forces every DAC output to 0 V','#3'),
 ('DIO4_P (pin 11)','J3-11','SPI_CS_ADC  out','U15 CS (page 22)','selects ADC A','#22'),
 ('DIO4_N (pin 12)','J3-12','FAULT_N  in','U8 ALMOUT (page 3)','one fault line for all channels, active low','#3'),
 ('DIO5_P (pin 13)','J3-13','SPI_SCLK  out','U8 SCLK (page 3); U15, U16 SCLK (page 22)','SPI clock','#3'),
 ('DIO6_P (pin 15)','J3-15','SPI_MOSI  out','U8 SDI (page 3); U15, U16 SDI (page 22)','SPI write data','#3'),
 ('DIO7_P (pin 17)','J3-17','ENABLE  out','Q103-Q403 > PhotoMOS (pages 7, 11, 15, 19)','one enable for all 4 channels: high = electrodes on','#7'),
 ('pins 14, 16, 18','J3-14, 16, 18','free','-','spare since the single enable',None),
 ('pins 19-24 (NC)','J3-19 to 24','not connected','-','-',None),
 ('GND (pins 25, 26)','J3-25, J3-26','GND','isolator GND1 pins (this page)','FPGA-side return, isolated from ISO_GND','#2')]
for i,r in enumerate(ROWS):
    if i==0: continue
    pn=[int(v) for v in __import__('re').findall(r'J3-(\d+)',r[1])]
    want=r[2].split()[0]
    if want not in('free','not'):
        for p_ in pn: assert net('J3',p_)==want,(r,net('J3',p_))
W=[24,14,20,42,45]; x0=16+OX; y0=170; RH=2.6
add_text(S,T,'cap','D  FPGA interface: what the Red Pitaya drives and reads on J3',x0+1,y0-1)
for i,r in enumerate(ROWS):
    x=x0
    for j,w in enumerate(W):
        n=copy.deepcopy(TB); n[1]=q(r[j]); kid(n,'at')[1:3]=[mm(x),fm((y0+RH*i)*G)]; kid(n,'size')[1:]=[mm(w),fm(RH*G)]; kid(n,'margins')[1:]=['0.6','0.6','0.6','0.6']
        kid(n,'stroke')[:]=['stroke',['width','0.15'],['type','solid'],['color','72','72','72','1']]
        kid(n,'fill')[:]=['fill',['type','color'],['color']+(['225','225','225','1'] if i==0 else ['255','255','255','1'])]
        link=(j==3 and r[5]); f=['font',['face',q('JetBrains Mono')],['size','1.27','1.27']]+([['bold','yes']] if i==0 else [])+[['color']+(['0','70','200','1'] if link else ['0','0','0','1'])]
        kid(n,'effects')[:]=['effects',f,['justify','left','top']]+([['href',q(r[5])]] if link else [])
        kid(n,'uuid')[1]=U(); S.add(n); x+=w
S.save(DST+'/interface-spi-isolator.kicad_sch'); print('[2] wires',S.stats['wires'],'ports removed',sorted(set(S.h)-S.hused))
