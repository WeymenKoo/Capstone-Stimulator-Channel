"""ADC front end: each buffer gets its two decoupling caps as rungs at its own supply pins (clamp-sheet geometry)."""
import sys
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
net=netfn(load_nets(NET)); S=Sheet(SRC+'/interface-adc-frontend.kicad_sch')
reg=lambda x,y: y<95 or (x>195 and y>95)
strip_region(S,reg); region_pool(S,reg,97001)
S.t[:]=[x for x in S.t if not(isinstance(x,list) and x[0]=='text' and str(x[1]).startswith('C  Decoupling'))]
CELLS=[('U21','C82','C83'),('U22','C84','C85'),('U23','C86','C87'),('U24','C88','C89')]
oy=62
for i,(u,cp,cn) in enumerate(CELLS):
    ox=48+68*i; S.place(u,ox,oy)
    p=S.pin(u,3); S.wire(p,(p[0]-4,p[1])); S.hlabel(net(u,3),(p[0]-4,p[1]),'L')
    a=S.pin(u,5); assert net(u,5)=='+9V' and net(cp,1)=='+9V' and net(cp,2)=='ISO_GND'
    S.wire(a,(a[0],oy-12),(a[0],oy-14)); S.junction((a[0],oy-12)); S.pwr('+9V',(a[0],oy-14)); S.wire((a[0],oy-12),(ox+12,oy-12))
    S.place(cp,ox+12,oy-9); assert S.pin(cp,1)==(ox+12,oy-12); S.pwr('ISO_GND',(ox+12,oy-6))
    S.ptext(cp,'Reference',ox+14.5,oy-10,'left'); S.ptext(cp,'Value',ox+14.5,oy-8,'left')
    b=S.pin(u,2); assert net(u,2)=='-9V' and net(cn,1)=='-9V' and net(cn,2)=='ISO_GND'
    S.wire(b,(b[0],oy+8),(b[0],oy+10)); S.junction((b[0],oy+8)); S.pwr('-9V',(b[0],oy+10),rot=180); S.wire((b[0],oy+8),(ox+12,oy+8))
    S.place(cn,ox+12,oy+11); assert S.pin(cn,1)==(ox+12,oy+8); S.pwr('ISO_GND',(ox+12,oy+14))
    S.ptext(cn,'Reference',ox+14.5,oy+10,'left'); S.ptext(cn,'Value',ox+14.5,oy+12,'left')
    o=S.pin(u,1); f=S.pin(u,4); assert net(u,1)==net(u,4)
    S.wire(o,(ox+32,oy),(ox+36,oy)); S.junction((ox+32,oy)); S.hlabel(net(u,1),(ox+36,oy),'R')
    S.wire(f,(ox-8,f[1]),(ox-8,oy+20),(ox+32,oy+20),(ox+32,oy))
S.drop_unused_pwr()
for r in kids(S.t,'rectangle'):
    if float(kid(r,'end')[1])/G>300: kid(r,'end')[1]=mm(314)
S.save(DST+'/interface-adc-frontend.kicad_sch'); print('FE wires',S.stats['wires'])
