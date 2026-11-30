"""spi3.py in out : systematic re-route J4 -> U15 / U16 (0.25 mm grid), chain nets first.
Kept: isolator -> J4 stubs, the L6 trunks / lanes to U8 and the U8 fan-out, hop vias for LDAC and FAULT_N.
ADC top pins are reached by a top-layer fan (rows 0.75 mm apart) from vias on the L6 lanes; lanes are 0.75 mm apart."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse
T,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
lay=lambda x:str(kid(x,'layer')[1]).strip('"')
SP=lambda x:(tuple(map(f,kid(x,'start')[1:3])),tuple(map(f,kid(x,'end')[1:3])))
# ---------------- rip-up
rm=0
def drop(x):
    global rm; T.remove(x); rm+=1
for x in [x for x in T if isinstance(x,list) and x and x[0] in('segment','via')]:
    n=nm(x)
    if x[0]=='via':
        p=tuple(map(f,kid(x,'at')[1:3]))
        if n in('/ISO_SCLK','/ISO_MOSI','/ISO_MISO') and p[1]>80: drop(x)
        elif n in('/ISO_CONVST','/ISO_ADC_RST','/ISO_BUSY','/ISO_CS_ADC','/ISO_CS_ADC_B'): drop(x)
        continue
    s,e=SP(x); L=lay(x); xm=max(s[0],e[0]); ym=min(s[1],e[1])
    if n in('/ISO_SCLK','/ISO_MOSI','/ISO_MISO'):
        if (L=='F.Cu' and xm>108.6 and ym>80) or (L=='B.Cu' and xm>109.5 and ym>90): drop(x)
    elif n in('/ISO_CONVST','/ISO_ADC_RST','/ISO_CS_ADC','/ISO_CS_ADC_B'):
        if L=='B.Cu' or xm>108.6: drop(x)
    elif n=='/ISO_BUSY':
        if L=='B.Cu' or xm>108.6 or ym<100: drop(x)
    elif n=='Net-(U16-BUSY)': drop(x)
print('ripped',rm)
PAD={}
for fp in kids(T,'footprint'):
    r=fp_prop(fp,'Reference')
    if r in('J4','U15','U16','TP48'):
        a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0)
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); px,py=f(pa[1]),f(pa[2]); PAD[(r,str(p[1]))]=(round(x0+px*math.cos(t)+py*math.sin(t),4),round(y0-px*math.sin(t)+py*math.cos(t),4),nm(p))
def P(r,n,net): x,y,nn=PAD[(r,n)]; assert nn==net,(r,n,nn); return (x,y)
tdv=None
for x in T:
    if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops'): tdv=dump(kid(x,'teardrops')); break
from ksx import dump
for x in T:
    if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops'): tdv=dump(kid(x,'teardrops')); break
W=0.2; out=[]; B,F='B.Cu','F.Cu'
def seg(net,L,a,b): out.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {W}) (layer "{L}") (net "{net}") (uuid "{uuid.uuid4()}"))'))
def via(net,p): out.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") {tdv} (net "{net}") (uuid "{uuid.uuid4()}"))'))
def path(net,L,pts):
    for a,b in zip(pts,pts[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); assert dx<1e-6 or dy<1e-6 or abs(dx-dy)<1e-6,(net,a,b)
        if dx+dy>1e-6: seg(net,L,a,b)
def fan(net,v,pin):                      # F.Cu row from a via east to an ADC top pin: row, 0.25 chamfer, drop into the pad
    path(net,F,[v,(pin[0]-0.25,v[1]),(pin[0],v[1]+0.25),pin])
# ================= 1. chain nets with three loads
n='/ISO_MOSI'; j=P('J4','2',n); a=P('U15','29',n); b=P('U16','29',n)
path(n,F,[j,(108.5,105.75),(113.75,105.75),a]); via(n,(113.75,105.75))
path(n,B,[(113.75,105.75),(113.75,123.75),(112.25,125.25),(112.25,139.0)]); via(n,(112.25,139.0)); path(n,F,[(112.25,139.0),b])
n='/ISO_MISO'; j=P('J4','8',n); a=P('U15','24',n); b=P('U16','24',n)
path(n,F,[j,(108.5,121.0),(113.0,121.0)]); via(n,(113.0,121.0))
path(n,B,[(113.0,103.25),(113.0,121.0),(113.0,123.75),(111.5,125.25),(111.5,136.5)])
via(n,(113.0,103.25)); path(n,F,[(113.0,103.25),a]); via(n,(111.5,136.5)); path(n,F,[(111.5,136.5),b])
n='/ISO_SCLK'; j=P('J4','3',n); a=P('U15','12',n); b=P('U16','12',n)
path(n,F,[j,(108.5,108.25),(114.5,108.25)]); via(n,(114.5,108.25))
path(n,B,[(115.0,95.0),(115.0,103.5),(114.5,104.0),(114.5,108.25),(114.5,128.0)])
via(n,(115.0,95.0)); fan(n,(115.0,95.0),a); via(n,(114.5,128.0)); fan(n,(114.5,128.0),b)
# ================= 2. chain nets with two loads: top-layer rows straight from J4 to U16, L6 lane up to U15
n='/ISO_CONVST'; j=P('J4','11',n); a=P('U15','9',n); b=P('U16','9',n)
path(n,F,[j,(109.75,128.5),(111.75,126.5),(115.25,126.5),(b[0]-0.25,126.5),(b[0],126.75),b]); via(n,(115.25,126.5))
path(n,B,[(115.25,126.5),(115.25,104.0),(115.75,103.5),(115.75,93.5)]); via(n,(115.75,93.5)); fan(n,(115.75,93.5),a)
n='/ISO_ADC_RST'; j=P('J4','12',n); a=P('U15','11',n); b=P('U16','11',n)
path(n,F,[j,(108.5,131.0),(109.75,131.0),(113.5,127.25),(116.0,127.25),(b[0]-0.25,127.25),(b[0],127.5),b]); via(n,(116.0,127.25))
path(n,B,[(116.0,127.25),(116.0,104.0),(116.5,103.5),(116.5,94.25)]); via(n,(116.5,94.25)); fan(n,(116.5,94.25),a)
# ================= 3. single-load nets
n='/ISO_CS_ADC'; j=P('J4','5',n); a=P('U15','13',n)
path(n,F,[j,(108.5,113.25),(116.75,113.25)]); via(n,(116.75,113.25))
path(n,B,[(116.75,113.25),(116.75,104.0),(117.25,103.5),(117.25,95.75)]); via(n,(117.25,95.75)); fan(n,(117.25,95.75),a)
n='/ISO_CS_ADC_B'; j=P('J4','10',n); b=P('U16','13',n)
path(n,F,[j,(108.5,125.75),(113.5,125.75)]); via(n,(113.5,125.75)); path(n,B,[(113.5,125.75),(113.5,128.75)]); via(n,(113.5,128.75)); fan(n,(113.5,128.75),b)
n='/ISO_BUSY'; j=P('J4','13',n); a=P('U15','14',n)
path(n,B,[j,(108.5,133.5),(107.0,132.0),(107.0,122.75),(105.5,121.25),(105.5,115.25),(104.25,114.0),(104.25,103.5),(105.5,102.25),(105.5,100.75),(106.5,99.75),(106.5,96.5)])
via(n,(106.5,96.5)); fan(n,(106.5,96.5),a)
n='Net-(U16-BUSY)'; t=P('TP48','1',n); b=P('U16','14',n)
d=129.5-t[1]; path(n,F,[t,(t[0]-d,129.5),(b[0]-0.25,129.5),(b[0],129.75),b])
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('added',len(out),'TP48 at',t)
