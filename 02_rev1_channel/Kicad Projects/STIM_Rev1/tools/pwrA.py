"""pwrA.py in out view.json backup.kicad_pcb : +/-9V and +/-12V distribution, option A (hybrid). PROTOTYPE until approved.
L3 (In2): one spine per rail at the pad columns, taps < 1 mm to the existing drop vias; +/-12V bottom rows y 178.75 / 180.0; DAC walls x 137.0 (-12V) / 138.25 (+12V).
L4 (In3): the short -12V links at U1 / U3 (as before the layer swap).  L6 (B.Cu): only the +9V / -9V bottom rows y 177.5 / 178.5 (east spines -> LDO outputs)."""
import sys,json,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse,dump
from pchk import *
T,tail=load(sys.argv[1]); D=json.load(open(sys.argv[3])); O,_=load(sys.argv[4]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
tdv=[dump(kid(x,'teardrops')) for x in T if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops')][0]
LK={'In2.Cu':'s3','In3.Cu':'s4','B.Cu':'sb'}; HV=('+HV','-HV','PUMP','HV_CH','ELECTRODE','Q1_','Q2_','I_SENSE')
out=[]; mine=[]; bad=[]; L=0
def seg(net,ly,a,b,w):
    global L
    if math.dist(a,b)<1e-6: return
    g,c=gap(D,LK[ly],a,b,w,net); need=((1.0 if ly=='B.Cu' else 0.3) if (c and any(h in c[1] for h in HV)) else 0.2)
    if g<need-1e-6: bad.append((net,ly,[round(v,2) for v in a+b],round(g,2),c[:4]))
    for n2,l2,a2,b2,w2 in mine:                      # against what this script already placed
        if n2!=net and l2==ly and dss(a,b,a2,b2)-(w+w2)/2<0.2-1e-6: bad.append((net,ly,[round(v,2) for v in a+b],'vs own',n2,[round(v,2) for v in a2+b2]))
    mine.append((net,ly,a,b,w)); L+=math.dist(a,b)
    out.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {w}) (layer "{ly}") (net "{net}") (uuid "{uuid.uuid4()}"))'))
