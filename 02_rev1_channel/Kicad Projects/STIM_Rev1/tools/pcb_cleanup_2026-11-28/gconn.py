"""Ground-pad connectivity: which SMD pads of the ground nets have no copper path to a via / THT pad (= to the plane)."""
import sys,math,collections
from pcbio import *
fl=float
def padgeo(f):
    a=kid(f,'at'); X,Y=fl(a[1]),fl(a[2]); r=math.radians(fl(a[3]) if len(a)>3 else 0); out=[]
    for p in kids(f,'pad'):
        pa=kid(p,'at'); sz=kid(p,'size'); w,h=fl(sz[1]),fl(sz[2]); ang=(fl(pa[3]) if len(pa)>3 else 0)
        if abs((ang%180)-90)<1: w,h=h,w
        px,py=fl(pa[1]),fl(pa[2]); gx,gy=X+px*math.cos(r)+py*math.sin(r),Y-px*math.sin(r)+py*math.cos(r)
        n=kid(p,'net'); out.append(dict(ref=fp_prop(f,'Reference'),pad=str(p[1]).strip('"'),x=gx,y=gy,w=w,h=h,net=str(n[1]).strip('"') if n else '',
            kind=str(p[2]),layers=str(kid(p,'layers')),shape=str(p[3]),fx=X,fy=Y))
    return out
def analyse(T,nets=('ISO_GND','GND')):
    pads=[p for f in kids(T,'footprint') for p in padgeo(f)]
    segs=[(fl(kid(s,'start')[1]),fl(kid(s,'start')[2]),fl(kid(s,'end')[1]),fl(kid(s,'end')[2]),fl(kid(s,'width')[1]),str(kid(s,'layer')[1]).strip('"'),str(kid(s,'net')[1]).strip('"')) for s in kids(T,'segment')]
    vias=[(fl(kid(v,'at')[1]),fl(kid(v,'at')[2]),fl(kid(v,'size')[1]),str(kid(v,'net')[1]).strip('"')) for v in kids(T,'via')]
    par={}
    def F(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    def U(a,b): par[F(a)]=F(b)
    def inpad(p,x,y,m=0.05): return abs(x-p['x'])<=p['w']/2+m and abs(y-p['y'])<=p['h']/2+m
    res={}
    for net in nets:
        par.clear()
        P=[p for p in pads if p['net']==net]; S=[s for s in segs if s[6]==net]; V=[v for v in vias if v[3]==net]
        for i,p in enumerate(P):
            if p['kind']=='thru_hole': U(('p',i),'PLANE')
        for j,v in enumerate(V):
            U(('v',j),'PLANE')
            for i,p in enumerate(P):
                if inpad(p,v[0],v[1],0.0): U(('p',i),('v',j))
        for k,s in enumerate(S):
            for (x,y) in((s[0],s[1]),(s[2],s[3])):
                for i,p in enumerate(P):
                    if inpad(p,x,y): U(('s',k),('p',i))
                for j,v in enumerate(V):
                    if math.hypot(v[0]-x,v[1]-y)<v[2]/2: U(('s',k),('v',j))
                for k2,s2 in enumerate(S):
                    if k2!=k and s2[5]==s[5] and any(math.hypot(x-a,y-b)<0.01 for a,b in((s2[0],s2[1]),(s2[2],s2[3]))): U(('s',k),('s',k2))
        res[net]=[p for i,p in enumerate(P) if F(('p',i))!=F('PLANE')]
    return pads,segs,vias,res
if __name__=='__main__':
    T,_=load(sys.argv[1]); pads,segs,vias,res=analyse(T)
    for n,L in res.items():
        print(n,len(L),collections.Counter(p['ref'] for p in L).most_common())
    print('via sizes',collections.Counter((v[2]) for v in vias))
    for v in kids(T,'via')[:1]: print(v)
