"""S3 rework 3 (user): +-12V as tracks again (trunk under CH4, spine under the banana jacks, one branch per row), built so
every bend and junction is a shared vertex and every end sits on a via / pin centre. ISO_GND / GND on L3-L4 as explicit
zones whose outlines sit 0.5 mm from the rail zones (no big low-priority fill underneath).
usage: s3T.py in out project.kicad_pro"""
import sys,math,uuid
import numpy as np
from pcbio import *
from kb import fm
from router import Board
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
SRC,DST,PRO=sys.argv[1:4]; fl=float; W=0.6; CL=0.5; KO=1.5; G=0.5
T,tail=load(SRC); U=lambda:q(str(uuid.uuid4())); R4=lambda p:(round(p[0],4),round(p[1],4))
RAIL={'+12V':'In2.Cu','-12V':'In3.Cu'}
lay_of=lambda z:[str(l).strip('"') for l in (kid(z,'layers') or kid(z,'layer'))[1:]]
nm_of=lambda z:str(kid(z,'name')[1]).strip('"') if kid(z,'name') else ''
# ---- 1. clean: old +-12V inner tracks, the low-priority fills, earlier L pours
T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]=='segment' and str(kid(x,'net')[1]).strip('"') in RAIL and str(kid(x,'layer')[1]).strip('"')==RAIL[str(kid(x,'net')[1]).strip('"')])]
DROP=('ISO_GND_FILL_L3_L4','GND_FPGA_FILL_L3_L4','P12V_L3','N12V_L4','ISO_GND_BOT_L3_L4','GND_FPGA_L3_TOP','GND_FPGA_L3_BOT','GND_FPGA_L4')
T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]=='zone' and nm_of(x) in DROP)]
# ---- 2. zones: explicit outlines, 0.5 mm apart
P=lambda pts:['polygon',['pts']+[['xy',fm(x),fm(y)] for x,y in pts]]
NINE=[(133+G,52.5),(236.5,52.5),(236.5,170),(118+G,170),(118+G,148+G),(133+G,148+G)]
for z in kids(T,'zone'):
    if kid(z,'keepout') or not(set(lay_of(z))&{'In2.Cu','In3.Cu'}): continue
    for fp in kids(z,'filled_polygon'): z.remove(fp)                  # stale fills: KiCad refills
    if nm_of(z) in('P9V_L3','N9V_L4'): z[z.index(kid(z,'polygon'))]=P(NINE)
def pour(net,layers,name,pts):
    T.append(['zone',['net',q(net)],['net_name',q(net)],['layers']+[q(l) for l in layers],['uuid',U()],['name',q(name)],['hatch','none','0.5'],['priority','2'],
        ['connect_pads','yes',['clearance','0.5']],['min_thickness','0.25'],['filled_areas_thickness','no'],
        ['fill','yes',['thermal_gap','0.5'],['thermal_bridge_width','0.5'],['island_removal_mode','1']],P(pts)])
