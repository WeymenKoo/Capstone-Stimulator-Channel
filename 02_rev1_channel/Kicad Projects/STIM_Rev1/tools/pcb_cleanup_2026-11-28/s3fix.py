"""S3 rework (user review): inner rail zones pulled back 0.5 mm with solid outlines; +-12V rebuilt: octilinear zones
over each LDO-input via cluster, straight trunk under CH4 + spine, branches with 45-degree corners and ends snapped onto
the trunk/spine centreline. usage: s3fix.py in out project.kicad_pro"""
import sys,math,uuid
import numpy as np
from pcbio import *
from kb import fm
from router import Board
from shapely.geometry import LineString,Point,Polygon,box,MultiPoint
from shapely.ops import unary_union,nearest_points
SRC,DST,PRO=sys.argv[1:4]; fl=float; W=0.6; KO=1.5
T,tail=load(SRC); U=lambda:q(str(uuid.uuid4()))
INNER={'In1.Cu','In2.Cu','In3.Cu','In4.Cu'}
# ---- 1. zones: 0.5 mm clearance, solid outline, solid pad connection (not the guards / keep-outs)
for z in kids(T,'zone'):
    nm=kid(z,'name'); nm=str(nm[1]).strip('"') if nm else ''
    ly=kid(z,'layers') or kid(z,'layer'); Ls={str(l).strip('"') for l in ly[1:]}
    if kid(z,'keepout') or not kid(z,'net') or nm.startswith('GUARD') or not(Ls&INNER): continue
    kid(z,'hatch')[1:]=['none','0.5']
    cp=kid(z,'connect_pads'); cp[1:]=['yes',['clearance','0.5']]
    if nm.endswith('FILL_L3_L4'): kid(z,'min_thickness')[1]='0.5'        # no slivers between the rail pours
# ---- 2. remove the old +-12V inner tracks
RAIL={'+12V':'In2.Cu','-12V':'In3.Cu'}
T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]=='segment' and str(kid(x,'net')[1]).strip('"') in RAIL and str(kid(x,'layer')[1]).strip('"')==RAIL[str(kid(x,'net')[1]).strip('"')])]
# ---- 3. octilinear zones over the LDO-input via clusters
def octo(pts,m):
    P=np.array(pts); u=P[:,0]+P[:,1]; v=P[:,0]-P[:,1]
    x0,x1,y0,y1=P[:,0].min()-m,P[:,0].max()+m,P[:,1].min()-m,P[:,1].max()+m
    u0,u1,v0,v1=u.min()-m*1.414*0.75,u.max()+m*1.414*0.75,v.min()-m*1.414*0.75,v.max()+m*1.414*0.75
    big=box(x0,y0,x1,y1)
    hp=lambda a,b,c: Polygon([(-1e3,-1e3),(1e3,-1e3),(1e3,1e3),(-1e3,1e3)]).intersection(  # a*x+b*y<=c
        Polygon([(x,(c-a*x)/b) for x in(-1e3,1e3)]+[(1e3,-1e4*b/abs(b)),(-1e3,-1e4*b/abs(b))]) if b else box(-1e3,-1e3,c/a,1e3))
    g=big
    for a,b,c in((1,1,u1),(-1,-1,-u0),(1,-1,v1),(-1,1,-v0)):
        line=[(x,(c-a*x)/b) for x in(-500,500)]; side=Polygon(line+[(500,-1e4 if b>0 else 1e4),(-500,-1e4 if b>0 else 1e4)])
        g=g.intersection(side)
    return g
vias={}
for v in kids(T,'via'):
    n=str(kid(v,'net')[1]).strip('"')
    if n in RAIL: vias.setdefault(n,[]).append((fl(kid(v,'at')[1]),fl(kid(v,'at')[2])))
CL={'+12V':[(110,149,115,158),(110,158,115,167),(128,149,134,158)],'-12V':[(128,158,134,167)]}
for n,boxes in CL.items():
    for k,bb in enumerate(boxes):
        pts=[p for p in vias[n] if bb[0]<=p[0]<=bb[2] and bb[1]<=p[1]<=bb[3]]
        if len(pts)<2: continue
        g=octo(pts,1.0).simplify(0.01)
        if k==0 and n=='+12V':                   # U5 and U4 clusters on one zone (same column)
            pts2=[p for p in vias[n] if boxes[1][0]<=p[0]<=boxes[1][2] and boxes[1][1]<=p[1]<=boxes[1][3]]
            g=octo(pts+pts2,1.0).simplify(0.01)
        if k==1 and n=='+12V': continue
        T.append(['zone',['net',q(n)],['net_name',q(n)],['layers',q(RAIL[n])],['uuid',U()],['name',q('%s_LDO_IN_%d'%(n.replace('+','P').replace('-','N'),k))],
            ['hatch','none','0.5'],['priority','3'],['connect_pads','yes',['clearance','0.5']],['min_thickness','0.25'],['filled_areas_thickness','no'],
            ['fill','yes',['thermal_gap','0.5'],['thermal_bridge_width','0.5'],['island_removal_mode','1']],
            ['polygon',['pts']+[['xy',fm(x),fm(y)] for x,y in list(g.exterior.coords)[:-1]]]])
        print(n,'cluster zone',k,len(pts),'vias',[tuple(round(c,2) for c in p) for p in list(g.exterior.coords)[:-1]])
