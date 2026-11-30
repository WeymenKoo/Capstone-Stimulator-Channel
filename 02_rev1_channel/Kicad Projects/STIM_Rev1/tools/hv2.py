"""hv2.py in out TX RY : -HV only (stage 1 of -HV > analog > +/-9V). PROTOTYPE until approved.
L4 (In3) 0.5 mm trunk at x=TX from R451 north, one row per rib at y=RY+27k, via 0.8/0.4 at (166, 82+27k) 1 mm south of R151/R251/R351 pad 2, F stub to the pad.
B.Cu I_SENSE (CH1-3) and PUMP_REF (CH2-4) jogged to give the via 1.5 mm HV-HV clearance."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse,dump
T,tail=load(sys.argv[1]); TX=float(sys.argv[3]); RY=float(sys.argv[4]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
tdv=[dump(kid(x,'teardrops')) for x in T if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops')][0]
PAD={}
for fp in kids(T,'footprint'):
    r=fp_prop(fp,'Reference'); a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0)
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); PAD[(r,str(p[1]))]=(round(x0+f(pa[1])*math.cos(t)+f(pa[2])*math.sin(t),4),round(y0-f(pa[1])*math.sin(t)+f(pa[2])*math.cos(t),4),nm(p))
out=[]
def seg(net,L,a,b,w):
    if math.dist(a,b)>1e-6: out.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {w}) (layer "{L}") (net "{net}") (uuid "{uuid.uuid4()}"))'))
def via(net,p,s=0.6,d=0.3): out.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size {s}) (drill {d}) (layers "F.Cu" "B.Cu") {tdv} (net "{net}") (uuid "{uuid.uuid4()}"))'))
def path(net,L,pts,w=0.2):
    for a,b in zip(pts,pts[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); assert dx<1e-6 or dy<1e-6 or abs(dx-dy)<2e-3,(net,a,b); seg(net,L,a,b,w)
F,B,L4='F.Cu','B.Cu','In3.Cu'
def pin(ref,num,net): x,y,n=PAD[(ref,num)]; assert n==net,(ref,num,n,net); return (x,y)
def find(net,L,a,b):
    for x in T:
        if isinstance(x,list) and x and x[0]=='segment' and nm(x)==net and str(kid(x,'layer')[1]).strip('"')==L:
            s=tuple(map(f,kid(x,'start')[1:3])); e=tuple(map(f,kid(x,'end')[1:3]))
            if (math.dist(s,a)<.02 and math.dist(e,b)<.02) or (math.dist(s,b)<.02 and math.dist(e,a)<.02): return x
    raise SystemExit(f'not found {net} {L} {a} {b}')
N='-HV'
for k in range(4):
    yo=27*k; ni=f'/CH{k+1}/Howland Current Pump/I_SENSE'; S=lambda p:(p[0],p[1]+yo)
    if k<3:
        for a,b in [((161.0,81.25),(164.0,81.25)),((164.0,81.25),(165.45,79.8)),((165.45,79.8),(181.04,79.8))]: T.remove(find(ni,B,S(a),S(b)))
        path(ni,B,[S((161.0,81.25)),S((162.5,81.25)),S((163.95,79.8)),S((181.04,79.8))],0.5)
    if k==3: continue
    nr=f'/CH{k+2}/Howland Current Pump/PUMP_REF'
    for a,b in [((160.6,83.65),(165.0,83.65)),((165.0,83.65),(166.8,81.85)),((166.8,81.85),(171.4,81.85))]: T.remove(find(nr,B,S(a),S(b)))
    path(nr,B,[S((160.6,83.65)),S((161.2,84.25)),S((167.7,84.25)),S((170.1,81.85)),S((171.4,81.85))],0.5)
p451=pin('R451','2',N)
via(N,(166.5,163.25),0.8,0.4); path(N,F,[(166.5,163.25),(p451[0],162.75),p451],0.5)
path(N,L4,[(166.5,163.25),(165.75,164.0),(TX+0.5,164.0),(TX,163.5),(TX,RY+0.5),(TX+0.5,RY)],0.5)
d=RY-82.0
for k in range(3):
    y=RY+27*k; pd=pin('R%d51'%(k+1),'2',N)
    path(N,L4,[(TX+0.5,y) if k==0 else (TX,y),(166.0-d,y),(166.0,y-d)],0.5); via(N,(166.0,y-d),0.8,0.4)
    seg(N,F,(166.0,y-d),pd,0.5); print('pad',pd)
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('added',len(out))
