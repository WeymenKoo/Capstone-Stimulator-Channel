"""spi2.py in out : SPI stage 2 (0.25 mm grid). BUSY, CONVST, ADC_RST, and SCLK / MOSI / MISO on to U16. CS_ADC lane moved x 114.5 -> 116.0."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q,parse
T,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
PAD={}
for fp in kids(T,'footprint'):
    r=fp_prop(fp,'Reference')
    if r in('J4','U15','U16'):
        a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0)
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); px,py=f(pa[1]),f(pa[2]); PAD[(r,str(p[1]))]=(round(x0+px*math.cos(t)+py*math.sin(t),4),round(y0-px*math.sin(t)+py*math.cos(t),4),nm(p))
def P(r,n,net): x,y,nn=PAD[(r,n)]; assert nn==net,(r,n,nn); return (x,y)
W=0.2; out=[]; B,F='B.Cu','F.Cu'
def seg(net,L,a,b): out.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {W}) (layer "{L}") (net "{net}") (uuid "{uuid.uuid4()}"))'))
def via(net,p): out.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net "{net}") (uuid "{uuid.uuid4()}"))'))
def path(net,L,pts):
    for a,b in zip(pts,pts[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); assert dx<1e-6 or dy<1e-6 or abs(dx-dy)<1e-6,(net,a,b)
        if dx+dy>1e-6: seg(net,L,a,b)
SP=lambda x:(tuple(map(f,kid(x,'start')[1:3])),tuple(map(f,kid(x,'end')[1:3])))
near=lambda a,b:math.dist(a,b)<0.02
def find(net,L,a,b):
    for x in T:
        if isinstance(x,list) and x and x[0]=='segment' and nm(x)==net and str(kid(x,'layer')[1])==L:
            s,e=SP(x)
            if (near(s,a) and near(e,b)) or (near(s,b) and near(e,a)): return x
    raise SystemExit(f'not found {net} {L} {a} {b}')
def split(net,L,a,b,m):
    x=find(net,L,a,b); s,e=SP(x); T.remove(x); path(net,L,[s,m,e])
def findvia(net,p):
    for x in T:
        if isinstance(x,list) and x and x[0]=='via' and nm(x)==net and near(tuple(map(f,kid(x,'at')[1:3])),p): return x
    raise SystemExit(f'via not found {net} {p}')
# ---- CS_ADC: lane 114.5 -> 116.0
n='/ISO_CS_ADC'; j=P('J4','5',n)
for a,b,L in [((114.5,113.25),(114.5,103.0),B),((114.5,103.0),(119.2,98.3),B),((108.5,113.26),(114.49,113.26),F),((114.49,113.26),(114.5,113.25),F)]: T.remove(find(n,L,a,b))
T.remove(findvia(n,(114.5,113.25)))
path(n,F,[j,(108.5,113.25),(116.0,113.25)]); via(n,(116.0,113.25)); path(n,B,[(116.0,113.25),(116.0,101.5),(119.2,98.3)])
# ---- BUSY: L6 west of J4, F stub over the lanes to U15 pin 14
n='/ISO_BUSY'; j=P('J4','13',n); p=P('U15','14',n)
path(n,B,[j,(108.5,133.5),(107.0,132.0),(107.0,122.75),(105.5,121.25),(105.5,115.25),(104.25,114.0),(104.25,103.5),(105.5,102.25),(105.5,100.75),(106.5,99.75),(106.5,95.25)])
via(n,(106.5,95.25)); path(n,F,[(106.5,95.25),(117.25,95.25),(118.5,96.5),(119.0,97.0),p])
# ---- CONVST: J4.11 -> U16 via (121.5,124.5); column A to U15 pin 9
n='/ISO_CONVST'; j=P('J4','11',n); p=P('U15','9',n); findvia(n,(121.5,124.5))
path(n,B,[j,(113.75,128.5),(114.5,128.5),(118.5,124.5),(121.5,124.5)])
path(n,B,[(113.75,128.5),(113.75,103.0),(114.0,102.75),(114.0,101.25),(113.5,100.75),(113.5,93.75),(114.0,93.25),(121.0,93.25),(121.5,93.75),(121.5,95.5)])
via(n,(121.5,95.5)); path(n,F,[(121.5,95.5),p])
# ---- ADC_RST: J4.12 -> U16 via (120.5,125.25); loop east of the CONVST via; column B to U15 pin 11
n='/ISO_ADC_RST'; j=P('J4','12',n); p=P('U15','11',n); findvia(n,(120.5,125.25))
path(n,B,[j,(108.5,131.0),(114.75,131.0),(120.5,125.25),(121.0,125.75),(122.25,125.75),(122.75,125.25),(122.75,124.0),(122.25,123.5),(115.0,123.5),(114.5,123.0),(114.5,101.0),(115.0,100.5),(115.0,94.25),(115.5,93.75),(120.25,93.75),(120.75,94.25),(120.75,96.25)])
via(n,(120.75,96.25)); path(n,F,[(120.75,96.25),(120.5,96.5),p])
# ---- SCLK -> U16 pin 12: via on the U15 tap stub, L6 column, F stub through the gap between CS_ADC_B and ADC_RST
n='/ISO_SCLK'; p=P('U16','12',n)
split(n,F,(108.0,94.5),(119.0,94.5),(116.0,94.5)); via(n,(116.0,94.5))
path(n,B,[(116.0,94.5),(116.0,100.0),(115.5,100.5),(115.5,101.0),(115.25,101.25),(115.25,122.0),(115.75,122.5),(119.75,122.5)]); via(n,(119.75,122.5))
path(n,F,[(119.75,122.5),(119.75,128.5),(120.0,128.75),p])
# ---- MOSI -> U16 pin 29: via on the U15 tap stub, L6 lane, F over the CONVST / RST feeds
n='/ISO_MOSI'; p=P('U16','29',n)
split(n,F,(108.75,100.0),(114.5,105.75),(113.0,104.25)); via(n,(113.0,104.25))
path(n,B,[(113.0,104.25),(113.0,126.75)]); via(n,(113.0,126.75))
path(n,F,[(113.0,126.75),(111.5,126.75),(111.5,138.25),(112.25,139.0),p])
# ---- MISO -> U16 pin 24: F hop from J4.8, L6 under CS_ADC_B, F over the feeds
n='/ISO_MISO'; j=P('J4','8',n); p=P('U16','24',n)
path(n,F,[j,(108.5,121.0),(111.75,121.0),(112.25,121.5)]); via(n,(112.25,121.5))
path(n,B,[(112.25,121.5),(112.25,127.5)]); via(n,(112.25,127.5))
path(n,F,[(112.25,127.5),(112.25,135.75),(113.0,136.5),p])
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('added',len(out))
