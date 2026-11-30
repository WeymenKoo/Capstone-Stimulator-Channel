"""spi1.py in out : stage 1 of the SPI routing. L6 (B.Cu) lanes J4 -> U15 taps -> U8, short F.Cu hops/stubs. Explicit lane geometry, DRC is the judge."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q,parse
T,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
PAD={}
for fp in kids(T,'footprint'):
    r=fp_prop(fp,'Reference')
    if r in('J4','U8','U15','U16','R47'):
        a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0)
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); px,py=f(pa[1]),f(pa[2]); PAD[(r,str(p[1]))]=(round(x0+px*math.cos(t)+py*math.sin(t),4),round(y0-px*math.sin(t)+py*math.cos(t),4),nm(p))
W=0.2; out=[]; cnt=[0,0]
def seg(net,L,a,b):
    if math.dist(a,b)<1e-6: return
    out.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {W}) (layer "{L}") (net "{net}") (uuid "{uuid.uuid4()}"))')); cnt[0]+=1
def via(net,p):
    out.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net "{net}") (uuid "{uuid.uuid4()}"))')); cnt[1]+=1
def path(net,L,pts):
    for a,b in zip(pts,pts[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); assert dx<1e-6 or dy<1e-6 or abs(dx-dy)<1e-6,(net,a,b)
        seg(net,L,a,b)
def P(r,n,net):
    x,y,nn=PAD[(r,n)]; assert nn==net,(r,n,nn,net); return (x,y)
B,F='B.Cu','F.Cu'
def row(x,yr,xe): return [(x,yr+0.5),(x+0.5,yr),(xe,yr)]          # lane north -> 45 deg -> row east
# ---------------- trunks: MISO, SCLK, MOSI  (west of J4, jog east above pin 1)
for net,pin,xw,yj,xe,yrow,vx,vy,tapv in [('/ISO_MISO','8',105.75,100.0,107.5,64.1,125.3,68.4,(107.5,96.0)),
                                         ('/ISO_SCLK','3',106.25,100.3,108.3,64.7,124.5,68.9,(108.3,94.5)),
                                         ('/ISO_MOSI','2',106.75,100.6,109.1,65.3,123.68,67.7,(109.1,97.5))]:
    j=P('J4',pin,net)
    pts=[j,(xw+0.5,j[1]),(xw,j[1]-0.5),(xw,yj),(xe,yj-(xe-xw))]
    r=row(xe,yrow,vx-0.5); pts+=r+[(vx,yrow+0.5),(vx,vy)]
    path(net,B,pts); via(net,(vx,vy)); via(net,tapv)
# U8 pin stubs (F)
u=lambda n,net:P('U8',n,net)
p=u('11','/ISO_MISO'); path('/ISO_MISO',F,[(125.3,68.4),(125.3,p[1]-0.5-(125.3-p[0])),(p[0],p[1]-0.5),p])
p=u('12','/ISO_SCLK'); path('/ISO_SCLK',F,[(124.5,68.9),(124.5,p[1]-0.8-(124.5-p[0])),(p[0],p[1]-0.8),p])
p=u('13','/ISO_MOSI'); assert abs(p[0]-123.68)<0.01; path('/ISO_MOSI',F,[(p[0],67.7),p])
# U15 taps (F)
p=P('U15','12','/ISO_SCLK'); path('/ISO_SCLK',F,[(108.3,94.5),(p[0]-0.5,94.5),(p[0],95.0),p])
p=P('U15','24','/ISO_MISO'); path('/ISO_MISO',F,[(107.5,96.0),(110.05,96.0),(110.6,96.55),(110.6,p[1]-0.55),(111.15,p[1]),p])
p=P('U15','29','/ISO_MOSI'); path('/ISO_MOSI',F,[(109.1,97.5),(110.0,98.4),(110.0,p[1]-0.55),(110.55,p[1]),p])
# fix the MOSI via x to the pad x exactly
# ---------------- U8-only lanes
# CS_DAC: L6 from pin 7
j=P('J4','7','/ISO_CS_DAC'); x=109.9; pts=[j,(x-0.5,j[1]),(x,j[1]-0.5)]+row(x,65.9,122.45)+[(122.95,66.4),(122.95,68.9)]
path('/ISO_CS_DAC',B,pts); via('/ISO_CS_DAC',(122.95,68.9)); p=u('14','/ISO_CS_DAC'); d=p[0]-122.95; path('/ISO_CS_DAC',F,[(122.95,68.9),(122.95,p[1]-0.92-d),(p[0],p[1]-0.92),p])
# LDAC: F hop from pin 6 to via, L6 lane
j=P('J4','6','/ISO_LDAC'); x=110.55; path('/ISO_LDAC',F,[j,(x,j[1])]); via('/ISO_LDAC',(x,j[1]))
path('/ISO_LDAC',B,[(x,j[1])]+row(x,66.5,121.45)+[(121.95,67.0),(121.95,68.3)]); via('/ISO_LDAC',(121.95,68.3))
p=u('18','/ISO_LDAC'); path('/ISO_LDAC',F,[(121.95,68.3),(121.95,69.4),(121.6,69.75),(p[0],69.75),p])
# CLR: L6 from pin 9
j=P('J4','9','/ISO_CLR'); x=111.2; path('/ISO_CLR',B,[j,(x-0.5,j[1]),(x,j[1]-0.5)]+row(x,68.1,118.4)+[(119.2,68.9)]); via('/ISO_CLR',(119.2,68.9))
p=u('20','/ISO_CLR'); d=p[0]-119.2; path('/ISO_CLR',F,[(119.2,68.9),(119.2,p[1]-d),p])
# FAULT_N: F hop from pin 4, L6 lane, via above R47 pad 2
j=P('J4','4','/ISO_FAULT_N'); x=111.85; path('/ISO_FAULT_N',F,[j,(x,j[1])]); via('/ISO_FAULT_N',(x,j[1]))
p=P('R47','2','/ISO_FAULT_N'); path('/ISO_FAULT_N',B,[(x,j[1])]+row(x,68.7,p[0]-0.5)+[(p[0],69.2)]); via('/ISO_FAULT_N',(p[0],69.2)); path('/ISO_FAULT_N',F,[(p[0],69.2),p])
# CS_ADC: F hop from pin 5, L6 lane, lands on U15 pin 13
j=P('J4','5','/ISO_CS_ADC'); x=112.5; path('/ISO_CS_ADC',F,[j,(x,j[1])]); via('/ISO_CS_ADC',(x,j[1]))
p=P('U15','13','/ISO_CS_ADC'); path('/ISO_CS_ADC',B,[(x,j[1])]+row(x,96.3,p[0]-0.3)); via('/ISO_CS_ADC',(p[0]-0.3,96.3)); path('/ISO_CS_ADC',F,[(p[0]-0.3,96.3),(p[0],96.6),p])
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('segments',cnt[0],'vias',cnt[1])