Rc=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
pour('ISO_GND',['In2.Cu','In3.Cu'],'ISO_GND_BOT_L3_L4',Rc(99.6,170+G,236.5,189.5))
pour('GND',['In2.Cu'],'GND_FPGA_L3_TOP',Rc(72.5,52.5,91.6,86-G)); pour('GND',['In2.Cu'],'GND_FPGA_L3_BOT',Rc(72.5,144+G,91.6,189.5))
pour('GND',['In3.Cu'],'GND_FPGA_L4',Rc(72.5,52.5,91.6,160-G))
save(DST,T,tail)
# ---- 3. tracks
class IB(Board):
    LAYER='In2.Cu'
    def clr(s,a,b): return CL
    def reload(s):
        Board.reload(s); ex=[]; s.norail=[]
        for sg in kids(s.T,'segment'):
            if str(kid(sg,'layer')[1]).strip('"')!=s.LAYER: continue
            a,b=kid(sg,'start'),kid(sg,'end'); w=fl(kid(sg,'width')[1])
            ex.append((LineString([(fl(a[1]),fl(a[2])),(fl(b[1]),fl(b[2]))]).buffer(w/2),{'F'},str(kid(sg,'net')[1]).strip('"'),'seg'))
        for z in kids(s.T,'zone'):
            pg=Polygon([(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')])
            if nm_of(z).startswith('NORAIL'): s.norail.append(pg)
            if kid(z,'net') and not kid(z,'keepout') and lay_of(z)==[s.LAYER] and '_LDO_IN_' in nm_of(z): ex.append((pg,{'F'},str(kid(z,'net')[1]).strip('"'),'zone'))
        s.items=[(g,{'F'},n,k) for g,L,n,k in s.items if k=='via' or (k.startswith('pad:') and L>={'F','B'})]+ex
        for f in kids(s.T,'footprint'):
            for z in kids(f,'zone'):
                if kid(z,'keepout'): s.keep.append(Polygon([(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]).buffer(0))
        s.keep_raw=list(s.keep); s.keep=[k.buffer(0.8,join_style=2) for k in s.keep]
    def clear(s,net,geom,cl=CL,ko=0.5,raw=False):
        for g,L,n,k in s.items:
            if n!=net and g.distance(geom)<cl+W/2: return False
        if any(k.distance(geom)<W/2+ko for k in s.norail): return False
        return all(not k.intersects(geom.buffer(W/2)) for k in (s.keep_raw if raw else s.keep))
def chamfer(pts,c):
    out=[pts[0]]
    for i in range(1,len(pts)-1):
        a,b,d=pts[i-1],pts[i],pts[i+1]; u=(b[0]-a[0],b[1]-a[1]); v=(d[0]-b[0],d[1]-b[1]); lu,lv=math.hypot(*u),math.hypot(*v)
        if abs((u[0]*v[0]+u[1]*v[1])/(lu*lv))<0.05:
            k=min(c,lu/2,lv/2); out+=[(b[0]-u[0]/lu*k,b[1]-u[1]/lu*k),(b[0]+v[0]/lv*k,b[1]+v[1]/lv*k)]
        else: out.append(b)
    out.append(pts[-1]); return out
def link(B,net,srcs,dsts,geomd=None):
    """grid route between exact grid nodes: best of all sources; returns chamfered vertex list or None"""
    best=None
    for Pn in srcs:
        dg=geomd if geomd is not None else unary_union([Point(d).buffer(0.2) for d in dsts])
        r=B.route(net,{'F':Point(Pn).buffer(0.2),'B':None},{'F':dg,'B':None},W,res=0.1,margin=6,layers=('F',),src_cells=[Pn],dst_cells=dsts)
        if r is None: continue
        p=[R4(x) for x in r[0][0][1]]; L=LineString(p).length
        if best is None or L<best[0]: best=(L,p)
    if best is None: return None
    p=best[1]
    for c in(1.0,0.5):
        pc=[R4(x) for x in chamfer(p,c)]
        if B.clear(net,LineString(pc),cl=0.3): return pc
    return p
SEG=[]; rep=[]
def emit(net,lay,pts):
    pts=[R4(p) for p in pts]
    for a,b in zip(pts,pts[1:]):
        if a!=b: SEG.append((net,lay,a,b))
for net,lay in RAIL.items():
    IB.LAYER=lay; B=IB(DST,PRO); B.xm=0.0
    vias=[R4((fl(kid(v,'at')[1]),fl(kid(v,'at')[2]))) for v in kids(B.T,'via') if str(kid(v,'net')[1]).strip('"')==net]
    right=sorted([v for v in vias if v[0]>185],key=lambda v:v[1]); left=[v for v in vias if v[0]<185]
    pin=[R4((p['x'],p['y'])) for p in B.pads if p['net']==net and p['ref']=='U1'][0]
    ko4=max(k.bounds[3] for k in B.norail)
    # trunk row (on the 0.1 grid) and spine column
    sx0=235.6 if net=='+12V' else 234.4
    ty=next(y for y in np.round(np.arange(math.ceil((ko4+KO+W/2)*10)/10,169,0.1),1) if B.clear(net,LineString([(137,y),(sx0-8,y)])))
    ytop=right[0][1]
    sx=next(x for x in np.round(np.arange(sx0,224,-0.1),1) if B.clear(net,LineString([(x,ytop),(x,ty-2),(x-2,ty)])))
    # rows of vias on the right; one branch per row, at the exact y of its leftmost via
    rows=[]
    for v in right:
        if rows and v[1]-rows[-1][-1][1]<3: rows[-1].append(v)
        else: rows.append([v])
    junc=[]
    for k,row in enumerate(rows):
        row=sorted(row); v0=row[0]; br=None
        cands=[[v0,(sx,v0[1])]]+[[v0,(a,v0[1]),(a+abs(d),v0[1]+d),(sx,v0[1]+d)] for d in(0.6,-0.6,1.2,-1.2,1.8,-1.8,2.4,-2.4,3.0,-3.0) for a in np.round(np.arange(v0[0]+0.6,sx-6,0.6),2)]
        for c in cands:
            if B.clear(net,LineString(c)): br=c; break
        how='straight' if br is not None and len(br)==2 else 'one 45 jog'
        if br is None:                                   # grid route on a grid through the via centre, ending on the spine
            for cl in(CL,0.35):
                B.clr=lambda a,b,cl=cl:cl
                ys=np.arange(v0[1]-10,v0[1]+10,0.05)
                r=B.route(net,{'F':Point(v0).buffer(0.2),'B':None},{'F':LineString([(sx,v0[1]-10),(sx,v0[1]+10)]).buffer(0.2),'B':None},W,res=0.1,margin=3,layers=('F',),src_cells=[v0],dst_cells=[(sx,y) for y in ys],snap=v0)
                B.clr=lambda a,b:CL
                if r is None: continue
                p=[R4(x) for x in r[0][0][1]]; a,b=p[-2],p[-1]
                if abs(a[1]-b[1])<1e-6: p[-1]=(sx,b[1])
                elif abs(abs(a[0]-b[0])-abs(a[1]-b[1]))<1e-6: e=sx-b[0]; p[-1]=(sx,b[1]+math.copysign(e,(b[1]-a[1])*(b[0]-a[0])))
                else: continue
                for c_ in(1.0,0.5,0.0):
                    pc=[R4(x) for x in chamfer(p,c_)] if c_ else p
                    if B.clear(net,LineString(pc),cl=0.3): break
                br=pc; how='routed, %.2f mm clearance'%cl; break
        if br is None: rep.append('  %s row y %.2f: NO clear branch'%(net,v0[1])); continue
        yj=br[-1][1]
        # other vias of the row: on the branch, or a vertical stub onto it (the foot becomes a vertex)
        extra=[]
        for v in row[1:]:
            Lb=LineString(br); foot=None
            for a,b in zip(br,br[1:]):
                if min(a[0],b[0])-1e-9<=v[0]<=max(a[0],b[0])+1e-9 and abs(b[0]-a[0])>1e-9:
                    foot=(v[0],a[1]+(b[1]-a[1])*(v[0]-a[0])/(b[0]-a[0])); break
            if foot is None or not B.clear(net,LineString([v,foot]) if abs(v[1]-foot[1])>1e-6 else Point(v)): rep.append('  %s via %s: no stub'%(net,v)); continue
            extra.append((v,foot))
        # insert the feet as vertices of the branch
        pts=list(br)
        for v,foot in extra:
            for i in range(len(pts)-1):
                a,b=pts[i],pts[i+1]
                if min(a[0],b[0])<foot[0]<max(a[0],b[0]): pts.insert(i+1,foot); break
            if abs(v[1]-foot[1])>1e-6: emit(net,lay,[v,foot])
        junc.append((yj,pts)); rep.append('  %-4s row y %7.2f  %d via  %s  %.1f mm'%(net,v0[1],len(row),how,LineString(br).length))
    junc.sort(); c=1.0
    # top branch turns into the spine with a 45 corner; lower branches are T junctions on spine vertices
    yt,pt=junc[0]; pt=pt[:-1]+[(sx-c,yt)]; emit(net,lay,pt)
    spine=[(sx-c,yt),(sx,yt+c)]+[(sx,y) for y,_ in junc[1:]]+[(sx,ty-2),(sx-2,ty)]
    for y,p in junc[1:]: emit(net,lay,p)
    # left: clusters (all on the 0.1 grid)
    A=[v for v in left if v[0]>120]; Bc=[v for v in left if v[0]<120]
    xl=next(x for x in np.round(np.arange(126,150,0.1),1) if B.clear(net,LineString([(x,ty),(sx-2,ty)])))
    line=[(round(x,1),ty) for x in np.arange(xl,xl+14,0.1)]
    p=link(B,net,A,line,geomd=LineString([line[0],line[-1]]).buffer(0.2))
    if p is None: rep.append('  %s: trunk -> LDO cluster FAILED'%net); J=(xl,ty)
    else: J=p[-1]; emit(net,lay,p); B.add(net,[('F',p)],[],W); rep.append('  %-4s cluster via %s -> trunk at x %.1f  %.1f mm'%(net,p[0],J[0],LineString(p).length))
    emit(net,lay,spine+[J]); B.add(net,[('F',spine+[J])],[],W)
    if Bc:
        p=link(B,net,Bc,A)
        if p is None: rep.append('  %s: cluster -> cluster FAILED'%net)
        else: emit(net,lay,p); B.add(net,[('F',p)],[],W); rep.append('  %-4s cluster link %s -> %s  %.1f mm'%(net,p[0],p[-1],LineString(p).length))
    # U1 pin: 45 + straight, ending on a via centre of the nearest cluster
    best=None
    for v in (Bc or A):
        dx,dy=v[0]-pin[0],v[1]-pin[1]; m=min(abs(dx),abs(dy)); sxn,syn=math.copysign(1,dx),math.copysign(1,dy)
        mid1=(pin[0]+sxn*m,pin[1]+syn*m); mid2=(v[0]-sxn*m,v[1]-syn*m)
        for path in([pin,mid1,v],[pin,mid2,v]):
            if B.clear(net,LineString(path),raw=True):
                L=LineString(path).length
                if best is None or L<best[0]: best=(L,path)
    if best is None:                                  # three legs: straight, 45, straight (all vertices exact)
        for v in (Bc or A):
            dx,dy=v[0]-pin[0],v[1]-pin[1]; sxn,syn=math.copysign(1,dx),math.copysign(1,dy)
            for t_ in np.arange(0.5,max(abs(dx),abs(dy)),0.25):
                paths=[]
                m=abs(dx)-t_                                   # horizontal t_, diagonal m, vertical rest
                if 0<m<=abs(dy): paths.append([pin,(pin[0]+sxn*t_,pin[1]),(v[0],pin[1]+syn*m),v])
                m=abs(dy)-t_                                   # vertical t_, diagonal m, horizontal rest
                if 0<m<=abs(dx): paths.append([pin,(pin[0],pin[1]+syn*t_),(pin[0]+sxn*m,v[1]),v])
                for path in paths:
                    if LineString(path).is_simple and B.clear(net,LineString(path),raw=True):
                        L=LineString(path).length
                        if best is None or L<best[0]: best=(L,path)
    if best is None: rep.append('  %s: U1 pin lead-in FAILED'%net)
    else: emit(net,lay,best[1]); rep.append('  %-4s U1 pin %s -> via %s  %.1f mm'%(net,pin,best[1][-1],best[0]))
    rep.append('  %-4s trunk y %.1f, spine x %.1f'%(net,ty,sx))
T,tail=load(DST)
for net,lay,a,b in SEG:
    T.append(['segment',['start',fm(a[0]),fm(a[1])],['end',fm(b[0]),fm(b[1])],['width',fm(W)],['layer',q(lay)],['net',q(net)],['uuid',U()]])
save(DST,T,tail)
# ---- 4. self-check: every track end is another track end or a via / pin centre; every bend is 0/45/90
import collections
for net,lay in RAIL.items():
    S=[(a,b) for n,l,a,b in SEG if n==net]; ends=collections.Counter(p for s in S for p in s)
    anchors={R4((fl(kid(v,'at')[1]),fl(kid(v,'at')[2]))) for v in kids(T,'via') if str(kid(v,'net')[1]).strip('"')==net}
    from gconn import padgeo
    anchors|={R4((p['x'],p['y'])) for f in kids(T,'footprint') for p in padgeo(f) if p['net']==net and p['kind']=='thru_hole'}
    loose=[p for p,c in ends.items() if c==1 and p not in anchors]
    ang=set()
    for a,b in S:
        d=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%45; ang.add(round(min(d,45-d),2))
    rep.append('  %-4s %d segments, loose ends %d %s, off-angle max %.2f deg'%(net,len(S),len(loose),loose,max(ang)))
print('\n'.join(rep))
