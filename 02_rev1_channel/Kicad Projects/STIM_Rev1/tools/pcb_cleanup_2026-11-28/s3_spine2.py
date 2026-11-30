"""S3c v2: +12V (In2) / -12V (In3) as a straight trunk under CH4's guard keep-out and one straight vertical spine on the
right, >= KO mm from the keep-outs; every drop via then joins the tree (octilinear, keep-outs grown by KO).
usage: s3_spine2.py in out project.kicad_pro fails.json"""
import sys,json,uuid,math
import numpy as np
from router import Board
from pcbio import *
from kb import fm
from shapely.geometry import LineString,box,Point
from shapely.ops import unary_union
SRC,DST,PRO=sys.argv[1:4]; FAILS=json.load(open(sys.argv[4])); fl=float; W=0.6; KO=1.5
class IB(Board):
    LAYER='In2.Cu'
    def reload(s):
        Board.reload(s); ex=[]
        for sg in kids(s.T,'segment'):
            if str(kid(sg,'layer')[1]).strip('"')!=s.LAYER: continue
            a,b=kid(sg,'start'),kid(sg,'end'); w=fl(kid(sg,'width')[1])
            ex.append((LineString([(fl(a[1]),fl(a[2])),(fl(b[1]),fl(b[2]))]).buffer(w/2),{'F'},str(kid(sg,'net')[1]).strip('"'),'seg'))
        s.items=[(g,{'F'},n,k) for g,L,n,k in s.items if k=='via' or (k.startswith('pad:') and L>={'F','B'})]+ex
        s.ko=[]
        for z in kids(s.T,'zone'):
            nm=kid(z,'name'); nm=str(nm[1]).strip('"') if nm else ''
            if nm.startswith('NORAIL'): s.ko.append(box(*__import__('shapely.geometry',fromlist=['Polygon']).Polygon([(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]).bounds))
        s.keep=[k.buffer(0.8,join_style=2) for k in s.keep]
    def add(s,net,paths,vias,w,via=0.6,drill=0.3):
        U=lambda:q(str(uuid.uuid4())); n=0
        for L,pts in paths:
            for a,b in zip(pts,pts[1:]):
                if math.hypot(b[0]-a[0],b[1]-a[1])<1e-6: continue
                s.T.append(['segment',['start',fm(a[0]),fm(a[1])],['end',fm(b[0]),fm(b[1])],['width',fm(w)],['layer',q(s.LAYER)],['net',q(net)],['uuid',U()]]); n+=1
        s.reload(); return n
    def clear(s,net,geom,extra=0.0):
        for g,L,n,k in s.items:
            if n==net: continue
            c=s.clr(net,n) if n else 0.25
            if g.distance(geom)<c+W/2+0.07+extra: return False
        if any(k.distance(geom)<W/2+KO for k in s.ko): return False
        return all(not k.intersects(geom.buffer(W/2)) for k in s.keep)
def connect(B,net):
    for it in range(80):
        G=B.groups(net)
        if len(G)<2: return True
        best=None
        for a in range(len(G)):
            for b in range(a+1,len(G)):
                d=min(G[a][x].distance(G[b][y]) for x in 'FB' for y in 'FB' if G[a].get(x) is not None and G[b].get(y) is not None)
                if best is None or d<best[0]: best=(d,a,b)
        d,a,b=best
        r=B.route(net,G[a],G[b],W,res=0.1,margin=6) or B.route(net,G[a],G[b],W,res=0.1,margin=30)
        if r is None: print('  FAILED',net,'gap %.1f'%d); return False
        B.add(net,r[0],r[1],W)
    return True
T0,tail0=load(SRC); save(DST,T0,tail0)
for net,lay in(('+12V','In2.Cu'),('-12V','In3.Cu')):
    IB.LAYER=lay; B=IB(DST,PRO); B.xm=0.07
    V=[(g.centroid.x,g.centroid.y) for g,L,n,k in B.items if n==net]
    right=[p for p in V if p[0]>185]; ytop=min(y for x,y in right)
    ko4=max(k.bounds[3] for k in B.ko)                       # bottom of CH4's keep-out
    # trunk: lowest-risk horizontal line just under CH4's keep-out
    ty=next(y for y in np.arange(ko4+KO+W/2,175,0.1) if B.clear(net,LineString([(135,y),(222,y)])))
    # spine: first clear vertical line right of every keep-out
    kx=max(k.bounds[2] for k in B.ko)
    sx=next(x for x in np.arange(kx+KO+W/2,226,0.1) if B.clear(net,LineString([(x,ytop),(x,ty)])))
    xl=min(x for x,y in V if 115<x<140 and y>145) if any(115<x<140 and y>145 for x,y in V) else 135
    xl=next(x for x in np.arange(xl,170,0.1) if B.clear(net,LineString([(x,ty),(sx-2,ty)])))
    pts=[(xl,ty),(sx-2,ty),(sx,ty-2),(sx,ytop)]
    path=[('F',pts)]
    print(net,lay,'trunk y %.2f from x %.1f, spine x %.2f up to y %.2f'%(ty,xl,sx,ytop),'clear',B.clear(net,LineString(pts)))
    B.add(net,path,[],W); connect(B,net); B.save(DST)
B=Board(DST,PRO)
for ref,pad in FAILS:
    p=[p for p in B.pads if p['ref']==ref and p['pad']==str(pad)][0]; net=p['net']
    src={'F':box(p['x']-p['w']/2,p['y']-p['h']/2,p['x']+p['w']/2,p['y']+p['h']/2),'B':None}
    dv=unary_union([g for g,L,n,k in B.items if n==net and k=='via'])
    r=B.route(net,src,{'F':dv,'B':dv},0.25,margin=4.0)
    if r is None: print('  FAILED escape',ref,pad); continue
    B.add(net,r[0],r[1],0.25)
B.save(DST)
