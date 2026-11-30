"""DAC sheet: supplies as shelves with their rungs at U8's own pins; pull-ups and test points on the pins they serve."""
import sys
from kb import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
net=netfn(load_nets(NET)); S=Sheet(SRC+'/interface-dac-command.kicad_sch'); T=tmpl(SRC+'/analog-current-pump.kicad_sch')
S.strip(('wire','junction','label','no_connect','rectangle')); S.pwr_pool()
S.t[:]=[x for x in S.t if not(isinstance(x,list) and x[0]=='text' and str(x[1])[:3] in('A  ','B  '))]
u='U8'; cx,cy=158,88
S.place(u,cx,cy); S.ptext(u,'Reference',cx-13,cy+30,'right'); S.ptext(u,'Value',cx-13,cy+32,'right')
# supplies
shelf(S,net,u,[9],cy-34,-1,['C52'],sym='+3V3')
shelf(S,net,u,[38,37],cy-50,-1,['C54','C53','C55'],sym='+5V')
shelf(S,net,u,[40,31],cy-34,+1,['C56','C57','C58'],first=12,ser=('R44','+12V'),label='DAC_VCC',flag=True)
gndbar(S,net,u,[10,36,35,41])
shelf(S,net,u,[32,39],cy+34,+1,['C59','C60','C61'],first=12,ser=('R45','-12V'),label='DAC_VSS',flag=True,symdown=True)
# left side
for pn in (12,13,11,14,18,20): stub(S,net,u,pn,'L')
for k,(pn,r) in enumerate(((19,'R46'),(21,'R47'))):
    p=S.pin(u,pn); x=p[0]-(18 if k==0 else 34); y=p[1]; n=net(u,pn)
    S.wire(p,(x,y),(x-4,y)); S.junction((x,y)); S.anylabel(n,(x-4,y),'L')
    S.place(r,x,y-3); assert S.pin(r,2)==(x,y) and net(r,2)==n and net(r,1)=='+3V3'; S.pwr('+3V3',(x,y-6))
    S.ptext(r,'Reference',x-1.5,y-5.5,'right'); S.ptext(r,'Value',x-1.5,y-3.5,'right')
t=[S.pin(u,pn) for pn in (15,16,17)]; bx=t[0][0]-2
for p in t: assert True; S.wire(p,(bx,p[1]))
S.wire((bx,t[0][1]),(bx,t[1][1]),(bx,t[2][1]),(bx,t[2][1]+2)); S.junction((bx,t[1][1])); S.junction((bx,t[2][1])); S.pwr('ISO_GND',(bx,t[2][1]+2))
for pn in (15,16,17): assert net(u,pn)=='ISO_GND'
# right side
for pn in (5,6,7,8): stub(S,net,u,pn,'R')
for k,(pn,tp) in enumerate(((23,'TP43'),(24,'TP44'),(25,'TP45'),(26,'TP46'),(22,'TP47'))):
    p=S.pin(u,pn); x=p[0]+18+10*k; S.wire(p,(x,p[1])); S.place(tp,x,p[1]); assert S.pin(tp,1)==(x,p[1])
    S.ptext(tp,'Reference',x+1,p[1]-4.5,'left'); S.ptext(tp,'Value',x+1,p[1]-2.5,'left')
p=S.pin(u,33); x=p[0]+26; S.wire(p,(x,p[1])); S.label(net(u,33),(p[0]+1,p[1]),'R'); S.place('C62',x,p[1]+3); assert S.pin('C62',1)==(x,p[1]) and net('C62',1)==net(u,33); S.pwr('ISO_GND',(x,p[1]+6))
S.ptext('C62','Reference',x+2.5,p[1]+2,'left'); S.ptext('C62','Value',x+2.5,p[1]+4,'left')
p=S.pin(u,34); x=p[0]+6; S.wire(p,(x,p[1])); S.label(net(u,34),(p[0]+1,p[1]),'R'); S.place('C63',x,p[1]+3); assert S.pin('C63',1)==(x,p[1]) and net('C63',1)==net(u,34); S.pwr('ISO_GND',(x,p[1]+6))
S.ptext('C63','Reference',x+2.5,p[1]+2,'left'); S.ptext('C63','Value',x+2.5,p[1]+4,'left')
for pn in (1,2,3,4,27,28,29,30): S.nc(S.pin(u,pn))
S.drop_unused_pwr()
add_rect(S,T,cx-72,30,cx+92,cy+50); add_text(S,T,'cap','A  DAC81408: supply filters, decoupling at each supply pin, pull-ups, spare-output test points',cx-71,29)
for tb in kids(S.t,'text_box'):
    kid(tb,'at')[1:3]=[mm(cx-72),mm(cy+54)]; kid(tb,'size')[1:]=[mm(164),mm(18)]
S.save(DST+'/interface-dac-command.kicad_sch'); print('DAC wires',S.stats['wires'],'unused hier',set(S.h)-S.hused)
