"""fid_find.py board : free F.Cu spots for 1 mm fiducials near the four corners (>=5 mm from the edge, 2.5 mm clear of F.Cu copper/pads/vias, outside courtyards and rule areas)."""
import sys,math; sys.path.insert(0,'.')
from pcbio import *
T,_=load(sys.argv[1]); f=float; CLR=float(sys.argv[2]) if len(sys.argv)>2 else 2.5
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
circ=[]; segs=[]; boxes=[]; polys=[]; fz=[]
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); r=math.radians(f(a[3]) if len(a)>3 else 0)
    tr=lambda px,py:(x0+px*math.cos(r)+py*math.sin(r),y0-px*math.sin(r)+py*math.cos(r))
    for p in kids(fp,'pad'):
        L=' '.join(map(str,kid(p,'layers')[1:]))
        if 'F.Cu' in L or '*.Cu' in L:
            s=kid(p,'size'); pa=kid(p,'at'); circ.append((*tr(f(pa[1]),f(pa[2])),math.hypot(f(s[1]),f(s[2]))/2))
    P=[]
    for g in fp:
        if isinstance(g,list) and g and g[0].startswith('fp_') and kid(g,'layer') and 'CrtYd' in str(kid(g,'layer')[1]):
            if g[0]=='fp_circle': c=kid(g,'center'); e=kid(g,'end'); rr=math.hypot(f(e[1])-f(c[1]),f(e[2])-f(c[2])); P+=[tr(f(c[1])-rr,f(c[2])-rr),tr(f(c[1])+rr,f(c[2])+rr)]
            elif g[0]=='fp_poly': P+=[tr(f(q[1]),f(q[2])) for q in kids(kid(g,'pts'),'xy')]
            else:
                for k in('start','end'): P.append(tr(f(kid(g,k)[1]),f(kid(g,k)[2])))
    if P: boxes.append((min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P)))
    for z in kids(fp,'zone'): polys.append([(f(q[1]),f(q[2])) for q in kids(kid(kid(z,'polygon'),'pts'),'xy')])
for x in T:
    if not isinstance(x,list) or not x: continue
    if x[0]=='via': a=kid(x,'at'); circ.append((f(a[1]),f(a[2]),f(kid(x,'size')[1])/2))
    if x[0]=='segment' and 'F.Cu' in str(kid(x,'layer')[1]): segs.append((f(kid(x,'start')[1]),f(kid(x,'start')[2]),f(kid(x,'end')[1]),f(kid(x,'end')[2]),f(kid(x,'width')[1])/2))
    if x[0]=='zone':
        pg=[(f(q[1]),f(q[2])) for q in kids(kid(kid(x,'polygon'),'pts'),'xy')]
        L=' '.join(map(str,(kid(x,'layer') or kid(x,'layers'))[1:]))
        if kid(x,'keepout'): polys.append(pg)
        elif 'F.Cu' in L and not kid(x,'attr'): fz.append((int(kid(x,'priority')[1]) if kid(x,'priority') else 0,nm(x),pg))
def inpoly(p,pg):
    c=False;n=len(pg)
    for i in range(n):
        (x1,y1),(x2,y2)=pg[i],pg[(i+1)%n]
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: c=not c
    return c
def dseg(p,s):
    x1,y1,x2,y2,w=s; dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((p[0]-x1)*dx+(p[1]-y1)*dy)/L)); return math.hypot(p[0]-x1-t*dx,p[1]-y1-t*dy)-w
def dpoly(p,pg): return min(dseg(p,(*pg[i],*pg[(i+1)%len(pg)],0)) for i in range(len(pg)))
def ok(p):
    if not(77<=p[0]<=232 and 57<=p[1]<=185): return False
    if any(math.hypot(p[0]-c[0],p[1]-c[1])-c[2]<CLR for c in circ): return False
    if any(b[0]-1.5<p[0]<b[2]+1.5 and b[1]-1.5<p[1]<b[3]+1.5 for b in boxes): return False
    if any(dseg(p,s)<CLR for s in segs): return False
    if any(inpoly(p,pg) or dpoly(p,pg)<2.0 for pg in polys): return False
    return True
def zone_at(p):
    z=[(pr,n) for pr,n,pg in fz if inpoly(p,pg)]; return max(z)[1] if z else None
def zedge(p):
    return min([dpoly(p,pg) for pr,n,pg in fz]+[99])
for name,t in {'TL':(78,58),'TR':(231,58),'BL':(78,184),'BR':(231,184)}.items():
    best=[]
    for i in range(0,161):
        for j in range(0,161):
            p=(t[0]+(i*0.25 if t[0]<150 else -i*0.25),t[1]+(j*0.25 if t[1]<120 else -j*0.25))
            if ok(p) and zedge(p)>=2.0: best.append((math.hypot(p[0]-t[0],p[1]-t[1]),p,zone_at(p)))
    best.sort(); seen=[]
    for d,p,z in best:
        if all(math.hypot(p[0]-s[0],p[1]-s[1])>4 for s in seen):
            seen.append(p); print(name,p,'zone',z,'dist',round(d,1))
        if len(seen)>=4: break
