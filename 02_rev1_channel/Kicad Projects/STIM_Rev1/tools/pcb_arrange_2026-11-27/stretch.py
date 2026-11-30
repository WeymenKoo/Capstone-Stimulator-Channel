"""Board stretch: channel pitch 24 -> 24+PA mm, channels + return cluster DX mm towards the panel edge, board DH mm taller.
Copper follows the pads it is attached to. usage: stretch.py in out PA DX DH"""
import sys,math,collections
from pcbio import *
from kb import fm
from geom import xf,crt
SRC,DST=sys.argv[1],sys.argv[2]; PA,DX,DH=map(float,sys.argv[3:6])
T,tail=load(SRC)
def fl(v): return float(v)
EDGE_Y=172.0     # anything of the outline at or below this moves with the bottom edge
BOTTOM={'H2','H3','H6','J1','J2','U1','TP4'}
def fshift(f):
    sn=kid(f,'sheetname'); s=str(sn[1]).strip('"') if sn else '/'; a=kid(f,'at'); x,y=fl(a[1]),fl(a[2]); ref=fp_prop(f,'Reference')
    onb=72<=x<=237 and 52<=y<=176
    if s.startswith('/CH'): return (DX,PA*(int(s[3])-1)) if onb else None
    if not onb: return None
    if s.startswith('/[20]'): return (DX,DH)
    if ref in BOTTOM: return (0.0,DH)
    return (0.0,0.0)
def mv(node,d):
    for x in node:
        if isinstance(x,list):
            if x and x[0] in('xy','start','end','at','mid','center') and len(x)>=3:
                try: x[1]=fm(fl(x[1])+d[0]); x[2]=fm(fl(x[2])+d[1])
                except ValueError: pass
            else: mv(x,d)
# pads before moving
PAD=collections.defaultdict(list)   # net -> (x,y,halfsize,shift)
FS={}
for f in kids(T,'footprint'):
    d=fshift(f); FS[id(f)]=d
    if d is None: continue
    g=xf(f)
    for p in kids(f,'pad'):
        n=kid(p,'net')
        if n is None: continue
        pa=kid(p,'at'); sz=kid(p,'size'); PAD[str(n[1])].append((*g(fl(pa[1]),fl(pa[2])),max(fl(sz[1]),fl(sz[2]))/2+0.05,d))
def netof(x): n=kid(x,'net'); return str(n[1]) if n else ''
def padat(net,x,y):
    best=None
    for px,py,h,d in PAD.get(net,()):
        dd=math.hypot(px-x,py-y)
        if dd<=h and (best is None or dd<best[0]): best=(dd,d)
    return best[1] if best else None
def nearest(net,x,y):
    c=[(math.hypot(px-x,py-y),d) for px,py,h,d in PAD.get(net,())]
    return min(c)[1] if c else ((DX if x>130 else 0.0),0.0)
# copper components per net
items=[x for x in T if isinstance(x,list) and x and x[0] in('segment','via','arc')]
def pts(x): return [(fl(kid(x,'at')[1]),fl(kid(x,'at')[2]))] if x[0]=='via' else [(fl(kid(x,k)[1]),fl(kid(x,k)[2])) for k in('start','end')]
par={}
def find(a):
    while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
    return a
for x in items:
    n=netof(x); P=[(n,round(p[0],3),round(p[1],3)) for p in pts(x)]
    for p in P[1:]: par[find(P[0])]=find(p)
    find(P[0])
comp=collections.defaultdict(set)
for k in list(par): comp[find(k)].add(k)
nodeshift={}; stat=collections.Counter()
for root,nodes in comp.items():
    net=root[0]; at={k:padat(net,k[1],k[2]) for k in nodes}; sh={v for v in at.values() if v is not None}
    if len(sh)==1: s=sh.pop(); stat['rigid']+=1; nodeshift.update({k:s for k in nodes})
    elif not sh: stat['no pad']+=1; s=nearest(net,*list(nodes)[0][1:]); nodeshift.update({k:s for k in nodes})
    else:
        stat['stretched']+=1
        for k in nodes: nodeshift[k]=at[k] if at[k] is not None else None
        # free nodes: take the shift of the nearest fixed node along the copper (BFS)
        adj=collections.defaultdict(set)
        for x in items:
            if netof(x)!=net: continue
            P=[(net,round(p[0],3),round(p[1],3)) for p in pts(x)]
            if P[0] in nodes and len(P)>1: adj[P[0]].add(P[1]); adj[P[1]].add(P[0])
        front=[k for k in nodes if nodeshift[k] is not None]
        while front:
            nx=[]
            for k in front:
                for m in adj[k]:
                    if nodeshift.get(m) is None: nodeshift[m]=nodeshift[k]; nx.append(m)
            front=nx
        for k in nodes:
            if nodeshift[k] is None: nodeshift[k]=nearest(net,k[1],k[2])
skew=0
for x in items:
    n=netof(x)
    if x[0]=='via': mv([x],nodeshift[(n,round(pts(x)[0][0],3),round(pts(x)[0][1],3))])
    else:
        ds=[]
        for k in('start','end'):
            e=kid(x,k); d=nodeshift[(n,round(fl(e[1]),3),round(fl(e[2]),3))]; ds.append(d); e[1]=fm(fl(e[1])+d[0]); e[2]=fm(fl(e[2])+d[1])
        if ds[0]!=ds[1]:
            s,e=kid(x,'start'),kid(x,'end'); dx,dy=abs(fl(s[1])-fl(e[1])),abs(fl(s[2])-fl(e[2]))
            if x[0]=='arc' or not(dx<1e-6 or dy<1e-6 or abs(dx-dy)<1e-6): skew+=1; print('  skewed',n,s[1:],e[1:])
            if x[0]=='arc': mv([kid(x,'mid')],ds[0])
        elif x[0]=='arc': mv([kid(x,'mid')],ds[0])
# zones
NAMED={}
for z in kids(T,'zone'):
    nm=kid(z,'name'); nm=str(nm[1]).strip('"') if nm else ''
    if nm:
        NAMED[nm]=z
        for p in kids(kid(kid(z,'polygon'),'pts'),'xy'):
            if fl(p[2])>EDGE_Y: p[2]=fm(fl(p[2])+DH)
        z[:]=[c for c in z if not(isinstance(c,list) and c and c[0]=='filled_polygon')]
        continue
    P=[(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]; cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P)
    if not(72<=cx<=237 and 52<=cy<=176): continue
    mv([z],nearest(netof(z),cx,cy)); stat['zones moved']+=1
# footprints
for f in kids(T,'footprint'):
    d=FS[id(f)]
    if d and d!=(0.0,0.0): a=kid(f,'at'); a[1]=fm(fl(a[1])+d[0]); a[2]=fm(fl(a[2])+d[1]); stat['footprints moved']+=1
# outline
for k in('gr_line','gr_arc'):
    for g in kids(T,k):
        if 'Edge.Cuts' in str(kid(g,'layer')):
            for c in g[1:]:
                if isinstance(c,list) and c[0] in('start','end','mid') and fl(c[2])>=EDGE_Y: c[2]=fm(fl(c[2])+DH)
save(DST,T,tail); print(dict(stat),'skewed segments',skew)
