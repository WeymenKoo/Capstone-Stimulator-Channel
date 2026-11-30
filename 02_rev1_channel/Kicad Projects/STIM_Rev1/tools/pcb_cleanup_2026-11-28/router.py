"""Grid router for KiCad boards (F.Cu / B.Cu, one via max per connection).
Obstacles are other-net copper inflated by the net-class clearance (mirrors STIM_Rev1.kicad_dru) plus half the track width,
rasterised at RES; paths are minimum-cost 8-connected (skimage MCP) and written back as merged straight segments.
Same-net copper is free to cross; the connection ends anywhere on the target group's copper."""
import math,json,fnmatch,uuid,collections,copy
import numpy as np
from PIL import Image,ImageDraw
from skimage.graph import MCP_Geometric
from shapely.geometry import Point,box,LineString,Polygon,MultiPolygon
from shapely.ops import unary_union
from pcbio import *
from kb import fm
from gconn import padgeo
fl=float
class Board:
    def __init__(s,path,pro):
        s.T,s.tail=load(path); P=json.load(open(pro)); s.pats=P['net_settings']['netclass_patterns']
        s.cls={c['name']:c for c in P['net_settings']['classes']}; s._nc={}
        s.FP={fp_prop(f,'Reference'):f for f in kids(s.T,'footprint')}
        s.reload()
    def ncls(s,n):
        if n not in s._nc:
            s._nc[n]='Default'
            for p in s.pats:
                if fnmatch.fnmatchcase(n,p['pattern']): s._nc[n]=p['netclass']; break
        return s._nc[n]
    def clr(s,a,b):
        ca,cb=s.ncls(a),s.ncls(b); hv=lambda c:c.startswith('HV_')
        if (ca=='FPGA_ISO')!=(cb=='FPGA_ISO'): return 7.0
        if hv(ca)!=hv(cb): return 1.0
        if hv(ca) and hv(cb):
            if a.startswith('/CH') and b.startswith('/CH') and a[3]!=b[3]: return 1.5
            pa,pb=ca in('HV_POS','HV_FLT_P'),cb in('HV_POS','HV_FLT_P'); na,nb=ca in('HV_NEG','HV_FLT_N'),cb in('HV_NEG','HV_FLT_N')
            if (ca=='HV_POS' and cb=='HV_NEG') or (ca=='HV_NEG' and cb=='HV_POS'): return 1.5
            if (ca in('HV_POS','HV_NEG')) != (cb in('HV_POS','HV_NEG')): return 1.5
            return 0.75 if (pa and pb) or (na and nb) else 0.25
        return 0.2
    def reload(s):
        """copper items as shapely geometry per layer: list of (geom, layers, net)"""
        s.items=[]; s.pads=[]
        for f in kids(s.T,'footprint'):
            for p in padgeo(f):
                L={'F','B'} if p['kind'] in('thru_hole','np_thru_hole') else ({'F'} if 'F.Cu' in p['layers'] else set())|({'B'} if 'B.Cu' in p['layers'] else set())
                g=Point(p['x'],p['y']).buffer(p['w']/2) if p['shape'] in('circle','oval') and abs(p['w']-p['h'])<1e-6 else box(p['x']-p['w']/2,p['y']-p['h']/2,p['x']+p['w']/2,p['y']+p['h']/2)
                s.items.append((g,L,p['net'],'pad:'+p['ref'])); s.pads.append(p)
        for sg in kids(s.T,'segment'):
            a,b=kid(sg,'start'),kid(sg,'end'); w=fl(kid(sg,'width')[1])
            s.items.append((LineString([(fl(a[1]),fl(a[2])),(fl(b[1]),fl(b[2]))]).buffer(w/2),{str(kid(sg,'layer')[1]).strip('"')[0]},str(kid(sg,'net')[1]).strip('"'),'seg'))
        for v in kids(s.T,'via'):
            a=kid(v,'at'); s.items.append((Point(fl(a[1]),fl(a[2])).buffer(fl(kid(v,'size')[1])/2),{'F','B'},str(kid(v,'net')[1]).strip('"'),'via'))
        s.keep=[]; s.guard=[]
        for z in kids(s.T,'zone'):
            pts=[(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]
            if len(pts)<3: continue
            G=Polygon(pts).buffer(0)
            if kid(z,'keepout'): s.keep.append(G); continue
            nm=kid(z,'name'); nm=str(nm[1]).strip('"') if nm else ''
            if nm.startswith('GUARD_'): s.guard.append((G,str(kid(z,'net')[1]).strip('"')))
            if kid(z,'attr') or not kid(z,'net'): continue
            ly=kid(z,'layer') or kid(z,'layers'); L={str(l).strip('"')[0] for l in ly[1:] if str(l).strip('"') in('F.Cu','B.Cu')}
            if L: s.items.append((G,L,str(kid(z,'net')[1]).strip('"'),'zone'))
    # ------------------------------------------------------------------ routing
    def route(s,net,src,dst,w,res=0.05,margin=6.0,via=0.6,drill=0.3,layers=('F','B'),via_cost=3.0,avoid_guard=False,prefer='F',src_cells=None,dst_cells=None,snap=None):
        """src/dst: shapely geometries (same-net copper groups). Returns list of (layer,[(x,y),...]) and via points, or None."""
        allg=[g for d in(src,dst) for g in d.values() if g is not None]
        bb=unary_union(allg).bounds; x0,y0,x1,y1=bb[0]-margin,bb[1]-margin,bb[2]+margin,bb[3]+margin
        x0=max(x0,72.0); y0=max(y0,52.0); x1=min(x1,237.0); y1=min(y1,190.0)
        x0=math.floor(x0/res+1e-9)*res; y0=math.floor(y0/res+1e-9)*res
        if snap is not None:                               # put this exact point on a grid node
            x0=snap[0]-math.ceil((snap[0]-x0)/res)*res; y0=snap[1]-math.ceil((snap[1]-y0)/res)*res     # grid on round coordinates: pin centrelines fall on cells
        nx,ny=int((x1-x0)/res)+1,int((y1-y0)/res)+1
        def raster(geoms,shrink=True):
            im=Image.new('1',(nx,ny),0); d=ImageDraw.Draw(im)
            for g in geoms:
                if shrink: g=g.buffer(-res*0.55)          # PIL fills edge pixels inclusively: shrink so thin gaps stay open
                for gg in (g.geoms if hasattr(g,'geoms') else [g]):
                    if gg.is_empty or gg.geom_type!='Polygon': continue
                    d.polygon([((x-x0)/res,(y-y0)/res) for x,y in gg.exterior.coords],fill=1)
            return np.array(im,bool)
        win=box(x0,y0,x1,y1); blk={}; same={}
        near=[it for it in s.items+getattr(s,'ghost',[]) if it[0].intersects(win.buffer(3))]
        edge=box(72.0,52.0,237.0,190.0)
        for L in layers:
            obs=[]
            for g,Ls,n,k in near:
                if L not in Ls: continue
                if n==net and n: continue
                c=s.clr(net,n) if n else 0.25
                if k.startswith('pad:D') and k[-2:] in('06','07','08') and len(k)==8: c=max(c,0.6)     # dru 'HV package pin spacing'
                obs.append(g.buffer(c+w/2+0.02+getattr(s,'xm',0.0)+(getattr(s,'xm_seg',0.0) if k=='seg' else 0.0),join_style='mitre' if k!='via' else 'round'))
            obs+=[k.buffer(w/2) for k in s.keep]
            if avoid_guard: obs+=[g for g,n in s.guard if n!=net]
            obs.append(win.difference(edge.buffer(-0.5-w/2)))
            blk[L]=raster(obs)
        # vias: barrel blocks both layers; inner layers are planes (antipads), keepout bans vias
        vobs=[]
        for g,Ls,n,k in near:
            if n==net and n: continue
            c=s.clr(net,n) if n else 0.3
            if k.startswith('pad:D') and k[-2:] in('06','07','08') and len(k)==8: c=max(c,0.6)
            vobs.append(g.buffer(c+via/2+0.02+getattr(s,'xm',0.0)))
        vobs+=[k.buffer(via/2) for k in s.keep]
        vobs.append(win.difference(edge.buffer(-0.8)))
        vblk=raster(vobs)
        empty=np.zeros((ny,nx),bool)
        SL={L:(raster([src[L].buffer(-0.04)]) if src.get(L) is not None else empty) for L in layers}
        DL={L:(raster([dst[L].buffer(-0.04)]) if dst.get(L) is not None else empty) for L in layers}
        for cl_,M in((src_cells,SL),(dst_cells,DL)):      # exact end points: only these grid nodes count
            if cl_ is None: continue
            m=np.zeros((ny,nx),bool)
            for px,py in cl_:
                i=int(round((px-x0)/res)); j=int(round((py-y0)/res))
                if 0<=i<nx and 0<=j<ny: m[j,i]=True
            M[layers[0]]=m
        s.dbg=dict(blk=blk,SL=SL,DL=DL,x0=x0,y0=y0,res=res)
        def cells(m): j,i=np.where(m); return list(zip(j,i))
        res_=None
        for L in sorted(layers,key=lambda l:l!=prefer):
            S,D=SL[L],DL[L]
            if not S.any() or not D.any(): continue
            cost=np.where(blk[L],np.inf,1.0); cost[S|D]=1.0
            m=MCP_Geometric(cost); cc,_=m.find_costs(cells(S),cells(D),find_all_ends=False)
            ends=[(j,i) for j,i in cells(D) if np.isfinite(cc[j,i])]
            if ends:
                e=min(ends,key=lambda t:cc[t]); path=m.traceback(e); res_=(cc[e],[(L,path)],[])
                break
        if res_ is None and len(layers)==2:
            a,b=layers if prefer==layers[0] else layers[::-1]
            for la,lb in((a,b),(b,a)):
                S,D=SL[la],DL[lb]
                if not S.any() or not D.any(): continue
                ca=np.where(blk[la],np.inf,1.0); ca[S]=1.0; cb=np.where(blk[lb],np.inf,1.0); cb[D]=1.0
                ma=MCP_Geometric(ca); A,_=ma.find_costs(cells(S)); mb=MCP_Geometric(cb); Bc,_=mb.find_costs(cells(D))
                tot=A+Bc; tot[vblk]=np.inf; tot[blk[la]|blk[lb]]=np.inf
                if np.isfinite(tot).any():
                    k=np.unravel_index(np.argmin(tot),tot.shape)
                    p1=ma.traceback(k); p2=mb.traceback(k)[::-1]
                    res_=(tot[k]+via_cost/res,[(la,p1),(lb,p2)],[k]); break
        if res_ is None: return None
        _,paths,vias=res_
        out=[]
        for L,p in paths:
            free=~blk[L]|SL[L]|DL[L]
            cp=octi_smooth([(int(j),int(i)) for j,i in p],free)
            out.append((L,[(x0+i*res,y0+j*res) for j,i in cp]))
        return out,[(x0+i*res,y0+j*res) for j,i in vias]
    def add(s,net,paths,vias,w,via=0.6,drill=0.3):
        U=lambda:q(str(uuid.uuid4())); n=0
        for L,pts in paths:
            for a,b in zip(pts,pts[1:]):
                if math.hypot(b[0]-a[0],b[1]-a[1])<1e-6: continue
                s.T.append(['segment',['start',fm(a[0]),fm(a[1])],['end',fm(b[0]),fm(b[1])],['width',fm(w)],['layer',q(L+'.Cu')],['net',q(net)],['uuid',U()]]); n+=1
        for x,y in vias:
            s.T.append(['via',['at',fm(x),fm(y)],['size',fm(via)],['drill',fm(drill)],['layers','"F.Cu"','"B.Cu"'],['net',q(net)],['uuid',U()]])
        s.reload(); return n
    def groups(s,net):
        """same-net copper split into connected groups, each a dict layer -> geometry (vias and THT pads join layers)"""
        I=[(g,Ls) for g,Ls,n,k in s.items if n==net and Ls]
        par=list(range(len(I)))
        def F(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        for a in range(len(I)):
            for b in range(a+1,len(I)):
                if I[a][1]&I[b][1] and I[a][0].intersects(I[b][0]): par[F(a)]=F(b)
        G=collections.defaultdict(lambda:{'F':[],'B':[]})
        for k,(g,Ls) in enumerate(I):
            for L in Ls: G[F(k)][L].append(g)
        return [{L:unary_union(v) if v else None for L,v in d.items()} for d in G.values()]
    def save(s,path): save(path,s.T,s.tail)
def _clear(a,b,free):
    (j0,i0),(j1,i1)=a,b; n=max(abs(j1-j0),abs(i1-i0))*2+1
    for t in range(n+1):
        j=int(round(j0+(j1-j0)*t/n)); i=int(round(i0+(i1-i0)*t/n))
        if not free[j,i]: return False
    return True
def _cands(a,b):
    dj,di=b[0]-a[0],b[1]-a[1]
    if dj==0 or di==0 or abs(dj)==abs(di): return [[a,b]]
    m=min(abs(dj),abs(di)); sj,si=(1 if dj>0 else -1),(1 if di>0 else -1)
    return [[a,(a[0]+sj*m,a[1]+si*m),b],[a,(b[0]-sj*m,b[1]-si*m),b]]
def octi_smooth(cells,free):
    """greedy: from each point jump to the farthest later cell reachable by a straight or one-bend 0/45/90 path"""
    out=[cells[0]]; i=0; n=len(cells)
    while i<n-1:
        for j in range(n-1,i,-1):
            got=None
            for c in _cands(cells[i],cells[j]):
                if all(_clear(p,q,free) for p,q in zip(c,c[1:])): got=c; break
            if got: out+=got[1:]; i=j; break
        else:
            out.append(cells[i+1]); i+=1
    # merge collinear
    m=[out[0]]
    for k in range(1,len(out)-1):
        a,b,c=m[-1],out[k],out[k+1]
        if (b[0]-a[0])*(c[1]-b[1])!=(b[1]-a[1])*(c[0]-b[0]): m.append(b)
    m.append(out[-1]); return m
def merge(pts):
    """drop collinear points of an 8-connected cell path, then snap to 45-degree runs"""
    if len(pts)<3: return pts
    out=[pts[0]]
    def d(a,b): dx,dy=b[0]-a[0],b[1]-a[1]; m=max(abs(dx),abs(dy)); return (round(dx/m),round(dy/m)) if m else (0,0)
    for i in range(1,len(pts)-1):
        if d(pts[i-1],pts[i])!=d(pts[i],pts[i+1]): out.append(pts[i])
    out.append(pts[-1]); return out
_save=save
def save(path,T,tail): _save(path,T,tail)
