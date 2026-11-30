"""DAC sheet (pass 3): ports broken out in long aligned columns, pull-ups beyond the label column, test points in one column, no frame."""
import sys
from kb import *
from intent import *
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
net,p2n=netfn3(NET); S=Sheet(SRC+'/interface-dac-command.kicad_sch')
S.strip(('wire','junction','label','no_connect','rectangle')); S.pwr_pool()
S.t[:]=[x for x in S.t if not(isinstance(x,list) and x[0]=='text' and str(x[1])[:3] in('A  ','B  '))]
u='U8'; cx,cy=166,90
S.place(u,cx,cy); S.ptext(u,'Reference',cx-13,cy+30,'right'); S.ptext(u,'Value',cx-13,cy+32,'right')
shelf(S,net,u,[9],cy-34,-1,['C52'],sym='+3V3')
xs5=shelf(S,net,u,[38,37],cy-50,-1,['C54','C53','C55'],sym='+5V')
xsv=shelf(S,net,u,[40,31],cy-34,+1,['C56','C57','C58'],first=12,ser=('R44','+12V'),label='DAC_VCC',flag=True)
gndbar(S,net,u,[10,36,35,41])
shelf(S,net,u,[32,39],cy+34,+1,['C59','C60','C61'],first=12,ser=('R45','-12V'),label='DAC_VSS',flag=True,symdown=True)
CW=0.84; FLAG=2.2
# left: inputs. Longest label starts at the centre of the far-left shelf cap
ports=(12,13,11,14,18,20); xL=round(min(xs5)+FLAG+CW*max(len(net(u,p)) for p in ports)+0.49)
for pn in ports:
    p=S.pin(u,pn); S.wire(p,(xL,p[1])); S.anylabel(net(u,pn),(xL,p[1]),'L')
for k,(pn,r) in enumerate(((19,'R46'),(21,'R47'))):
    p=S.pin(u,pn); x=min(xs5)-7-18*k; y=p[1]; n=net(u,pn)
    S.place(r,x,y-3); assert S.pin(r,2)==(x,y) and net(r,2)==n and net(r,1)=='+3V3'; S.pwr('+3V3',(x,y-6))
    S.ptext(r,'Reference',x-1.5,y-5.5,'right'); S.ptext(r,'Value',x-1.5,y-3.5,'right')
    if n in S.h: S.wire(p,(x,y),(x-4,y)); S.junction((x,y)); S.hlabel(n,(x-4,y),'L')
    else: S.wire(p,(x,y)); S.label(n,(p[0]-2,y),'L')
t=[S.pin(u,pn) for pn in (15,16,17)]; bx=t[0][0]-2
for pn in (15,16,17): assert net(u,pn)=='ISO_GND'
for p in t: S.wire(p,(bx,p[1]))
S.wire((bx,t[0][1]),(bx,t[1][1]),(bx,t[2][1]),(bx,t[2][1]+2)); S.junction((bx,t[1][1])); S.junction((bx,t[2][1])); S.pwr('ISO_GND',(bx,t[2][1]+2))
# right: outputs. Longest label ends at the far-right shelf part
outs=(5,6,7,8); xR=round(max(xsv)-FLAG-CW*max(len(net(u,p)) for p in outs)-0.49)
for pn in outs:
    p=S.pin(u,pn); S.wire(p,(xR,p[1])); S.anylabel(net(u,pn),(xR,p[1]),'R')
for pn,tp in ((23,'TP43'),(24,'TP44'),(25,'TP45'),(26,'TP46'),(22,'TP47')):
    p=S.pin(u,pn); xt=xR-3; S.wire(p,(xt,p[1])); S.place(tp,xt,p[1]); assert S.pin(tp,1)==(xt,p[1]) and p2n[(tp,'1')]==p2n[(u,str(pn))]
    S.ptext(tp,'Reference',xt+2,p[1],'left'); S.ptext(tp,'Value',xt+6.5,p[1],'left')
for pn,c,dx in ((33,'C62',26),(34,'C63',6)):
    p=S.pin(u,pn); x=p[0]+dx; S.wire(p,(x,p[1])); S.label(net(u,pn),(p[0]+1,p[1]),'R'); S.place(c,x,p[1]+3); assert S.pin(c,1)==(x,p[1]) and net(c,1)==net(u,pn); S.pwr('ISO_GND',(x,p[1]+6))
    S.ptext(c,'Reference',x+2.5,p[1]+2,'left'); S.ptext(c,'Value',x+2.5,p[1]+4,'left')
for pn in (1,2,3,4,27,28,29,30): S.nc(S.pin(u,pn))
S.drop_unused_pwr()
for tb in kids(S.t,'text_box'):
    kid(tb,'at')[1:3]=[mm(cx-84),mm(cy+54)]; kid(tb,'size')[1:]=[mm(168),mm(18)]
S.save(DST+'/interface-dac-command.kicad_sch'); print('DAC wires',S.stats['wires'],'xL',xL-cx,'xR',xR-cx,'unused hier',set(S.h)-S.hused)
