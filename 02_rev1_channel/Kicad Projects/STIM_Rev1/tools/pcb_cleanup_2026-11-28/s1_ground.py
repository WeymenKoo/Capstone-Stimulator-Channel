"""Routing stage S1: ground returns. A via at every ground SMD pad that has no path to the plane; QFP ADCs get a centre
ISO_GND pour with a via grid and inward pin stubs; the DAC exposed pad gets vias and its ground pins are tied into it.
usage: s1_ground.py in.kicad_pcb out.kicad_pcb project.kicad_pro [exclude.json]"""
import sys,math,json,copy,uuid,fnmatch,collections
from pcbio import *
from kb import fm
from gconn import analyse,padgeo
SRC,DST,PRO=sys.argv[1:4]; EXC=set(map(tuple,json.load(open(sys.argv[4])))) if len(sys.argv)>4 else set()
T,tail=load(SRC); fl=float
pro=json.load(open(PRO)); pats=pro['net_settings']['netclass_patterns']
def ncls(n):
    for p in pats:
        if fnmatch.fnmatchcase(n,p['pattern']): return p['netclass']
    return 'Default'
CL={}
def clr(a,b):
    """required copper clearance between nets a and b (mm), mirrors STIM_Rev1.kicad_dru"""
    k=(a,b)
    if k in CL: return CL[k]
    ca,cb=ncls(a),ncls(b); hv=lambda c:c.startswith('HV_')
    if (ca=='FPGA_ISO')!=(cb=='FPGA_ISO'): v=7.0
    elif hv(ca)!=hv(cb): v=1.0
    elif hv(ca) and hv(cb): v=1.5
    else: v=0.2
    CL[k]=v; return v
VIA_D,VIA_DRILL,W=0.6,0.3,0.3; M=0.03
pads,segs,vias,need=analyse(T)
FP={fp_prop(f,'Reference'):f for f in kids(T,'footprint')}
# ---------------- obstacle model (outer layers only; inner layers are the ground planes)
OBS=[]   # (kind,geom,layerset,net)
for p in pads:
    L=set()
    if p['kind']=='thru_hole' or p['kind']=='np_thru_hole' or '*.Cu' in p['layers']: L={'F','B'}
    else:
        if 'F.Cu' in p['layers']: L.add('F')
        if 'B.Cu' in p['layers']: L.add('B')
    OBS.append(('rect',(p['x']-p['w']/2,p['y']-p['h']/2,p['x']+p['w']/2,p['y']+p['h']/2),L,p['net'],p))
for s in segs: OBS.append(('seg',s[:5],{s[5][0]},s[6],None))
for v in vias: OBS.append(('circ',(v[0],v[1],v[2]/2),{'F','B'},v[3],None))
KEEP=[]
for z in kids(T,'zone'):
    pts=[(fl(a[1]),fl(a[2])) for a in kids(kid(kid(z,'polygon'),'pts'),'xy')]
    if kid(z,'keepout'): KEEP.append(pts); continue
    if kid(z,'attr') or not kid(z,'net'): continue          # teardrops
    ly=kid(z,'layer') or kid(z,'layers'); Ls={str(l).strip('"')[0] for l in ly[1:] if str(l).strip('"') in('F.Cu','B.Cu')}
    if Ls: OBS.append(('poly',pts,Ls,str(kid(z,'net')[1]).strip('"'),None))
def pip(x,y,P):
    c=False
    for (a,b),(c2,d) in zip(P,P[1:]+P[:1]):
        if (b>y)!=(d>y) and x<(c2-a)*(y-b)/(d-b+1e-12)+a: c=not c
    return c
def dseg(px,py,a,b,c,d):
    vx,vy=c-a,d-b; L=vx*vx+vy*vy; t=0 if L==0 else max(0,min(1,((px-a)*vx+(py-b)*vy)/L)); return math.hypot(a+t*vx-px,b+t*vy-py)
def drect(px,py,r): dx=max(r[0]-px,0,px-r[2]); dy=max(r[1]-py,0,py-r[3]); return math.hypot(dx,dy)
def seg_seg(a,b):
    # min distance between segments a=(x1,y1,x2,y2) b=(...)
    return min(dseg(a[0],a[1],*b[:4]),dseg(a[2],a[3],*b[:4]),dseg(b[0],b[1],*a[:4]),dseg(b[2],b[3],*a[:4])) if not _inter(a,b) else 0.0
