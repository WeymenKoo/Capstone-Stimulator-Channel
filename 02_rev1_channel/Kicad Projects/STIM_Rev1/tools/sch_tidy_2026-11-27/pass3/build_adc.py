"""ADC sheet (pass 3): long aligned port columns; reference and regulator caps wired as nested rungs from their pins."""
import sys
from kb import *
from intent import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
net,p2n=netfn3(NET); S=Sheet(SRC+'/interface-adc-readback.kicad_sch'); T=tmpl(SRC+'/analog-current-pump.kicad_sch')
S.strip(('wire','junction','label','no_connect','rectangle')); S.pwr_pool()
spare_txt=[x for x in kids(S.t,'text') if str(x[1]).startswith('Spare inputs')][0]
S.t[:]=[x for x in S.t if not(isinstance(x,list) and x[0]=='text' and (str(x[1]).startswith('Decoupling') or str(x[1])[:3] in('A  ','B  ')))]
cx=140; CW=0.84; FLAG=2.2
CELL={'U15':(68,['C64','C65','C66','C67'],'C68',['C72','C71','C69','C70']),'U16':(142,['C73','C74','C75','C76'],'C77',['C81','C80','C78','C79'])}
LEFT=(9,11,12,13,29,24,14); RIGHT=(49,51,53,55,57,59,61,63)
for u,(cy,c5,c3,cref) in CELL.items():
    S.place(u,cx,cy); S.ptext(u,'Reference',cx-18,cy-21.2,'left'); S.ptext(u,'Value',cx-13,cy-21.2,'left')
    xs5=shelf(S,net,u,[1,37,38,48],cy-28,-1,c5,pitch=17,sym='+5V',bar=True)
    shelf(S,net,u,[23,3,4,5,6,7,34],cy-28,+1,[c3],first=18,sym='+3V3',bar=True)
    gndbar(S,net,u,[2,26,35,40,41,47,43,46,50,52,54,56,58,60,62,64,8,10,16,17,18,19,20,21,22,30,31,32,33])
    # left column: the longest label starts at the centre of the far-left cap
    named=[p for p in LEFT if not p2n[(u,str(p))].startswith('Net-(')]
    xL=round(min(xs5)+FLAG+CW*max(len(net(u,p)) for p in named)+0.49)
    for pn in LEFT:
        p=S.pin(u,pn); S.wire(p,(xL if pn in named else xL+4,p[1]))
        if pn in named: S.anylabel(net(u,pn),(xL,p[1]),'L')
        else:
            tp='TP48'; S.place(tp,xL+4,p[1]); assert S.pin(tp,1)==(xL+4,p[1]) and p2n[(tp,'1')]==p2n[(u,str(pn))]
            S.ptext(tp,'Value',xL+2,p[1],'right'); S.ptext(tp,'Reference',xL-7.5,p[1],'right')
    for pn in (15,25,27,28): S.nc(S.pin(u,pn))
    # reference / regulator caps: nested rungs, lowest row shortest
    px=S.pin(u,42)[0]; xc=[px+8+19*k for k in range(4)]
    for k,(pn,c) in enumerate(zip((39,36,44,42),(cref[3],cref[2],cref[1],cref[0]))):
        p=S.pin(u,pn); x=xc[k]; n=net(u,pn); assert net(c,1)==n and net(c,2)=='ISO_GND',(c,n)
        if pn==44:
            b=S.pin(u,45); assert net(u,45)==n
            S.wire(p,(p[0]+2,p[1]),(x,p[1])); S.wire(b,(b[0]+2,b[1]),(p[0]+2,p[1])); S.junction((p[0]+2,p[1]))
        else: S.wire(p,(x,p[1]))
        S.label(n,(p[0]+3,p[1]),'R'); S.place(c,x,p[1]+3); assert S.pin(c,1)==(x,p[1]); S.pwr('ISO_GND',(x,p[1]+6))
        S.ptext(c,'Reference',x+2.5,p[1]+2,'left'); S.ptext(c,'Value',x+2.5,p[1]+4,'left')
    # right column: the longest label ends at the far-right cap
    hier=[p for p in RIGHT if net(u,p) in S.h]
    xR=round(xc[-1]-FLAG-CW*max(len(net(u,p)) for p in hier)-0.49)
    for pn in RIGHT:
        p=S.pin(u,pn); x=xR if pn in hier else xR-14
        S.wire(p,(x,p[1])); (S.anylabel if pn in hier else S.label)(net(u,pn),(x,p[1]),'R')
ys=CELL['U16'][0]+32
for i,(r,tp) in enumerate((('R48','TP49'),('R49','TP50'),('R50','TP51'),('R51','TP52'))):
    x=cx+60+24*i; n=net(r,1); assert net(r,2)=='ISO_GND' and net(tp,1)==n
    S.place(r,x,ys+3); assert S.pin(r,1)==(x,ys); S.pwr('ISO_GND',(x,ys+6)); S.ptext(r,'Reference',x+2,ys+2,'left'); S.ptext(r,'Value',x+2,ys+4,'left')
    S.wire((x,ys),(x,ys-2)); S.label(n,(x,ys-2),'L'); S.wire((x,ys),(x+4,ys)); S.junction((x,ys)); S.place(tp,x+4,ys)
    S.ptext(tp,'Reference',x+5,ys-4.5,'left'); S.ptext(tp,'Value',x+5,ys-2.5,'left')
kid(spare_txt,'at')[1:3]=[mm(cx+50),mm(ys-8)]
S.drop_unused_pwr()
add_rect(S,T,cx-106,30,cx+148,98); add_text(S,T,'cap','A  ADC A (U15): channel currents and electrode voltages',cx-105,29)
add_rect(S,T,cx-106,106,cx+148,186); add_text(S,T,'cap','B  ADC B (U16): return current, rail monitors, spare inputs',cx-105,105)
for tb in kids(S.t,'text_box'):
    kid(tb,'at')[1:3]=[mm(16),mm(194)]; kid(tb,'size')[1:]=[mm(154),mm(28)]
S.save(DST+'/interface-adc-readback.kicad_sch'); print('ADC wires',S.stats['wires'],'xL',xL-cx,'xR',xR-cx,'unused hier',set(S.h)-S.hused)
