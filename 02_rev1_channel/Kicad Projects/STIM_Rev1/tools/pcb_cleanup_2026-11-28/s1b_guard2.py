"""Routing stage S1b (v2): PUMP_OUT driven guard on In1/In2 under each channel's floating pump and output path.
Rectilinear outline on a 0.5 mm grid: seed = floating-net pads/tracks (+ NC pads of the same parts) grown 1 mm, closed with a
3.5 mm square, holes filled, slivers under 1.5 mm removed. Cells touching ground-referenced or static-HV copper (with its
clearance) are never guard, so ISO_GND keeps them. Each piece ties to PUMP_OUT at one point (TP125, or the mid-trace via).
usage: s1b_guard2.py in.kicad_pcb out.kicad_pcb out.json"""
import sys,json,uuid
import numpy as np
from scipy import ndimage as ndi
from pcbio import *
from kb import fm
from gconn import padgeo
from shapely.geometry import Point,box,LineString,MultiPolygon,Polygon
from shapely.ops import unary_union
from shapely import affinity
SRC,DST,JS=sys.argv[1:4]; T,tail=load(SRC); fl=float
FLOAT={'PUMP_V+','PUMP_V-','Q1_BASE','Q2_BASE','BIAS_R3_D1','BIAS_D2_R4','PUMP_OUT','PUMP_REF','I_SENSE','LIM_SRC_A','LIM_SRC_B','LIM_OUT'}
HV={'+HV_CH','-HV_CH','+HV','-HV','BIAS_R1_R2','BIAS_R5_R6','BENCH_BIAS_P','BENCH_BIAS_N'}
def short(n): return n.split('/')[-1]
FP={fp_prop(f,'Reference'):f for f in kids(T,'footprint')}
pads=[p for f in kids(T,'footprint') for p in padgeo(f)]
def padpoly(p,g=0.0): return box(p['x']-p['w']/2-g,p['y']-p['h']/2-g,p['x']+p['w']/2+g,p['y']+p['h']/2+g)
segs=[(fl(kid(s,'start')[1]),fl(kid(s,'start')[2]),fl(kid(s,'end')[1]),fl(kid(s,'end')[2]),fl(kid(s,'width')[1]),str(kid(s,'net')[1]).strip('"')) for s in kids(T,'segment')]
vias=[(fl(kid(v,'at')[1]),fl(kid(v,'at')[2]),fl(kid(v,'size')[1]),str(kid(v,'net')[1]).strip('"')) for v in kids(T,'via')]
other_ch=lambda n:n.startswith('/CH') and not n.startswith('/CH1/')
isfloat=lambda n:n.startswith('/CH1/') and short(n) in FLOAT
floatparts={p['ref'] for p in pads if isfloat(p['net'])}
isnc=lambda p:p['net'].startswith('unconnected') and p['ref'] in floatparts
# ---- geometry sets
from geom import crt
# seed = courtyard rectangles of every part with a floating pin (rectangles keep the outline straight)
seed=[]
for r in floatparts:
    b=crt(FP[r]); seed.append(box(b[0]-0.3,b[1]-0.3,b[2]+0.3,b[3]+0.3))
cut=[]
# only copper that reaches the inner layers (vias, THT pads) or ground-referenced parts that need the ISO_GND plane under them
# block the guard; static-HV SMD copper (Q tabs, +-HV_CH resistors) may sit over it. Square keep-clears keep the edges straight.
sqr=lambda x,y,r:box(x-r,y-r,x+r,y+r)
for p in pads:
    n=p['net']
    if not n or isfloat(n) or isnc(p) or other_ch(n): continue
    tht=p['kind'] in('thru_hole','np_thru_hole')
    if tht: cut.append(padpoly(p,1.6 if short(n) in HV else 1.1))
    elif short(n) not in HV: cut.append(padpoly(p,1.1))
