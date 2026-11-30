"""hvn.py in out [XV] : -HV comb on L4 (In3.Cu), 0.5 mm. Start: via on the F.Cu -HV track by R451; vertical west of the pump voids;
one branch per channel boundary (2 mm below the boundary, clear of the test-point holes) to a via beside R151 / R251 / R351 pad 2."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse,dump
T,tail=load(sys.argv[1]); f=float; XV=float(sys.argv[3]) if len(sys.argv)>3 else 147.75
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
tdv=[dump(kid(x,'teardrops')) for x in T if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops')][0]
out=[]; N='-HV'
def seg(L,a,b,w): out.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {w}) (layer "{L}") (net "{N}") (uuid "{uuid.uuid4()}"))'))
def via(p): out.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") {tdv} (net "{N}") (uuid "{uuid.uuid4()}"))'))
def path(L,pts,w=0.5):
    for a,b in zip(pts,pts[1:]):
        dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); assert dx<1e-6 or dy<1e-6 or abs(dx-dy)<1e-6,(a,b); seg(L,a,b,w)
# start via: on the existing F.Cu diagonal (161.5,166.5)-(166,162) -> split it at (164.5,163.5)
for x in T:
    if isinstance(x,list) and x and x[0]=='segment' and nm(x)==N:
        s=tuple(map(f,kid(x,'start')[1:3])); e=tuple(map(f,kid(x,'end')[1:3]))
        if {s,e}=={(161.5,166.5),(166.0,162.0)}:
            w=kid(x,'width')[1]; T.remove(x); seg('F.Cu',(161.5,166.5),(164.5,163.5),w); seg('F.Cu',(164.5,163.5),(166.0,162.0),w); break
else: raise SystemExit('start track not found')
via((164.5,163.5))
I='In3.Cu'
ys=[137.0,110.0,83.0]
path(I,[(164.5,163.5),(164.0,164.0),(XV+0.5,164.0),(XV,163.5),(XV,ys[0])]); path(I,[(XV,ys[0]),(XV,ys[1])]); path(I,[(XV,ys[1]),(XV,ys[2]+0.5),(XV+0.5,ys[2])])
for k,y in enumerate(ys):
    start=(XV,y) if k<2 else (XV+0.5,y)
    path(I,[start,(162.0,y),(164.0,y-2.0)]); via((164.0,y-2.0))
    pad=(166.0,y-2.04)
    seg('F.Cu',(164.0,y-2.0),(165.0,y-2.0),0.5); seg('F.Cu',(165.0,y-2.0),(166.0,y-2.0),0.5)
i=max(k for k,x_ in enumerate(T) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
T[i+1:i+1]=out; save(sys.argv[2],T,tail); print('added',len(out),'XV',XV)
