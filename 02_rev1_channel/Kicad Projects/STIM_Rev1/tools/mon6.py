"""mon6.py in out RV RI [nohv] : 8 monitor lines U15 -> channels entirely on B.Cu (L6). PROTOTYPE until approved.\nF stub -> via x 134 -> B.Cu lanes x 142.0 / 143.5 / 145.25 / 146.25 -> B.Cu rib rows y RV / RI (+27k) -> via -> F stub."""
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
import os
F,B,L3,L4='F.Cu',os.environ.get('MONLAYER','B.Cu'),'In2.Cu','In3.Cu'
def pin(ref,num,net): x,y,n=PAD[(ref,num)]; assert n==net,(ref,num,n,net); return (x,y)
def find(net,L,a,b):
    for x in T:
        if isinstance(x,list) and x and x[0]=='segment' and nm(x)==net and str(kid(x,'layer')[1]).strip('"')==L:
            s=tuple(map(f,kid(x,'start')[1:3])); e=tuple(map(f,kid(x,'end')[1:3]))
            if (math.dist(s,a)<.02 and math.dist(e,b)<.02) or (math.dist(s,b)<.02 and math.dist(e,a)<.02): return x
    raise SystemExit(f'not found {net} {L} {a} {b}')
# ---------------- monitor lines, all on B.Cu (L6)
U15={'V1':'63','I1':'61','V2':'59','I2':'57','V3':'55','I3':'53','V4':'51','I4':'49'}
NET=lambda k:('/V_ELEC%s_MON'%k[1]) if k[0]=='V' else ('/I_MON%s'%k[1])
RV,RI=float(sys.argv[3]),float(sys.argv[4])          # rib row y (CH2 numbers, +27 per channel). CH1 enters along its own top edge.
def east(c,net_v,pv,net_i,pi_,rv,ri):
    yo=27*(c-2)
    pv=pv+[(193.0-(rv-81.0),rv+yo),(193.0,81.0+yo),(205.5,81.0+yo)]
    path(net_v,B,pv); via(net_v,(205.5,81.0+yo)); p=pin('U2%d'%c,'4',net_v); d=p[0]-207.35
    path(net_v,F,[(205.5,81.0+yo),(207.35,81.0+yo),(p[0],81.0+yo+d),p])
    p=pin('U%d15'%c,'6',net_i); pi_=pi_+[(196.0-(ri-81.75),ri+yo),(196.0,81.75+yo)]
    path(net_i,B,pi_); via(net_i,(196.0,81.75+yo)); path(net_i,F,[(196.0,81.75+yo),(196.0,p[1]),p])
Y={}
for k,pn in U15.items():
    n=NET(k); p=pin('U15',pn,n); Y[k]=p[1]; path(n,F,[p,(134.0,p[1])]); via(n,(134.0,p[1]))
def lane(k,lx,up): y=Y[k]; return [(134.0,y),(lx-0.5,y),(lx,y-0.5 if up else y+0.5)]
st={}
st['V1']=lane('V1',142.0,1)+[(142.0,63.75),(142.5,63.25),(142.5,60.25),(143.0,59.75),(156.5,59.75),(157.0,59.25),(172.0,59.25),(174.25,57.0),(188.0,57.0),(189.0,56.0)]
st['I1']=lane('I1',143.5,1)+[(143.5,60.75),(144.0,60.25),(156.7071,60.25),(157.2071,59.75),(172.5,59.75),(174.75,57.5),(190.75,57.5),(191.75,56.5)]
st['V2']=lane('V2',145.25,1)+[(145.25,RV+0.5),(145.75,RV)]
st['I2']=lane('I2',146.25,1)+[(146.25,RI+0.5),(146.75,RI)]
st['V3']=lane('V3',146.25,0)+[(146.25,RV+27-0.5),(146.75,RV+27)]
st['I3']=lane('I3',145.25,0)+[(145.25,RI+27-0.5),(145.75,RI+27)]
st['V4']=lane('V4',143.5,0)+[(143.5,RV+54-0.5),(144.0,RV+54)]
st['I4']=lane('I4',142.0,0)+[(142.0,RI+54-0.5),(142.5,RI+54)]
for c in (1,2,3,4): east(c,NET('V%d'%c),st['V%d'%c],NET('I%d'%c),st['I%d'%c],*((83.0,83.5) if c==1 else (RV,RI)))
# +HV rib runs on B.Cu (x 170.8 - 197.45, y 57.2 + 27k) and their vias: taken out for now (user), bus x 208.3 and its diagonals stay
n0=len(T); P2=lambda x,k:(f(kid(x,k)[1]),f(kid(x,k)[2]))
def hvrib(x):
    if not(isinstance(x,list) and x and nm(x)=='+HV'): return False
    if x[0]=='via': p=P2(x,'at'); return abs(p[0]-170.8)<.01 and any(abs(p[1]-57.2-27*k)<.01 for k in range(4))
    if x[0]=='segment' and 'B.Cu' in str(kid(x,'layer')[1]): a,b=P2(x,'start'),P2(x,'end'); return abs(a[1]-b[1])<.01 and {round(a[0],2),round(b[0],2)}=={170.8,197.45}
    return False
T[:]=[x for x in T if not (hvrib(x) and not os.environ.get('KEEPHV'))]; print('+HV rib items removed',n0-len(T))
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('added',len(out))
