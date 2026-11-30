"""S4b: SPI / control as ordered buses. J3 and J4 pin orders (s4_swap.py) make both fans planar; nets are routed outermost
first on F.Cu so they nest. ISO_EN2 runs on B. ISO_ENABLE: straight B.Cu trunk under CH4's guard and a straight spine
right of the guards, short branches to each channel. TP15 is moved next to the FAULT_N track.
usage: s4_bus.py in out project.kicad_pro"""
import sys,math,uuid
import numpy as np
from router import Board
from pcbio import *
from kb import fm
from shapely.geometry import LineString,box,Point,Polygon
SRC,DST,PRO=sys.argv[1:4]; fl=float
SKIP={'U8','U15','U16','TP15'}
class SB(Board):
    def groups(s,net):
        keep=s.items
        s.items=[it for it in keep if not(it[2]==net and it[3].startswith('pad:') and it[3][4:] in SKIP)]
        try: return Board.groups(s,net)
        finally: s.items=keep
B=SB(SRC,PRO); B.xm=0.05; B.xm_seg=0.2     # bus tracks 0.4 mm apart
def connect(net,layers=('F',),guard=False,maxgap=1e9,w=0.2,prefer='F'):
    for it in range(30):
        G=B.groups(net)
        if len(G)<2: return True
        best=None
        for a in range(len(G)):
            for b in range(a+1,len(G)):
                d=min(G[a][x].distance(G[b][y]) for x in 'FB' for y in 'FB' if G[a].get(x) is not None and G[b].get(y) is not None)
                if best is None or d<best[0]: best=(d,a,b)
        d,a,b=best
        if d>maxgap: return True
        r=None
        for L in(layers,('F','B')):
            for m in(4,10,30):
                r=B.route(net,G[a],G[b],w,res=0.05,margin=m,avoid_guard=guard,layers=L,prefer=prefer)
                if r: break
            if r: break
        if r is None: print('  FAILED',net.split('/')[-1],'gap %.1f'%d); return False
        B.add(net,r[0],r[1],w)
    return True
F='/[2] Interface - FPGA J3 & SPI Isolator/'
for n in('ISO_MISO','ISO_LDAC','ISO_CLR','ISO_FAULT_N'): connect('/'+n,guard=True,maxgap=2.0)
# FPGA side: up-fan top first, straight middle, down-fan bottom first
for n in('SPI_CS_ADC','SPI_LDAC','SPI_CS_DAC','SPI_MISO','FAULT_N','SPI_SCLK','SPI_MOSI','ENABLE','SPI_CLR','SPI_CS_ADC_B','ADC_CONVST','ADC_RST','ADC_BUSY'):
    connect(F+n,maxgap=60)        # FAULT_N: J3 <-> U6 only here; TP15 later
# ISO side: J4 1..13 to the isolator outputs; top half top first, bottom half bottom first
for n in('ISO_CS_ADC','ISO_LDAC','ISO_CS_DAC','ISO_MISO','ISO_FAULT_N','ISO_SCLK','ISO_MOSI','ISO_ENABLE','ISO_CLR','ISO_CS_ADC_B','ISO_CONVST','ISO_ADC_RST','ISO_BUSY'):
    connect('/'+n,guard=True,maxgap=12)
B.xm_seg=0.0
en=F+'ISO_EN2'
def viaok(x,y):
    c=Point(x,y).buffer(0.3)
    for g,L,n,k in B.items:
        if n==en: continue
        if g.distance(c)<(B.clr(en,n) if n else 0.25)+0.03: return False
    return not any(k.intersects(c) for k in B.keep)
for p in [p for p in B.pads if p['net']==en and p['kind']=='smd']:
    for dx in np.arange(0.95,2.5,0.05):
        x=p['x']+dx
        if viaok(x,p['y']): break
    B.add(en,[('F',[(p['x'],p['y']),(x,p['y'])])],[(x,p['y'])],0.2)
connect(en,layers=('B',),prefer='B')
# ---- ISO_ENABLE trunk + spine on B.Cu
net='/ISO_ENABLE'; W=0.25; KO=1.5
ko=[Polygon(g.exterior).buffer(0) for g,n in B.guard]
def clear(geom):
    for g,L,n,k in B.items:
        if n==net or 'B' not in L: continue
        c=B.clr(net,n) if n else 0.25
        if g.distance(geom)<c+W/2+0.07: return False
    if any(k.distance(geom)<W/2+KO for k in ko): return False
    return all(not k.intersects(geom.buffer(W/2)) for k in B.keep)
