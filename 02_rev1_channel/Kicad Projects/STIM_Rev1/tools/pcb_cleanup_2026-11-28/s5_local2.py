"""S5 (local part): monitor nets up to, not into, the converters. V_MONn divider -> buffer input and the buffer's
V_ELECn_MON feedback (routed once on CH2 against every channel's surroundings, copied to CH1/3/4), V_ISO5_MON, Net-(D3-A).
Pins of U8/U15/U16 are left open for the user. usage: s5_local.py in out project.kicad_pro"""
import sys,copy,uuid,re
from router import Board
from pcbio import *
from kb import fm
from shapely import affinity
SRC,DST,PRO=sys.argv[1:4]; SKIP={'U8','U15','U16'}; W=0.2
class SB(Board):
    def groups(s,net):
        keep=s.items
        s.items=[it for it in keep if not(it[2]==net and it[3].startswith('pad:') and it[3][4:] in SKIP)]
        try: return Board.groups(s,net)
        finally: s.items=keep
B=SB(SRC,PRO); B.xm=0.02
# U21 (CH1) pin 2: S3 gave it a -9V via under the body; U22-U24 escape on F to the cap's via. Make CH1 the same so the
# buffer feedback can run under every package.
fl=float; yA=fl(kid(B.FP['U21'],'at')[2]); yB=fl(kid(B.FP['U22'],'at')[2]); x0=fl(kid(B.FP['U21'],'at')[1])
def pts(s): return [(fl(kid(s,k)[1]),fl(kid(s,k)[2])) for k in('start','end','at') if kid(s,k)]
n9=lambda s:str(kid(s,'net')[1]).strip('"')=='-9V'
kill=[v for v in kids(B.T,'via') if n9(v) and abs(pts(v)[0][0]-x0)<0.9 and abs(pts(v)[0][1]-yA)<0.9]
for v in kill:
    c=pts(v)[0]
    for s in [s for s in kids(B.T,'segment') if n9(s) and any(abs(p[0]-c[0])<0.05 and abs(p[1]-c[1])<0.05 for p in pts(s))]: B.T.remove(s)
    B.T.remove(v)
have={tuple(round(c,2) for p in pts(s) for c in p) for s in kids(B.T,'segment') if n9(s)}
add=0
for s in kids(B.T,'segment'):
    P_=pts(s)
    if n9(s) and str(kid(s,'layer')[1]).strip('"')=='F.Cu' and all(x0+0.3<=p[0]<=x0+3.3 and yB-0.3<=p[1]<=yB+1.4 for p in P_):
        key=tuple(round(c,2) for p in P_ for c in (p[0],p[1]-(yB-yA)))
        if key in have: continue
        n=copy.deepcopy(s)
        for k in('start','end'): kid(n,k)[2]=fm(fl(kid(n,k)[2])-(yB-yA))
        kid(n,'uuid')[1]=q(str(uuid.uuid4())); B.T.append(n); add+=1
print('U21 pin 2: removed %d via under the body, copied %d escape segments from U22'%(len(kill),add)); B.reload()
W=0.2
from shapely.geometry import LineString
import math,itertools,numpy as np
R4=lambda p:(round(p[0],4),round(p[1],4))
def pad(ref,net): return [R4((p['x'],p['y'])) for p in B.pads if p['ref']==ref and p['net']==net]
def clear(net,pts):
    g=LineString(pts)
    for it,L,n,k in B.items:
        if 'F' in L and n!=net and it.distance(g)<(B.clr(net,n) if n else 0.25)+W/2+0.03: return False
    return all(not k.intersects(g.buffer(W/2)) for k in B.keep)
