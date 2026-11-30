"""pre_pref.py in out : CH1 PUMP_REF (B.Cu) takes the shape the user drew for CH2 (y - 27) so that replication keeps the -HV via clearance in CH2-4."""
import sys,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse
T,tail=load(sys.argv[1]); f=float; N='/CH1/Howland Current Pump/PUMP_REF'
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
def find(a,b):
    for x in T:
        if isinstance(x,list) and x and x[0]=='segment' and nm(x)==N and 'B.Cu' in str(kid(x,'layer')[1]):
            s=tuple(map(f,kid(x,'start')[1:3])); e=tuple(map(f,kid(x,'end')[1:3]))
            if (math.dist(s,a)<.02 and math.dist(e,b)<.02) or (math.dist(s,b)<.02 and math.dist(e,a)<.02): return x
    raise SystemExit(f'not found {a} {b}')
old=[(155.85,61.4),(160.6,56.65),(165.0,56.65),(166.8,54.85),(171.4,54.85)]
i=None
for a,b in zip(old,old[1:]): x=find(a,b); i=T.index(x); T.remove(x)
new=[(155.85,61.4),(160.0,57.25),(167.7,57.25),(170.1,54.85),(171.4,54.85)]
for a,b in zip(new,new[1:]): T.insert(i,parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width 0.3) (layer "B.Cu") (net "{N}") (uuid "{uuid.uuid4()}"))'))
save(sys.argv[2],T,tail); print('CH1 PUMP_REF reshaped')