def path(net,ly,pts,w=0.5):
    for a,b in zip(pts,pts[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); assert dx<1e-6 or dy<1e-6 or abs(dx-dy)<2e-3,(net,a,b); seg(net,ly,a,b,w)
def via(net,p):
    for x,y,r,n in D['ob']:
        if n!=net and math.hypot(x-p[0],y-p[1])-r-0.3<0.2: bad.append((net,'via',p,'near',n,(round(x,2),round(y,2))))
    out.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") {tdv} (net "{net}") (uuid "{uuid.uuid4()}"))')); D['ob'].append((p[0],p[1],0.3,net))
L3,L4,L6='In2.Cu','In3.Cu','B.Cu'
# ---- 1. old +/-12V pieces that are still valid (LDO side, DAC walls), from the backup
def old(net,ly_old,a,b):
    for x in kids(O,'segment'):
        if nm(x)==net and str(kid(x,'layer')[1]).strip('"')==ly_old:
            s=tuple(map(f,kid(x,'start')[1:3])); e=tuple(map(f,kid(x,'end')[1:3]))
            if (math.dist(s,a)<.02 and math.dist(e,b)<.02) or (math.dist(s,b)<.02 and math.dist(e,a)<.02): return f(kid(x,'width')[1])
    raise SystemExit(f'old piece not found {net} {a} {b}')
for a,b in [((138.25,87.75),(131.0,80.5)),((138.25,147.25),(138.25,87.75)),((133.25,152.25),(138.25,147.25)),((123.5,157.5),(128.75,152.25)),((128.75,152.25),(133.25,152.25)),((123.5,162.0),(123.5,157.5)),((118.25,166.75),(121.0,164.0)),((121.0,164.0),(123.5,164.0)),((118.25,172.0),(118.25,166.75)),((114.85,175.4),(118.25,172.0)),((105.0,175.4),(105.0,173.0)),((100.05,180.35),(105.0,175.4)),((105.0,175.4),(114.85,175.4)),((101.95,182.25),(100.05,180.35)),((127.75,182.25),(101.95,182.25))]:
    seg('+12V',L3,a,b,old('+12V','In2.Cu',a,b))
for a,b in [((119.0,162.5),(119.0,159.5)),((123.5,167.0),(119.0,162.5)),((123.5,171.0),(123.5,167.0)),((116.15,180.35),(123.5,173.0)),((105.13,180.35),(116.15,180.35))]:
    seg('-12V',L4,a,b,old('-12V','In3.Cu',a,b))
via('-12V',(119.0,159.5))
path('-12V',L3,[(119.0,159.5),(137.0,141.5),(137.0,99.25),(126.0,88.25),(119.5,88.25),(115.0,83.75),(115.0,82.0)],0.5)
# ---- 2. west 9 V spines (U109-U409, C126.. / C127..), L3
path('+9V',L3,[(145.25,73.0),(145.25,163.0),(131.25,163.0)]); path('-9V',L3,[(147.75,70.25),(147.75,171.25),(147.0,172.0),(131.25,172.0)])
for k in range(4): path('+9V',L3,[(144.47,73+27*k),(145.25,73+27*k)]); path('-9V',L3,[(148.75,70.25+27*k),(147.75,70.25+27*k)])
# ---- 3. east spines, L3
ROW={'-12V':178.75,'+12V':180.0,'+9V':177.5,'-9V':178.5}
SP=[('-12V',194.5,193.53,62.98),('+12V',202.25,201.4,58.6),('+9V',207.25,206.5,59.17),('+12V',211.0,211.84,74.0),('-9V',213.5,212.58,59.17)]
XB={}
for net,sx,dx,dy in SP:
    lo=None
    for off in (0,0.5,-0.5,1,-1,1.5,-1.5,2,-2,2.5,-2.5,3,-3):
        x2=sx+off; g,c=gap(D,'s3',(x2,164.0+abs(off)),(x2,ROW[net]),0.5,net)
        if g>=0.2 and all(abs(x2-v)>=1.0 for v in XB.values()): lo=x2; break
    assert lo is not None,net
    path(net,L3,[(sx,dy),(sx,164.0),(lo,164.0+abs(lo-sx)),(lo,ROW[net])]); XB[(net,sx)]=lo
    for k in range(4): path(net,L3,[(dx,dy+27*k),(sx,dy+27*k)])
print('spine bottoms',XB)
# ---- 4. bottom rows; all four step north of the HV input connector pads at (175.75 / 181.8, 180.0)
def bump(y,d,x1=184.5,x2=173.0): a=abs(d); return [(x1+a,y),(x1,y+d),(x2,y+d),(x2-a,y)]
path('-12V',L3,[(XB[('-12V',194.5)],178.75)]+bump(178.75,-2.0)+[(129.25,178.75),(123.5,173.0)])
path('+12V',L3,[(XB[('+12V',211.0)],180.0)]+bump(180.0,-2.0)+[(130.0,180.0),(127.75,182.25)])
for net,sx,src in (('+9V',207.25,(131.25,164.0)),('-9V',213.5,(131.25,173.0))):
    x=XB[(net,sx)]; y=ROW[net]; via(net,(x,y))
    if net=='+9V': path(net,L6,[(x,y)]+bump(y,-1.0)+[(134.0,y),(133.0,y-1.0),(133.0,165.0),(132.0,164.0),src])
    else: path(net,L6,[(x,y)]+bump(y,-1.0)+[(132.25,y),(131.25,y-1.0),src])
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail)
print('added',len(out),'items, length',round(L),'mm; own-check problems',len(bad))
for b in bad[:25]: print('  ',b)
by={}
for n,l,a,b,w in mine: by[(n,l)]=by.get((n,l),0)+math.dist(a,b)
print({k:round(v) for k,v in sorted(by.items())})
