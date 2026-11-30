"""tp_find.py board pro : candidate spots for the ISO_GND test pins (1.7 mm THT pad). Not placed, only reported."""
import sys,math,json,fnmatch; sys.path.insert(0,'.')
from pcbio import *
T,_=load(sys.argv[1]); P=json.load(open(sys.argv[2])); f=float
pats=P['net_settings']['netclass_patterns']
def cls(n):
    for p in pats:
        if fnmatch.fnmatchcase(n,p['pattern']): return p['netclass']
    return 'Default'
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
hv=lambda n:cls(n).startswith('HV_') or cls(n)=='PUMP_FLOAT'
segs=[];circ=[];boxes=[];polys=[];inner=[]
for x in T:
    if not isinstance(x,list) or not x: continue
    if x[0]=='segment':
        L=str(kid(x,'layer')[1]); s=(tuple(map(f,kid(x,'start')[1:3])),tuple(map(f,kid(x,'end')[1:3])),f(kid(x,'width')[1])/2,nm(x))
        (inner if 'In' in L else segs).append(s)
    if x[0]=='via': circ.append((f(kid(x,'at')[1]),f(kid(x,'at')[2]),f(kid(x,'size')[1])/2,nm(x)))
    if x[0]=='zone' and kid(x,'keepout'): polys.append([(f(q[1]),f(q[2])) for q in kids(kid(kid(x,'polygon'),'pts'),'xy')])
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); r=math.radians(f(a[3]) if len(a)>3 else 0)
    tr=lambda px,py:(x0+px*math.cos(r)+py*math.sin(r),y0-px*math.sin(r)+py*math.cos(r))
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); s=kid(p,'size'); circ.append((*tr(f(pa[1]),f(pa[2])),math.hypot(f(s[1]),f(s[2]))/2,nm(p)))
    pts=[]
    for g in fp:
        if isinstance(g,list) and g and g[0].startswith('fp_') and kid(g,'layer') and 'CrtYd' in str(kid(g,'layer')[1]):
            if g[0]=='fp_poly': pts+=[tr(f(z[1]),f(z[2])) for z in kids(kid(g,'pts'),'xy')]
            elif g[0]=='fp_circle':
                c=kid(g,'center'); e=kid(g,'end'); rr=math.hypot(f(e[1])-f(c[1]),f(e[2])-f(c[2])); C=tr(f(c[1]),f(c[2])); pts+=[(C[0]-rr,C[1]-rr),(C[0]+rr,C[1]+rr)]
            else: pts+=[tr(f(kid(g,k)[1]),f(kid(g,k)[2])) for k in('start','end') if kid(g,k)]
    if pts: boxes.append((min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)))
    for z in kids(fp,'zone'): polys.append([(f(q[1]),f(q[2])) for q in kids(kid(kid(z,'polygon'),'pts'),'xy')])
def dseg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def inpoly(p,pg):
    c=False;n=len(pg)
    for i in range(n):
        (x1,y1),(x2,y2)=pg[i],pg[(i+1)%n]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: c=not c
    return c
R=0.85
def score(p):
    if not(102<p[0]<234.5 and 54.5<p[1]<187.5): return None
    if any(b[0]-1.4<p[0]<b[2]+1.4 and b[1]-1.4<p[1]<b[3]+1.4 for b in boxes): return None
    for pg in polys:
        if inpoly(p,pg) or min(dseg(p,pg[i],pg[(i+1)%len(pg)]) for i in range(len(pg)))<1.3: return None
    hvmin=99
    for a,b,w,n in segs:
        if abs(a[0]-p[0])>40: continue
        d=dseg(p,a,b)-w-R
        if n=='ISO_GND': continue
        if hv(n):
            hvmin=min(hvmin,d)
            if d<3.0: return None
        elif d<0.6: return None
    for c in circ:
        d=math.hypot(p[0]-c[0],p[1]-c[1])-c[2]-R
        if c[3]=='ISO_GND':
            if d<0.3: return None
            continue
        if hv(c[3]):
            hvmin=min(hvmin,d)
            if d<3.0: return None
        elif d<0.6: return None
    for a,b,w,n in inner:
        if dseg(p,a,b)-w-R<0.4: return None
    return hvmin
A={'TP118':(145.75,69.25),'TP218':(145.75,96.25),'TP318':(145.75,123.25),'TP418':(145.75,150.25),
   'TP130':(204,60),'TP230':(204,87),'TP330':(204,114),'TP430':(204,141),'TP6':(118.5,158),'TP7':(176,180),'TP8':(128,88)}
chosen=[]
for name,t in A.items():
    best=None
    for i in range(-48,49):
        for j in range(-48,49):
            p=(t[0]+i*0.25,t[1]+j*0.25); d=math.dist(p,t)
            if d>12 or (best and d>=best[0]): continue
            if any(math.dist(p,c)<5 for c in chosen): continue
            s=score(p)
            if s is not None: best=(d,p,s)
    if best: chosen.append(best[1]); print(name,'->',best[1],'| %.1f mm from target'%best[0],'| nearest HV copper %.1f mm'%best[2] if best[2]<99 else '| no HV within range')
    else: print(name,'-> no spot within 12 mm of',t)
