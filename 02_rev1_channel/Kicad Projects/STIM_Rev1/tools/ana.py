"""ana.py in out : PLAN PROTOTYPE (not for the live board until approved).
8 monitor lines U15 -> channels: F stub -> via column x 134 -> B.Cu across the 12 V / DAC_CMD wall -> via -> L3 lanes (x 139.5 / 143.5 / 145.25 / 146.25) -> L3 rows on the ribs -> via -> F stub.
-HV: L4 trunk x 139.5 + one row per rib -> via in R151 / R251 / R351 pad 2; I_SENSE and PUMP_REF (B.Cu) pulled 1.5 mm clear of that via in every channel."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse,dump
T,tail=load(sys.argv[1]); f=float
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
F,B,L3,L4='F.Cu','B.Cu','In2.Cu','In3.Cu'
def pin(ref,num,net): x,y,n=PAD[(ref,num)]; assert n==net,(ref,num,n,net); return (x,y)
def find(net,L,a,b):
    for x in T:
        if isinstance(x,list) and x and x[0]=='segment' and nm(x)==net and str(kid(x,'layer')[1]).strip('"')==L:
            s=tuple(map(f,kid(x,'start')[1:3])); e=tuple(map(f,kid(x,'end')[1:3]))
            if (math.dist(s,a)<.02 and math.dist(e,b)<.02) or (math.dist(s,b)<.02 and math.dist(e,a)<.02): return x
    raise SystemExit(f'not found {net} {L} {a} {b}')
# ---------------- monitor lines
U15={'V1':'63','I1':'61','V2':'59','I2':'57','V3':'55','I3':'53','V4':'51','I4':'49'}
NET=lambda k:('/V_ELEC%s_MON'%k[1]) if k[0]=='V' else ('/I_MON%s'%k[1])
LANE={'V1':(140.5,139.5),'I1':(143.5,143.5),'V2':(145.25,145.25),'I2':(146.25,146.25),'V3':(146.25,146.25),'I3':(145.25,145.25),'V4':(143.5,143.5),'I4':(140.5,139.5)}
def east(c,net_v,start_v,net_i,start_i):
    """rib template (CH2 numbers, shifted by 27 mm per channel): V row north, I row south, to the vias at the amplifiers"""
    yo=27*(c-2)
    pv=start_v+[(190.0,83.0+yo),(192.0,81.0+yo),(205.5,81.0+yo)]
    path(net_v,L3,pv); via(net_v,(205.5,81.0+yo)); p=pin('U2%d'%c,'4',net_v); d=p[0]-207.35
    path(net_v,F,[(205.5,81.0+yo),(207.35,81.0+yo),(p[0],81.0+yo+d),p])
    p=pin('U%d15'%c,'6',net_i); pi_=start_i+[(194.25,83.5+yo),(196.0,81.75+yo)]
    path(net_i,L3,pi_); via(net_i,(196.0,81.75+yo)); path(net_i,F,[(196.0,81.75+yo),(196.0,p[1]),p])
for k,pn in U15.items():
    n=NET(k); p=pin('U15',pn,n); vx,lx=LANE[k]; y=p[1]
    path(n,F,[p,(134.0,y)]); via(n,(134.0,y)); path(n,B,[(134.0,y),(vx,y)]); via(n,(vx,y))
st={}
st['V2']=[(145.25,102.25),(145.25,83.5),(145.75,83.0)]
st['I2']=[(146.25,103.25),(146.25,84.0),(146.75,83.5)]
st['V3']=[(146.25,104.25),(146.25,109.5),(146.75,110.0)]
st['I3']=[(145.25,105.25),(145.25,110.0),(145.75,110.5)]
st['V4']=[(143.5,106.25),(143.5,136.5),(144.0,137.0)]
st['I4']=[(140.5,107.25),(139.5,108.25),(139.5,137.0),(140.0,137.5)]
st['V1']=[(140.5,100.25),(139.5,99.25),(139.5,60.25),(140.0,59.75),(172.5,59.75),(175.25,57.0),(188.0,57.0),(189.0,56.0)]
st['I1']=[(143.5,101.25),(143.5,60.75),(144.0,60.25),(172.75,60.25),(175.5,57.5),(190.75,57.5),(191.75,56.5)]
for c in (1,2,3,4): east(c,NET('V%d'%c),st['V%d'%c],NET('I%d'%c),st['I%d'%c])
# ---------------- -HV
N='-HV'
for k in range(4):                       # B.Cu: I_SENSE and PUMP_REF clear of the pad via (all channels, kept identical)
    yo=27*k; ni=f'/CH{k+1}/Howland Current Pump/I_SENSE'; nr=f'/CH{k+1}/Howland Current Pump/PUMP_REF'
    S=lambda p:(p[0],p[1]+yo)
    if k<3:
        for a,b in [((161.0,81.25),(164.0,81.25)),((164.0,81.25),(165.45,79.8)),((165.45,79.8),(181.04,79.8))]: T.remove(find(ni,B,S(a),S(b)))
        path(ni,B,[S((161.0,81.25)),S((162.5,81.25)),S((163.95,79.8)),S((181.04,79.8))],0.5)
    if k==3: continue
    nr=f'/CH{k+2}/Howland Current Pump/PUMP_REF'
    for a,b in [((160.6,83.65),(165.0,83.65)),((165.0,83.65),(166.8,81.85)),((166.8,81.85),(171.4,81.85))]: T.remove(find(nr,B,S(a),S(b)))
    path(nr,B,[S((160.6,83.65)),S((161.2,84.25)),S((167.7,84.25)),S((170.1,81.85)),S((171.4,81.85))],0.5)
for x in T:
    if isinstance(x,list) and x and x[0]=='segment' and nm(x)==N: pass
p451=pin('R451','2',N)
via(N,(166.5,163.25),0.8,0.4); path(N,F,[(166.5,163.25),(p451[0],162.75),p451],0.5)
path(N,L4,[(166.5,163.25),(165.75,164.0),(140.0,164.0),(139.5,163.5),(139.5,83.5),(140.0,83.0)],0.5)
for k,y in enumerate((83.0,110.0,137.0)):
    pd=pin('R%d51'%(k+1),'2',N)
    path(N,L4,[(140.0,y) if k==0 else (139.5,y),(165.0,y),(166.0,y-1.0)],0.5); via(N,(166.0,y-1.0),0.8,0.4)
    seg(N,F,(166.0,y-1.0),pd,0.5)
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('added',len(out))