loads=[(p['x'],p['y']) for p in B.pads if p['net']==net and p['ref'].startswith('TP')]
ytop=min(y for x,y in loads); ko4=max(k.bounds[3] for k in ko); kx=max(k.bounds[2] for k in ko)
ybot=max(y for x,y in loads)
sx=next(x for x in np.arange(kx+KO+W/2,226,0.1) if clear(LineString([(x,ytop),(x,ybot+2)])))
print('ISO_ENABLE spine x %.2f y %.1f..%.1f'%(sx,ytop,ybot+2))
B.add(net,[('B',[(sx,ytop),(sx,ybot+2)])],[],W)
# trunk: down a clear column beside J4, along a clear row under CH4 (stops short of the +HV bus); router does the joins
j4=[p for p in B.pads if p['net']==net and p['ref']=='J4'][0]
ty=next(y for y in np.arange(ko4+KO+3,172,0.1) if clear(LineString([(135.0,y),(203.0,y)])))
print('ISO_ENABLE trunk y %.2f x 135..203'%ty)
B.add(net,[('B',[(135.0,ty),(203.0,ty)])],[],W)
g0=B.guard; B.guard=[(g.buffer(KO,join_style=2),n) for g,n in g0]
from geom import crt
k0=list(B.keep); B.keep+= [box(*crt(B.FP[r])).buffer(1.0,join_style=2) for r in('U8','U15','U16')]   # no enable under the converters
connect(net,layers=('B',),guard=True,w=W,prefer='B')
B.guard=g0; B.keep=k0
# trim the fixed trunk / spine back to their outermost junctions
import shapely
for sg in [x for x in kids(B.T,'segment') if str(kid(x,'net')[1]).strip('"')==net and str(kid(x,'layer')[1]).strip('"')=='B.Cu']:
    a,b=kid(sg,'start'),kid(sg,'end'); P0=(fl(a[1]),fl(a[2])); P1=(fl(b[1]),fl(b[2])); Ln=LineString([P0,P1])
    if Ln.length<20: continue
    others=[g for g,L,n,k in B.items if n==net and not (k=='seg' and g.buffer(-0.01).contains(Ln.interpolate(0.5,normalized=True)) and abs(g.length/2-Ln.length)<1)]
    ts=[Ln.project(g.centroid) for g in others if g.distance(Ln)<0.2]
    ts=[Ln.project(nearest) for nearest in [shapely.ops.nearest_points(Ln,g)[0] for g in others if g.distance(Ln)<0.2]]
    if len(ts)>=2:
        q0=Ln.interpolate(min(ts)); q1=Ln.interpolate(max(ts))
        a[1],a[2]=fm(q0.x),fm(q0.y); b[1],b[2]=fm(q1.x),fm(q1.y)
B.reload()
# ---- TP15 next to the FAULT_N track (FPGA side, clear spot), then tie it in
fn=F+'FAULT_N'; tp=B.FP['TP15']
segs=[g for g,L,n,k in B.items if n==fn and k=='seg']
from shapely.ops import unary_union
U=unary_union(segs); best=None
from geom import crt
CRT=[]
for f in kids(B.T,'footprint'):
    if fp_prop(f,'Reference')=='TP15': continue
    try: b=crt(f); CRT.append(box(*b))
    except Exception: pass
for x in np.arange(73.5,89.5,0.25):
    for y in np.arange(90,150,0.25):
        d=U.distance(Point(x,y))
        if not(1.6<=d<=4): continue
        c=Point(x,y).buffer(1.1)
        if any(g.distance(c)<0.25 for g,L,n,k in B.items if n!=fn) or any(k.intersects(c) for k in B.keep): continue
        if any(cb.intersects(c) for cb in CRT): continue
        if best is None or d<best[0]: best=(d,x,y)
at=kid(tp,'at'); ox,oy=fl(at[1]),fl(at[2]); at[1],at[2]=fm(best[1]),fm(best[2])
for t in kids(tp,'fp_text')+kids(tp,'property'):
    a=kid(t,'at')
    if a and len(a)>2 and isinstance(a[1],str): pass
print('TP15 moved (%.2f,%.2f) -> (%.2f,%.2f)'%(ox,oy,best[1],best[2]))
SKIP.discard('TP15'); B.reload(); connect(fn,layers=('F','B'))
B.save(DST)
