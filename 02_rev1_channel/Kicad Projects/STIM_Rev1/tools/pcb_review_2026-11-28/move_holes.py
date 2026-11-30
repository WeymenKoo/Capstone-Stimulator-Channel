"""move_holes.py in out REF=x,y ... : move mounting-hole footprints; their keepout zones (board coords) move with them."""
import sys; sys.path.insert(0,'.')
from pcbio import *
b,tail=load(sys.argv[1]); f=float
fmt=lambda v:f'{v:.4f}'.rstrip('0').rstrip('.')
tgt={a.split('=')[0]:tuple(map(float,a.split('=')[1].split(','))) for a in sys.argv[3:]}
for fp in kids(b,'footprint'):
    r=fp_prop(fp,'Reference')
    if r in tgt:
        a=kid(fp,'at'); dx,dy=tgt[r][0]-f(a[1]),tgt[r][1]-f(a[2]); a[1],a[2]=fmt(tgt[r][0]),fmt(tgt[r][1])
        for z in kids(fp,'zone'):
            for p in kids(kid(kid(z,'polygon'),'pts'),'xy'): p[1],p[2]=fmt(f(p[1])+dx),fmt(f(p[2])+dy)
        print(r,'->',tgt[r])
save(sys.argv[2],b,tail)
