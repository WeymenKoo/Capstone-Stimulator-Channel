"""adsdac.py in out : U8 (DAC81408, VQFN-40): 12 thermal vias in the exposed pad as footprint pads (pad "41", 0.6/0.3, on the gap lines
between the paste windows), and a 0.25 mm F.Cu link from every ISO_GND pin (10, 15, 16, 17, 35, 36) into the exposed pad."""
import sys,copy,uuid,math; sys.path.insert(0,'.')
from pcbio import *; from kb import fm; from ksx import parse,q
T,tail=load(sys.argv[1]); f=float
U=[x for x in kids(T,'footprint') if fp_prop(x,'Reference')=='U8'][0]; a=kid(U,'at'); cx,cy,rot=f(a[1]),f(a[2]),f(a[3]); assert rot==180
ep=[p for p in kids(U,'pad') if str(p[1]).strip('"')=='41'][0]; assert str(kid(ep,'net')[1]).strip('"')=='ISO_GND'
g=0.765; e=1.95
pts=[(sx*g,sy*g) for sx in(-1,1) for sy in(-1,1)]+[(sx*g,sy*e) for sx in(-1,1) for sy in(-1,1)]+[(sx*e,sy*g) for sx in(-1,1) for sy in(-1,1)]
new=[]
for x,y in pts:
    p=copy.deepcopy(ep); p[2]='thru_hole'; p[3]='circle'; kid(p,'at')[1:3]=[fm(x),fm(y)]; kid(p,'size')[1:3]=['0.6','0.6']
    i=p.index(kid(p,'size')); p.insert(i+1,['drill','0.3']); kid(p,'layers')[1:]=[q('*.Cu')]
    if kid(p,'uuid'): kid(p,'uuid')[1]=q(str(uuid.uuid4()))
    if kid(p,'teardrops'): p.remove(kid(p,'teardrops'))
    new.append(p)
i=U.index(ep); U[i+1:i+1]=new
segs=[]
for p in kids(U,'pad'):
    n=str(p[1]).strip('"')
    if n in('15','16','17','35','36'):   # pin 10 is already tied by its own escape; a link there would pass 0.125 mm from pad 11
        assert str(kid(p,'net')[1]).strip('"')=='ISO_GND',n
        lx,ly=f(kid(p,'at')[1]),f(kid(p,'at')[2]); X,Y=cx-lx,cy-ly
        if abs(ly)>abs(lx): tx,ty=X,cy-math.copysign(1.95,ly)
        else: tx,ty=cx-math.copysign(1.95,lx),Y
        segs.append(parse(f'(segment (start {fm(X)} {fm(Y)}) (end {fm(tx)} {fm(ty)}) (width 0.25) (layer "F.Cu") (net "ISO_GND") (uuid "{uuid.uuid4()}"))'))
i=max(k for k,x in enumerate(T) if isinstance(x,list) and x and x[0]=='segment'); T[i+1:i+1]=segs
save(sys.argv[2],T,tail); print('thermal via pads',len(new),'links',len(segs))
