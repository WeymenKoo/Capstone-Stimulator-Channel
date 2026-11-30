"""pwr_opts.py view.json out.json : concept routes for +/-9V and +/-12V, options A and B, with own clearance check (not DRC)."""
import sys,json; sys.path.insert(0,'.')
from pchk import *
D=json.load(open(sys.argv[1])); HV=('+HV','-HV','PUMP','HV_CH','ELECTRODE','Q1_','Q2_','I_SENSE')
def need(layer,cul):
    if cul is None: return 0.2
    hv=any(h in cul[1] for h in HV); return (1.0 if layer=='sb' else 0.3) if hv else 0.2
R={'A':[],'B':[]}; bad={'A':[],'B':[]}
def add(o,net,layer,pts,w=0.5):
    for a,b in zip(pts,pts[1:]):
        g,c=gap(D,layer,a,b,w,net); R[o].append((net,'In2.Cu' if layer=='s3' else 'B.Cu',a,b,w))
        if g<need(layer,c)-1e-6: bad[o].append((net,layer,[round(v,2) for v in a+b],round(g,2),c[:4] if c else None))
def west(o):
    add(o,'+9V','s3',[(145.25,73.0),(145.25,163.0),(131.25,163.0)]); add(o,'-9V','s3',[(149.5,70.25),(149.5,166.0),(147.5,168.0),(147.5,171.5),(147.0,172.0),(131.25,172.0)])
    for k in range(4): add(o,'+9V','s3',[(144.47,73+27*k),(145.25,73+27*k)]); add(o,'-9V','s3',[(148.75,70.25+27*k),(149.5,70.25+27*k)])
ROW={'+9V':177.5,'-9V':178.5,'-12V':179.5,'+12V':180.5}; SRC={'+9V':(131.25,164.0),'-9V':(131.25,173.0),'-12V':(123.5,173.0),'+12V':(123.5,164.0)}
# ---- A: L3 spines at the pad columns, L6 bundle along the bottom
west('A')
XB={}
SP=[('-12V',194.5,193.53,62.98),('+12V',202.25,201.4,58.6),('+9V',207.25,206.5,59.17),('+12V',211.0,211.84,74.0),('-9V',213.5,212.58,59.17)]
for net,sx,dx,dy in SP:
    lo=None
    for off in (0,0.5,-0.5,1,-1,1.5,-1.5,2,-2,2.5,-2.5,3,-3):          # lower section (y 164+) may need a side-step past the ISO_GND vias
        x2=sx+off; g,c=gap(D,'s3',(x2,164.0+abs(off)),(x2,ROW[net]),0.5,net)
        if g>=0.2: lo=x2; break
    add('A',net,'s3',[(sx,dy),(sx,164.0),(lo,164.0+abs(lo-sx)),(lo,ROW[net])]); XB[(net,sx)]=lo
    for k in range(4): add('A',net,'s3',[(dx,dy+27*k),(sx,dy+27*k)])
for net,y in ROW.items():
    xe=max(XB[(n,sx)] for n,sx,_,_ in SP if n==net); s=SRC[net]
    add('A',net,'sb',[(xe,y),(s[0]-1.5 if net.endswith('12V') else s[0]+1.5,y)])
# ---- B: L6 bundle bottom + east edge, L3 taps
west('B')
EX={'+9V':228.0,'-9V':229.5,'-12V':231.0,'+12V':232.5}
TAP=[('-12V',193.53,62.98),('+12V',201.4,57.4),('+9V',206.5,59.17),('+12V',211.84,74.0),('-9V',212.58,60.17)]
for net,y in ROW.items():
    s=SRC[net]; x=EX[net]; top=min(t[2] for t in TAP if t[0]==net)
    add('B',net,'sb',[(s[0]-1.5 if net.endswith('12V') else s[0]+1.5,y),(x-(y-176.0)*0+0,y)][:0] or [((s[0]-1.5 if net.endswith('12V') else s[0]+1.5),y),(x-1.0,y),(x,y-1.0),(x,top)])
def tap(net,k,pts,w=0.3): add('B',net,'s3',[(x,y+27*k) for x,y in pts],w)
for k in range(4):
    tap('-9V',k,[(EX['-9V'],59.17),(212.58,59.17)])
    tap('+9V',k,[(EX['+9V'],60.4),(207.73,60.4),(206.5,59.17)])
    tap('+12V',k,[(EX['+12V'],57.4),(206.5,57.4),(205.4,56.3),(199.1,56.3),(201.4,58.6)])
    tap('+12V',k,[(EX['+12V'],74.0),(211.84,74.0)])
    tap('-12V',k,[(EX['-12V'],62.98),(193.53,62.98)])
for o in 'AB':
    L=sum(math.dist(a,b) for _,_,a,b,_ in R[o]); print(o,'segments',len(R[o]),'length',round(L),'mm  problems',len(bad[o]))
    for b in bad[o][:14]: print('   ',b)
json.dump(R,open(sys.argv[2],'w'))
