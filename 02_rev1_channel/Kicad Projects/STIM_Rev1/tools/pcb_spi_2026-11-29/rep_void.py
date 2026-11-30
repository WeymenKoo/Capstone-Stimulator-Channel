"""rep_void.py in out : copy the CH1 inner-layer copper keep-out (In1..In4, pump area) to CH2..CH4 at the 27 mm channel pitch."""
import sys,copy,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q
T,tail=load(sys.argv[1]); f=float
src=[x for x in T if isinstance(x,list) and x and x[0]=='zone' and kid(x,'keepout') and 'In1.Cu' in ' '.join(map(str,(kid(x,'layers') or ['',''])[1:]))]
src=[x for x in src if 150<min(f(p[1]) for p in kids(kid(kid(x,'polygon'),'pts'),'xy')) and max(f(p[2]) for p in kids(kid(kid(x,'polygon'),'pts'),'xy'))<81]
assert len(src)==1; z=src[0]; i=T.index(z)
if not kid(z,'name'): z.insert(3,['name',q('PUMP_VOID_CH1')])
for k in (1,2,3):
    n=copy.deepcopy(z); kid(n,'uuid')[1]=q(str(uuid.uuid4())); kid(n,'name')[1]=q(f'PUMP_VOID_CH{k+1}')
    for p in kids(kid(kid(n,'polygon'),'pts'),'xy'): p[2]=fm(f(p[2])+27*k)
    for fpz in kids(n,'filled_polygon'): n.remove(fpz)
    T.insert(i+k,n)
print([ (p[1],p[2]) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')])
save(sys.argv[2],T,tail)
