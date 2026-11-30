"""Remove what is left of the deleted ISO_ENABLE trunk: vias with no track on one side, and track chains that end in mid-air. usage: prune.py in out"""
import sys,collections
from pcbio import *
from gconn import padgeo
SRC,DST=sys.argv[1:3]; T,tail=load(SRC); fl=float; N='/ISO_ENABLE'; R=lambda x,y:(round(fl(x),3),round(fl(y),3))
net=lambda x:str(kid(x,'net')[1]).strip('"')
pads=[p for f in kids(T,'footprint') for p in padgeo(f) if p['net']==N]
inpad=lambda p:any(abs(p[0]-q_['x'])<=q_['w']/2+0.02 and abs(p[1]-q_['y'])<=q_['h']/2+0.02 for q_ in pads)
rv=rs=0
for it in range(50):
    segs=[s for s in kids(T,'segment') if net(s)==N]; vias=[v for v in kids(T,'via') if net(v)==N]; ch=False
    ends=collections.Counter(); lay=collections.defaultdict(set)
    for s in segs:
        for k in('start','end'): p=R(kid(s,k)[1],kid(s,k)[2]); ends[p]+=1; lay[p].add(str(kid(s,'layer')[1]))
    vp={R(kid(v,'at')[1],kid(v,'at')[2]) for v in vias}
    for v in vias:
        p=R(kid(v,'at')[1],kid(v,'at')[2])
        if len(lay[p])<2 and not inpad(p): T.remove(v); rv+=1; ch=True
    if ch: continue
    for s in segs:
        for k in('start','end'):
            p=R(kid(s,k)[1],kid(s,k)[2])
            if ends[p]==1 and p not in vp and not inpad(p):
                if s in T: T.remove(s); rs+=1; ch=True
    if not ch: break
# teardrops of this net: KiCad rebuilds them
n0=len(T); T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]=='zone' and kid(x,'net') and net(x)==N and kid(x,'attr') is not None and 'teardrop' in str(kid(x,'attr')))]
print('ISO_ENABLE leftovers removed: %d vias, %d segments, %d teardrops'%(rv,rs,n0-len(T))); save(DST,T,tail)