for v in vias:
    if other_ch(v[3]): continue
    if isfloat(v[3]) and short(v[3])!='PUMP_OUT': continue            # PUMP_OUT vias are kept out: the guard ties only at TP125
    cut.append(sqr(v[0],v[1],v[2]/2+(1.6 if short(v[3]) in HV else 1.1)))
SEED=unary_union(seed); CUT=unary_union(cut)
# ---- raster
X0,Y0,X1,Y1,P=146.0,54.0,212.0,80.5,0.5          # channel-1 band (stays 0.7 mm off channel 2)
nx,ny=int((X1-X0)/P),int((Y1-Y0)/P)
from shapely import prepared
pS,pC=prepared.prep(SEED),prepared.prep(CUT)
cell=lambda i,j:box(X0+i*P,Y0+j*P,X0+(i+1)*P,Y0+(j+1)*P)
A=np.zeros((ny,nx),bool); S=np.zeros((ny,nx),bool)
for j in range(ny):
    for i in range(nx):
        c=cell(i,j); A[j,i]=not pC.intersects(c); S[j,i]=pS.intersects(c)
M=S&A
sq=lambda k:np.ones((k,k),bool)
M=ndi.binary_closing(M,sq(9))&A          # join parts up to 4.5 mm apart
M=ndi.binary_fill_holes(M)&A             # no voids except where ground copper sits
M=ndi.binary_opening(M,sq(3))            # nothing narrower than 1.5 mm
M=ndi.binary_fill_holes(M)&A
lab,n=ndi.label(M); sizes=ndi.sum(M,lab,range(1,n+1))
M=np.isin(lab,[k+1 for k,s in enumerate(sizes) if s*P*P>=8.0])
def open_holes(M):
    # enclosed ground cells (holes): open each to the outside with a straight 2.5 mm slit, along the shortest axis direction
    lab,n=ndi.label(~M)
    outside=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    for k in range(1,n+1):
        if k in outside: continue
        js,is_=np.where(lab==k); cj,ci=int(js.mean()),int(is_.mean()); w=3
        best=None
        for dj,di in((0,1),(0,-1),(1,0),(-1,0)):
            j,i,L=cj,ci,0
            while 0<=j<ny and 0<=i<nx and (M[j,i] or lab[j,i]==k): j+=dj; i+=di; L+=1
            if best is None or L<best[0]: best=(L,dj,di)
        L,dj,di=best
        for t in range(L+1):
            j,i=cj+dj*t,ci+di*t
            for o in range(-w//2+1,w//2+2):
                jj,ii=(j+o,i) if di else (j,i+o)
                if 0<=jj<ny and 0<=ii<nx: M[jj,ii]=False
        print('opened hole',k,'at',round(X0+ci*P,2),round(Y0+cj*P,2),'slit',L*P,'mm')
    return M
M=open_holes(M)
M=ndi.binary_opening(M,sq(3))
# straight 3 mm bridges (horizontal or vertical) from every untied piece to the piece holding TP125
tpi,tpj=int((fl(kid(FP['TP125'],'at')[1])-X0)/P),int((fl(kid(FP['TP125'],'at')[2])-Y0)/P)
W=6
for it in range(6):
    lab,n=ndi.label(M); root=lab[tpj,tpi]
    others=[k for k in range(1,n+1) if k!=root and (lab==k).sum()*P*P>=8.0]
    if not others: break
    done=False
    for k in others:
        best=None
        for horiz in(True,False):
            L1=lab if horiz else lab.T; A1=A if horiz else A.T
            for r in range(L1.shape[0]-W):
                ok=True; spans=[]
                for rr in range(r,r+W):
                    row=L1[rr]; ki=np.where(row==k)[0]; ri=np.where(row==root)[0]
                    if not len(ki) or not len(ri): ok=False; break
                    a,b=(ki.max(),ri[ri>ki.max()].min()) if (ri>ki.max()).any() else ((ri.max(),ki[ki>ri.max()].min()) if (ki>ri.max()).any() else (None,None))
                    if a is None or not A1[rr,a+1:b].all(): ok=False; break
                    spans.append((a,b))
                if ok:
                    L=max(b-a for a,b in spans)
                    if best is None or L<best[0]: best=(L,horiz,r,spans)
        if best:
            L,horiz,r,spans=best
            for t,(a,b) in enumerate(spans):
                if horiz: M[r+t,a:b+1]=True
                else: M[a:b+1,r+t]=True
            print('bridge','horizontal' if horiz else 'vertical','%.1f mm long at %s %.1f'%(L*P,'y' if horiz else 'x',(Y0 if horiz else X0)+r*P)); done=True; break
    if not done: break
M=ndi.binary_fill_holes(M)&A
M=open_holes(M)
M=ndi.binary_opening(M,sq(3))
# ---- polygons
G=unary_union([cell(i,j) for j,i in zip(*np.where(M))]).simplify(0.001)
# 45-degree finish: closing with bevel joins turns steps and inside corners into 45-degree runs, opening does the outside
# corners; then clip back to the allowed area (keep-clears are rectangles, so those edges stay straight)
APOLY=box(X0,Y0,X1,Y1).difference(CUT)
R=0.75
G=G.buffer(R,join_style='bevel').buffer(-R,join_style='mitre')
# (single pass: a second bevel pass would cut the 45s into 22.5s)
G=G.intersection(APOLY).buffer(-0.3,join_style='mitre').buffer(0.3,join_style='mitre').simplify(0.01)
import math
ang=set()
for g in (G.geoms if isinstance(G,MultiPolygon) else [G]):
    cs=list(g.exterior.coords)
    for (a,b),(c,d) in zip(cs,cs[1:]): ang.add(round(math.degrees(math.atan2(d-b,c-a))%180,1))
print('edge angles used:',sorted(ang))
pieces=[g for g in (G.geoms if isinstance(G,MultiPolygon) else [G]) if g.area>=8.0]
tp=FP['TP125']; tx,ty=fl(kid(tp,'at')[1]),fl(kid(tp,'at')[2])
keep=[]
for g in pieces:
    pv=[v for v in vias if v[3].startswith('/CH1/') and short(v[3])=='PUMP_OUT' and g.buffer(0.01).contains(Point(v[0],v[1]))]
    tie='TP125' if g.contains(Point(tx,ty)) else None
    print('piece area %.1f mm2, holes %d, tie %s'%(g.area,len(g.interiors),tie))
    if tie: keep.append(g)
a1=fl(kid(FP['U110'],'at')[2]); out=[]; U=lambda:q(str(uuid.uuid4()))
T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]=='zone' and kid(x,'name') and str(kid(x,'name')[1]).strip('"').startswith('GUARD_'))]
for c in '1234':
    dy=fl(kid(FP['U%d10'%int(c)],'at')[2])-a1; net='/CH%s/Howland Current Pump/PUMP_OUT'%c
    for k,g in enumerate(keep):
        g2=affinity.translate(g,0,dy)
        for L in('In1.Cu','In2.Cu'):
            T.append(['zone',['net',q(net)],['net_name',q(net)],['layer',q(L)],['uuid',U()],['name',q('GUARD_CH%s_%d_%s'%(c,k,L[:3]))],['hatch','edge','0.5'],['priority','1'],
               ['connect_pads',['clearance','0.3']],['min_thickness','0.25'],['filled_areas_thickness','no'],
               ['fill','yes',['thermal_gap','0.3'],['thermal_bridge_width','0.4'],['island_removal_mode','1']],
               ['polygon',['pts']+[['xy',fm(x),fm(y)] for x,y in list(g2.exterior.coords)[:-1]]]])
        out.append(dict(ch=c,net='PUMP_OUT',poly=[list(p) for p in g2.exterior.coords],holes=[[list(p) for p in h.coords] for h in g2.interiors]))
json.dump(dict(pieces=out),open(JS,'w')); save(DST,T,tail)
print('pieces kept',len(keep),'vertices',[len(g.exterior.coords) for g in keep])