def _inter(a,b):
    def o(p,q,r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    p1,p2,p3,p4=(a[0],a[1]),(a[2],a[3]),(b[0],b[1]),(b[2],b[3])
    return o(p1,p2,p3)*o(p1,p2,p4)<0 and o(p3,p4,p1)*o(p3,p4,p2)<0
def dist_obj(kind,g,o):
    """distance from our object (('circ',x,y,r) or ('seg',x1,y1,x2,y2,w)) to obstacle"""
    k,G=o[0],o[1]
    if kind[0]=='circ':
        _,x,y,r=kind
        if k=='rect': return drect(x,y,G)-r
        if k=='seg': return dseg(x,y,*G[:4])-G[4]/2-r
        if k=='circ': return math.hypot(x-G[0],y-G[1])-G[2]-r
        if k=='poly': return -1 if pip(x,y,G) else min(dseg(x,y,*a,*b) for a,b in zip(G,G[1:]+G[:1]))-r
    else:
        _,x1,y1,x2,y2,w=kind; S=(x1,y1,x2,y2)
        if k=='rect':
            R=G
            if _inter(S,(R[0],R[1],R[2],R[1])) or _inter(S,(R[0],R[3],R[2],R[3])) or _inter(S,(R[0],R[1],R[0],R[3])) or _inter(S,(R[2],R[1],R[2],R[3])) or drect(x1,y1,R)==0 or drect(x2,y2,R)==0: return -1
            return min(seg_seg(S,e) for e in((R[0],R[1],R[2],R[1]),(R[0],R[3],R[2],R[3]),(R[0],R[1],R[0],R[3]),(R[2],R[1],R[2],R[3])))-w/2
        if k=='seg': return seg_seg(S,G[:4])-G[4]/2-w/2
        if k=='circ': return dseg(G[0],G[1],*S)-G[2]-w/2
        if k=='poly':
            if pip(x1,y1,G) or pip(x2,y2,G): return -1
            return min(seg_seg(S,(a[0],a[1],b[0],b[1])) for a,b in zip(G,G[1:]+G[:1]))-w/2
BOARD=(72.0,52.0,237.0,190.0)
def ok(obj,layers,net,skip=()):
    if obj[0]=='circ':
        x,y=obj[1],obj[2]
        if not(BOARD[0]+0.6<x<BOARD[2]-0.6 and BOARD[1]+0.6<y<BOARD[3]-0.6): return False
        if any(pip(x,y,K) or min(dseg(x,y,*a,*b) for a,b in zip(K,K[1:]+K[:1]))<obj[3]+0.05 for K in KEEP): return False
    else:
        for K in KEEP:
            if pip(obj[1],obj[2],K) or pip(obj[3],obj[4],K): return False
    bb=(obj[1],obj[2]) if obj[0]=='circ' else ((obj[1]+obj[3])/2,(obj[2]+obj[4])/2)
    for o in OBS:
        if not(o[2]&layers) or any(o is s for s in skip): continue
        if o[3]==net and o[3]:
            if obj[0]=='circ' and o[0]=='circ' and math.hypot(obj[1]-o[1][0],obj[2]-o[1][1])<obj[3]+o[1][2]+0.25: return False   # no stacked vias
            continue
        c=clr(net,o[3]) if o[3] else 0.25
        if o[0]=='rect' and drect(bb[0],bb[1],o[1])>c+4: continue
        if dist_obj(obj,None,o)<c+M: return False
    return True
U=lambda:q(str(uuid.uuid4()))
VT=[v for v in kids(T,'via') if fl(kid(v,'size')[1])==0.6][0]
def add_via(x,y,net):
    v=copy.deepcopy(VT); kid(v,'at')[1:3]=[fm(x),fm(y)]; kid(v,'net')[1]=q(net); kid(v,'uuid')[1]=U(); T.append(v)
    OBS.append(('circ',(x,y,VIA_D/2),{'F','B'},net,None)); return v
def add_seg(x1,y1,x2,y2,w,layer,net):
    s=['segment',['start',fm(x1),fm(y1)],['end',fm(x2),fm(y2)],['width',fm(w)],['layer',q(layer)],['net',q(net)],['uuid',U()]]
    T.append(s); OBS.append(('seg',(x1,y1,x2,y2,w),{layer[0]},net,None)); return s
log=collections.Counter(); fails=[]; placed=[]
# ---------------- QFP ADCs: centre pour + via grid + inward stubs
def qfp_centre(ref,net='ISO_GND',half=3.9,grid=(-2.4,0.0,2.4)):
    f=FP[ref]; P=[p for p in padgeo(f)]; cx,cy=fl(kid(f,'at')[1]),fl(kid(f,'at')[2])
    z=['zone',['net',q(net)],['net_name',q(net)],['layer','"F.Cu"'],['uuid',U()],['name',q('GND_CENTRE_'+ref)],['hatch','edge','0.5'],
       ['connect_pads',['clearance','0.2']],['min_thickness','0.25'],['filled_areas_thickness','no'],
       ['fill','yes',['thermal_gap','0.3'],['thermal_bridge_width','0.3']],
       ['polygon',['pts']+[['xy',fm(cx+a),fm(cy+b)] for a,b in((-half,-half),(half,-half),(half,half),(-half,half))]]]
    T.append(z)
    for a in grid:
        for b in grid: add_via(cx+a,cy+b,net); log['qfp vias']+=1
    for p in P:
        if p['net']!=net: continue
        dx,dy=p['x']-cx,p['y']-cy
        if abs(dx)>abs(dy):      # left/right row: pin runs in x
            sx=math.copysign(1,dx); x1=p['x']-sx*(p['w']/2-0.15); x2=cx+sx*(half-0.4); add_seg(x1,p['y'],x2,p['y'],0.25,'F.Cu',net)
        else:
            sy=math.copysign(1,dy); y1=p['y']-sy*(p['h']/2-0.15); y2=cy+sy*(half-0.4); add_seg(p['x'],y1,p['x'],y2,0.25,'F.Cu',net)
        log['qfp stubs']+=1
    return {p['pad'] for p in P if p['net']==net}
done=set()
for r in('U15','U16'): done|={(r,k) for k in qfp_centre(r)}
# ---------------- DAC: exposed pad vias, ground pins tied into the EP
f=FP['U8']; cx,cy=fl(kid(f,'at')[1]),fl(kid(f,'at')[2])
for a in(-0.765,0.765):
    for b in(-0.765,0.765): add_via(cx+a,cy+b,'ISO_GND'); log['dac ep vias']+=1
for p in padgeo(f):
    if p['net']=='ISO_GND' and p['pad']!='41' and min(abs(p['x']-cx),abs(p['y']-cy))<2.0:      # corner pins get their own via below
        dx,dy=p['x']-cx,p['y']-cy
        if abs(dx)>abs(dy):
            ix=p['x']-math.copysign(p['w']/2-0.25,dx); ex,ey=cx+math.copysign(1.9,dx),p['y']
            add_seg(p['x'],p['y'],ix,p['y'],0.25,'F.Cu','ISO_GND'); add_seg(ix,p['y'],ex,ey,0.25,'F.Cu','ISO_GND')
        else:
            iy=p['y']-math.copysign(p['h']/2-0.25,dy); ex,ey=p['x'],cy+math.copysign(1.9,dy)
            add_seg(p['x'],p['y'],p['x'],iy,0.25,'F.Cu','ISO_GND'); add_seg(p['x'],iy,ex,ey,0.25,'F.Cu','ISO_GND')
        done.add(('U8',p['pad'])); log['dac pin ties']+=1
done.add(('U8','41'))
# ---------------- every other unconnected ground SMD pad: one via at the pad
for net,L in need.items():
    for p in L:
        key=(p['ref'],p['pad'])
        if key in done or p['kind']!='smd': continue
        f=FP[p['ref']]; ox,oy=p['x']-p['fx'],p['y']-p['fy']
        # outward = away from the part centre, along the pad's long axis for chip parts, along the pin for ICs
        if abs(ox)<1e-6 and abs(oy)<1e-6: dirs0=[(1,0)]
        elif abs(ox)>=abs(oy): dirs0=[(math.copysign(1,ox),0)]
        else: dirs0=[(0,math.copysign(1,oy))]
        ux,uy=dirs0[0]
        dirs=[(ux,uy,0.0),(uy,ux,0.5),(-uy,-ux,0.5),(ux*0.7071+uy*0.7071,uy*0.7071+ux*0.7071,0.3),(ux*0.7071-uy*0.7071,uy*0.7071-ux*0.7071,0.3),(-ux,-uy,1.5)]
        best=None; me=[o for o in OBS if o[4] is p]
        for dx,dy,pen in dirs:
            ext=abs(dx)*p['w']/2+abs(dy)*p['h']/2
            for g in(0.15,0.35,0.6,0.9,1.3,1.8,2.4):
                d=ext+VIA_D/2+g; x,y=p['x']+dx*d,p['y']+dy*d
                if (p['ref'],p['pad'],round(x,2),round(y,2)) in EXC: continue
                sx0,sy0=p['x']+dx*max(p['w']/2-0.07,0),p['y']+dy*max(p['h']/2-0.07,0)      # stub leaves from the pad edge facing the via
                via=('circ',x,y,VIA_D/2); st=('seg',sx0,sy0,x,y,min(W,p['w'],p['h']))
                if ok(via,{'F','B'},net) and ok(st,{'F'},net,skip=me):
                    c=d+pen
                    if best is None or c<best[0]: best=(c,x,y,sx0,sy0)
                    break
        if best is None:
            fails.append(key)
            x,y=p['x'],p['y']-0.3-0.3-0.15
            near=[(o[0],o[3].split('/')[-1],o[1] if o[0]!='poly' else 'poly') for o in OBS if o[3]==net and o[0]=='circ' and math.hypot(o[1][0]-x,o[1][1]-y)<1.2]
            print('  debug',key,'same-net vias near the up spot:',near)
            continue
        _,x,y,sx0,sy0=best; add_via(x,y,net); add_seg(sx0,sy0,x,y,min(W,p['w'],p['h']),'F.Cu',net); placed.append((p['ref'],p['pad'],round(x,2),round(y,2))); log['pad vias '+net]+=1
save(DST,T,tail)
json.dump(placed,open(DST+'.placed.json','w'))
print(dict(log)); print('no clean spot:',fails)
