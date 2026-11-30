"""ADC sheet: one cell per AD7606B with its decoupling at its own pins; reference/regulator caps as a rung row beside the pins."""
import sys
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
p2n=load_nets(NET); net=netfn(p2n); S=Sheet(SRC+'/interface-adc-readback.kicad_sch'); T=tmpl(SRC+'/analog-current-pump.kicad_sch')
S.strip(('wire','junction','label','no_connect','rectangle')); S.pwr_pool()
spare_txt=[x for x in kids(S.t,'text') if str(x[1]).startswith('Spare inputs')][0]
S.t[:]=[x for x in S.t if not(isinstance(x,list) and x[0]=='text' and str(x[1]).startswith('Decoupling'))]
cx=140
CELL={'U15':(68,['C64','C65','C66','C67'],'C68',['C72','C71','C69','C70']),'U16':(142,['C73','C74','C75','C76'],'C77',['C81','C80','C78','C79'])}
for u,(cy,c5,c3,cref) in CELL.items():
    S.place(u,cx,cy); S.ptext(u,'Reference',cx-18,cy-21.2,'left'); S.ptext(u,'Value',cx-13,cy-21.2,'left')
    shelf(S,net,u,[1,37,38,48],cy-28,-1,c5,pitch=17,sym='+5V',bar=True)
    shelf(S,net,u,[23,3,4,5,6,7,34],cy-28,+1,[c3],first=18,sym='+3V3',bar=True)
    gndbar(S,net,u,[2,26,35,40,41,47,43,46,50,52,54,56,58,60,62,64,8,10,16,17,18,19,20,21,22,30,31,32,33])
    for pn in (9,11,12,13,29,24,14):
        if p2n[(u,str(pn))].startswith('Net-('):
            p=S.pin(u,pn); x=p[0]-18; S.wire(p,(x,p[1])); tp='TP48'; S.place(tp,x,p[1]); assert S.pin(tp,1)==(x,p[1]) and p2n[(tp,'1')]==p2n[(u,str(pn))]
            S.ptext(tp,'Reference',x-1,p[1]-4.5,'right'); S.ptext(tp,'Value',x-1,p[1]-2.5,'right')
        else: stub(S,net,u,pn,'L')
    for pn in (15,25,27,28): S.nc(S.pin(u,pn))
    for pn in (49,51,53,55,57,59,61,63): stub(S,net,u,pn,'R',n=4 if net(u,pn) in S.h else 16)
    stub(S,net,u,42,'R',hier=False)
    a,b=S.pin(u,44),S.pin(u,45); assert net(u,44)==net(u,45)
    S.wire(a,(a[0]+2,a[1]),(a[0]+4,a[1])); S.junction((a[0]+2,a[1])); S.wire(b,(b[0]+2,b[1]),(a[0]+2,a[1])); S.label(net(u,44),(a[0]+4,a[1]),'R')
    for pn in (36,39): stub(S,net,u,pn,'R',hier=False)
    yr=cy+10
    for i,(c,pn) in enumerate(zip(cref,(42,44,36,39))):
        x=cx+50+17*i; assert net(c,1)==net(u,pn) and net(c,2)=='ISO_GND',(c,pn)
        S.place(c,x,yr+3); S.wire((x,yr),(x,yr-2)); S.label(net(c,1),(x,yr-2),'R'); S.pwr('ISO_GND',(x,yr+6))
        S.ptext(c,'Reference',x+2.5,yr+2,'left'); S.ptext(c,'Value',x+2.5,yr+4,'left')
# spare inputs of U16
ys=CELL['U16'][0]+32
for i,(r,tp) in enumerate((('R48','TP49'),('R49','TP50'),('R50','TP51'),('R51','TP52'))):
    x=cx+60+24*i; n=net(r,1); assert net(r,2)=='ISO_GND' and net(tp,1)==n
    S.place(r,x,ys+3); assert S.pin(r,1)==(x,ys); S.pwr('ISO_GND',(x,ys+6)); S.ptext(r,'Reference',x+2,ys+2,'left'); S.ptext(r,'Value',x+2,ys+4,'left')
    S.wire((x,ys),(x,ys-2)); S.label(n,(x,ys-2),'L'); S.wire((x,ys),(x+4,ys)); S.junction((x,ys)); S.place(tp,x+4,ys)
    S.ptext(tp,'Reference',x+5,ys-4.5,'left'); S.ptext(tp,'Value',x+5,ys-2.5,'left')
kid(spare_txt,'at')[1:3]=[mm(cx+50),mm(ys-8)]
e=kid(spare_txt,'effects'); kid(kid(e,'font'),'size')[1:]=['1.27','1.27']
S.drop_unused_pwr()
add_rect(S,T,cx-106,30,cx+148,98); add_text(S,T,'cap','A  ADC A (U15): channel currents and electrode voltages',cx-105,29)
add_rect(S,T,cx-106,106,cx+148,186); add_text(S,T,'cap','B  ADC B (U16): return current, rail monitors, spare inputs',cx-105,105)
for tb in kids(S.t,'text_box'):
    kid(tb,'at')[1:3]=[mm(16),mm(194)]; kid(tb,'size')[1:]=[mm(154),mm(28)]
S.save(DST+'/interface-adc-readback.kicad_sch'); print('ADC wires',S.stats['wires'],'unused hier',set(S.h)-S.hused)