def pats(P,Q):
    dx,dy=Q[0]-P[0],Q[1]-P[1]; sx=math.copysign(1,dx) if dx else 1; sy=math.copysign(1,dy) if dy else 1
    if abs(dx)<1e-6 or abs(dy)<1e-6 or abs(abs(dx)-abs(dy))<1e-6: yield [P,Q]
    if 1e-6<abs(dy)<abs(dx)-0.4:                                               # dog-leg: H, 45 of |dy|, H
        for x1 in np.arange(P[0]+sx*0.2,Q[0]-sx*(abs(dy)+0.2),sx*0.05): yield [P,(x1,P[1]),(x1+sx*abs(dy),Q[1]),Q]
    if 1e-6<abs(dx)<abs(dy)-0.4:
        for y1 in np.arange(P[1]+sy*0.2,Q[1]-sy*(abs(dx)+0.2),sy*0.05): yield [P,(P[0],y1),(Q[0],y1+sy*abs(dx)),Q]
    A=(0.3,0.5,0.75,1.0)
    for xc in np.arange(min(P[0],Q[0])+0.3,max(P[0],Q[0])-0.3,0.025):          # H 45 V 45 H
        for a,b in itertools.product(A,A):
            if a+b<=abs(dy)-0.2 and (xc-sx*a-P[0])*sx>0.2 and (Q[0]-(xc+sx*b))*sx>0.2:
                yield [P,(xc-sx*a,P[1]),(xc,P[1]+sy*a),(xc,Q[1]-sy*b),(xc+sx*b,Q[1]),Q]
    for yc in np.arange(min(P[1],Q[1])-3,max(P[1],Q[1])+3,0.05):               # V 45 H 45 V (may detour)
        s1=math.copysign(1,yc-P[1]); s2=math.copysign(1,Q[1]-yc)
        for a,b in itertools.product(A,A):
            if abs(yc-P[1])>a+0.2 and abs(Q[1]-yc)>b+0.2 and abs(dx)>a+b+0.2:
                yield [P,(P[0],yc-s1*a),(P[0]+sx*a,yc),(Q[0]-sx*b,yc),(Q[0],yc+s2*b),Q]
SEG=[]
def emit(net,pts):
    pts=[R4(p) for p in pts]
    for a,b in zip(pts,pts[1:]): SEG.append((net,a,b))
def best(jobs):
    """jobs: list of (net,P,Q) that must use the same shape; returns per-job vertex lists"""
    net,P,Q=jobs[0]; cands=sorted(pats(P,Q),key=lambda p:(LineString(p).length,len(p)))
    for c in cands:
        outs=[]
        for n2,P2,Q2 in jobs:                      # same shape, re-anchored on each channel's own pad centres
            d0=(P2[0]-P[0],P2[1]-P[1]); d1=(Q2[0]-Q[0],Q2[1]-Q[1])
            if max(abs(d0[0]-d1[0]),abs(d0[1]-d1[1]))>1e-3: p2=None; break
            p2=[(x+d0[0],y+d0[1]) for x,y in c]; p2[0]=P2; p2[-1]=Q2
            if not clear(n2,p2): p2=None; break
            outs.append((n2,p2))
        if p2 is not None: return outs
    return None
rep=[]
def do(name,jobs):
    r=best(jobs)
    if r is None: rep.append('  %-12s FAILED'%name); return
    for n,p in r: emit(n,p)
    rep.append('  %-12s %d legs, %.1f mm, x%d'%(name,len(r[0][1])-1,LineString(r[0][1]).length,len(r)))
do('V_ISO5_MON',[('/V_ISO5_MON',pad('R58','/V_ISO5_MON')[0],pad('R59','/V_ISO5_MON')[0])])
do('Net-(D3-A)',[('Net-(D3-A)',pad('D3','Net-(D3-A)')[0],pad('R11','Net-(D3-A)')[0])])
ch='1234'
do('V_ELECn fb',[('/V_ELEC%s_MON'%c,)+tuple(sorted(pad('U2'+c,'/V_ELEC%s_MON'%c))) for c in '2134'])
for tgt in('R%s28','C%s30','R20B%s01'):
    jobs=[('/V_MON%s'%c,pad('U2'+c,'/V_MON%s'%c)[0],pad(tgt%c,'/V_MON%s'%c)[0]) for c in '2134']
    n0=len(rep); do('V_MONn in',jobs)
    if 'FAILED' not in rep[-1]: rep[-1]+=' -> '+tgt%'n'; break
    rep.pop()
else: rep.append('  V_MONn in    FAILED')
U_=lambda:q(str(uuid.uuid4()))
for net,a,b in SEG:
    B.T.append(['segment',['start',fm(a[0]),fm(a[1])],['end',fm(b[0]),fm(b[1])],['width',fm(W)],['layer',q('F.Cu')],['net',q(net)],['uuid',U_()]])
print('\n'.join(rep)); B.save(DST)
