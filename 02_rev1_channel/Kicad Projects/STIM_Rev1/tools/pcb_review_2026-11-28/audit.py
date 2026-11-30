import sys,collections,math
from pcbio import *
from gconn import padgeo
def audit(path,verbose=0):
    T,_=load(path); fl=float; R3=lambda x,y:(round(fl(x),4),round(fl(y),4))
    pads=[p for f in kids(T,'footprint') for p in padgeo(f)]
    A=collections.defaultdict(list)
    for p in pads: A[p['net']].append(((round(p['x'],4),round(p['y'],4)),p['w']/2,p['h']/2,p['ref']+'.'+p['pad']))
    for v in kids(T,'via'): r=fl(kid(v,'size')[1])/2; A[str(kid(v,'net')[1]).strip('"')].append((R3(kid(v,'at')[1],kid(v,'at')[2]),r,r,'via'))
    S=collections.defaultdict(list)
    for s in kids(T,'segment'): S[(str(kid(s,'net')[1]).strip('"'),str(kid(s,'layer')[1]).strip('"'))].append((R3(kid(s,'start')[1],kid(s,'start')[2]),R3(kid(s,'end')[1],kid(s,'end')[2])))
    out=collections.Counter(); ex=collections.defaultdict(list); off=0
    for (n,L),segs in S.items():
        ends=collections.Counter(p for s in segs for p in s); ac={a[0] for a in A[n]}
        for a,b in segs:
            d=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%45
            if min(d,45-d)>0.3: off+=1
        for p,c in ends.items():
            if c>1 or p in ac: continue
            hit=[a for a in A[n] if abs(p[0]-a[0][0])<=a[1]+0.02 and abs(p[1]-a[0][1])<=a[2]+0.02]
            k='in pad/via, off centre' if hit else 'dangling / mid-track'
            out[k]+=1; ex[k].append((n.split('/')[-1],L,p,hit[0][3] if hit else '', (round(p[0]-hit[0][0][0],3),round(p[1]-hit[0][0][1],3)) if hit else ''))
    print(path.split('/')[-1],'segments',sum(len(v) for v in S.values()),'off-angle',off,dict(out))
    if verbose:
        for k,v in ex.items():
            print(k); [print('   ',e) for e in sorted(v)[:verbose]]
    return out
if __name__=='__main__': audit(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 0)