save(DST,T,tail)
# ---- 4. route trunk / spine / branches on the inner layer
class IB(Board):
    LAYER='In2.Cu'
    def reload(s):
        Board.reload(s); ex=[]
        for sg in kids(s.T,'segment'):
            if str(kid(sg,'layer')[1]).strip('"')!=s.LAYER: continue
            a,b=kid(sg,'start'),kid(sg,'end'); w=fl(kid(sg,'width')[1])
            ex.append((LineString([(fl(a[1]),fl(a[2])),(fl(b[1]),fl(b[2]))]).buffer(w/2),{'F'},str(kid(sg,'net')[1]).strip('"'),'seg'))
        for z in kids(s.T,'zone'):
            ly=kid(z,'layers') or kid(z,'layer')
            nm=str(kid(z,'name')[1]) if kid(z,'name') else ''
            if kid(z,'net') and not kid(z,'keepout') and [str(l).strip('"') for l in ly[1:]]==[s.LAYER] and '_LDO_IN_' in nm:
                ex.append((Polygon([(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]),{'F'},str(kid(z,'net')[1]).strip('"'),'zone'))
        s.items=[(g,{'F'},n,k) for g,L,n,k in s.items if k=='via' or (k.startswith('pad:') and L>={'F','B'})]+ex
        s.ko=[]
        for z in kids(s.T,'zone'):
            nm=kid(z,'name'); nm=str(nm[1]).strip('"') if nm else ''
            if nm.startswith('NORAIL'): s.ko.append(box(*Polygon([(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]).bounds))
        for f in kids(s.T,'footprint'):              # mounting-hole rule areas live inside the footprints (board coordinates)
            for z in kids(f,'zone'):
                if kid(z,'keepout'): s.keep.append(Polygon([(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]).buffer(0))
        s.keep=[k.buffer(0.8,join_style=2) for k in s.keep]
    def add(s,net,paths,vias,w,via=0.6,drill=0.3):
        n=0
        for L,pts in paths:
            for a,b in zip(pts,pts[1:]):
                if math.hypot(b[0]-a[0],b[1]-a[1])<1e-6: continue
                s.T.append(['segment',['start',fm(a[0]),fm(a[1])],['end',fm(b[0]),fm(b[1])],['width',fm(w)],['layer',q(s.LAYER)],['net',q(net)],['uuid',U()]]); n+=1
        s.reload(); return n
    def clear(s,net,geom):
        for g,L,n,k in s.items:
            if n==net: continue
            if g.distance(geom)<(s.clr(net,n) if n else 0.25)+W/2+0.07: return False
        if any(k.distance(geom)<W/2+KO for k in s.ko): return False
        return all(not k.intersects(geom.buffer(W/2)) for k in s.keep)
def chamfer(pts,c=1.0):
    """replace every 90-degree corner by a 45-degree chamfer"""
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        a,b,d=pts[i-1],pts[i],pts[i+1]
        u=(b[0]-a[0],b[1]-a[1]); v=(d[0]-b[0],d[1]-b[1]); lu,lv=math.hypot(*u),math.hypot(*v)
        if lu<1e-6 or lv<1e-6: continue
        cos=(u[0]*v[0]+u[1]*v[1])/(lu*lv)
        if abs(cos)<0.05:
            k=min(c,lu/2,lv/2)
            out+= [(b[0]-u[0]/lu*k,b[1]-u[1]/lu*k),(b[0]+v[0]/lv*k,b[1]+v[1]/lv*k)]
        else: out.append(b)
    out.append(pts[-1]); return out
def snap(B,net,pts):
    """end points that land inside a same-net track get pulled onto its centreline"""
    segs=[sg for sg in kids(B.T,'segment') if str(kid(sg,'net')[1]).strip('"')==net and str(kid(sg,'layer')[1]).strip('"')==B.LAYER]
    lines=[LineString([(fl(kid(sg,'start')[1]),fl(kid(sg,'start')[2])),(fl(kid(sg,'end')[1]),fl(kid(sg,'end')[2]))]) for sg in segs]
    for idx in(0,-1):
        P=Point(pts[idx]); best=None
        for L in lines:
            d=L.distance(P)
            if d<W/2+0.05 and (best is None or d<best[0]): best=(d,L)
        if best and best[0]>1e-4:
            q_=best[1].interpolate(best[1].project(P)); pts[idx]=(q_.x,q_.y)
    return pts
def connect(B,net,anchor,fixed=None):
    """star: every group joins the group holding the trunk/spine (anchor point), never each other"""
    for it in range(80):
        G=B.groups(net)
        if len(G)<2: return True
        ra=[i for i,g in enumerate(G) if g['F'] is not None and g['F'].distance(Point(anchor))<0.5][0]
        dist=lambda i:G[i]['F'].distance(G[ra]['F'])
        b=min((i for i in range(len(G)) if i!=ra),key=dist); a=ra; d=dist(b)
        if fixed is not None:                     # join the fixed trunk/spine itself, not an earlier branch
            gy=G[b]['F'].centroid.y
            dst=unary_union([fixed,G[ra]['F'].intersection(box(0,gy-5,300,gy+5))])   # spine, or a branch already in this row
            r=B.route(net,G[b],{'F':dst,'B':None},W,res=0.1,margin=6) or B.route(net,G[b],{'F':dst,'B':None},W,res=0.1,margin=40)
            if r is None: print('  FAILED',net,'gap %.1f'%d); return False
            B.add(net,[(L,chamfer(snap(B,net,list(p)))) for L,p in r[0]],[],W); continue
        r=B.route(net,G[a],G[b],W,res=0.1,margin=6) or B.route(net,G[a],G[b],W,res=0.1,margin=30)
        if r is None: print('  FAILED',net,'gap %.1f'%d); return False
        paths=[(L,chamfer(snap(B,net,list(p)))) for L,p in r[0]]
        B.add(net,paths,[],W)
    return True
for net,lay in RAIL.items():
    IB.LAYER=lay; B=IB(DST,PRO); B.xm=0.07
    V=[(g.centroid.x,g.centroid.y) for g,L,n,k in B.items if n==net and k=='via']
    right=[p for p in V if p[0]>185]; ytop=min(y for x,y in right)
    ko4=max(k.bounds[3] for k in B.ko); kx=max(k.bounds[2] for k in B.ko)
    ty=next(y for y in np.arange(ko4+KO+W/2,175,0.1) if B.clear(net,LineString([(136,y),(222,y)])))
    # spine at the far right (under the banana jacks) so the +-9V / 5V / 3V3 pours inside stay whole
    sx=next(x for x in np.arange(235.6 if net=='+12V' else 234.4,kx+KO,-0.1) if B.clear(net,LineString([(x,ytop),(x,ty)])) and B.clear(net,LineString([(x-2,ty),(x,ty-2)])))
    xl=next(x for x in np.arange(134,170,0.1) if B.clear(net,LineString([(x,ty),(sx-2,ty)])))
    print(net,'trunk y %.2f from x %.1f, spine x %.2f to y %.2f'%(ty,xl,sx,ytop))
    B.add(net,[('F',[(xl,ty),(sx-2,ty),(sx,ty-2),(sx,ytop)])],[],W)
    connect(B,net,(sx,(ty+ytop)/2),fixed=LineString([(xl,ty),(sx-2,ty),(sx,ty-2),(sx,ytop)]).buffer(W/2))
    # trim the fixed trunk / spine segments back to their outermost junctions (no dangling ends)
    for sg in [x for x in kids(B.T,'segment') if str(kid(x,'net')[1]).strip('"')==net and str(kid(x,'layer')[1]).strip('"')==lay]:
        a,b=kid(sg,'start'),kid(sg,'end'); Ln=LineString([(fl(a[1]),fl(a[2])),(fl(b[1]),fl(b[2]))])
        if Ln.length<20: continue
        others=[g for g,L,n,k in B.items if n==net and not(k=='seg' and abs(g.area-Ln.buffer(W/2).area)<0.05 and g.distance(Ln.interpolate(0.5,normalized=True))<1e-3)]
        ts=[Ln.project(nearest_points(Ln,g)[0]) for g in others if g.distance(Ln)<0.05]
        t0,t1=min(ts+[Ln.length]),max(ts+[0.0])
        if Ln.project(Point(Ln.coords[0]))==0 and t0>0.01:   # start end dangling
            pass
        q0=Ln.interpolate(min(ts)) if ts else Point(Ln.coords[0]); q1=Ln.interpolate(max(ts)) if ts else Point(Ln.coords[-1])
        a[1],a[2]=fm(q0.x),fm(q0.y); b[1],b[2]=fm(q1.x),fm(q1.y)
    B.save(DST)
