"""Two small geometry fixes so the user's channel 1 can be replicated at 27 mm:
 pre  - CH1 PUMP_REF top run on B.Cu dips to y 56.65 between x 160.6 and 165 (it sat 0.1 mm from the next channel's I_SENSE hump)
 post - +HV bus on B.Cu moves from x 208.2 to 208.3 (replicated cap vias at x 206.5 were 0.90 mm from it, rule 1.0)
usage: prefix.py pre|post in out"""
import sys,uuid,math
from pcbio import *
from kb import fm
MODE,SRC,DST=sys.argv[1:4]; T,tail=load(SRC); fl=float
P=lambda s:((fl(kid(s,'start')[1]),fl(kid(s,'start')[2])),(fl(kid(s,'end')[1]),fl(kid(s,'end')[2])))
near=lambda a,b:abs(a[0]-b[0])<1e-3 and abs(a[1]-b[1])<1e-3
if MODE=='pre':
    old=[((155.85,61.4),(162.4,54.85)),((162.4,54.85),(171.4,54.85))]; tmpl=None
    for s in list(kids(T,'segment')):
        if str(kid(s,'net')[1]).strip('"').endswith('/PUMP_REF') and '/CH1/' in str(kid(s,'net')[1]) and str(kid(s,'layer')[1]).strip('"')=='B.Cu':
            a,b=P(s)
            if any((near(a,o[0]) and near(b,o[1])) or (near(a,o[1]) and near(b,o[0])) for o in old): tmpl=s; T.remove(s)
    assert tmpl is not None
    pts=[(155.85,61.4),(160.6,56.65),(165.0,56.65),(166.8,54.85),(171.4,54.85)]
    for a,b in zip(pts,pts[1:]):
        n=[list(z) if isinstance(z,list) else z for z in tmpl]
        kid(n,'start')[1:3]=[fm(a[0]),fm(a[1])]; kid(n,'end')[1:3]=[fm(b[0]),fm(b[1])]; kid(n,'uuid')[1]=q(str(uuid.uuid4())); T.append(n)
    print('CH1 PUMP_REF top run re-shaped:',pts)
else:
    X0,X1=208.2,208.3; n=0
    for s in kids(T,'segment'):
        if str(kid(s,'net')[1]).strip('"')!='+HV' or str(kid(s,'layer')[1]).strip('"')!='B.Cu': continue
        a,b=P(s); diag=abs(abs(a[0]-b[0])-abs(a[1]-b[1]))<1e-3 and abs(a[0]-b[0])>1e-3
        for k,me,ot in(('start',a,b),('end',b,a)):
            if abs(me[0]-X0)<1e-4:
                e=kid(s,k); e[1]=fm(X1)
                if diag: e[2]=fm(me[1]+math.copysign(X1-X0,me[1]-ot[1]))
                n+=1
    v=[x for x in kids(T,'via') if str(kid(x,'net')[1]).strip('"')=='+HV' and abs(fl(kid(x,'at')[1])-X0)<1e-4]
    print('+HV bus: %d track ends moved to x %.1f; +HV vias on the old line: %d'%(n,X1,len(v)))
save(DST,T,tail)
