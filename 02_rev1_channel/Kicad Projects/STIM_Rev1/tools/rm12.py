"""rm12.py in out : take out the +12V / -12V distribution tracks on the inner layers (In2 / In3) for now (user, non-critical). Vias, F.Cu / B.Cu cell copper and zones stay."""
import sys,collections; sys.path.insert(0,'.')
from pcbio import *
T,tail=load(sys.argv[1]); nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
c=collections.Counter(); out=[]
for x in T:
    if isinstance(x,list) and x and x[0]=='segment' and nm(x) in('+12V','-12V') and str(kid(x,'layer')[1]).strip('"') in('In2.Cu','In3.Cu'): c[nm(x)]+=1; continue
    out.append(x)
save(sys.argv[2],out,tail); print('removed',dict(c))
