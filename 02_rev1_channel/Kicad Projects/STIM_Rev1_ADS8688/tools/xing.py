"""xing.py board [layers...] : own geometry check, different-net track pairs on one layer closer than gap (default: touching)."""
import sys,math,collections,re; sys.path.insert(0,'.')
from pcbio import *
T,_=load(sys.argv[1]); f=float; LY=sys.argv[2:] or ['B.Cu','In3.Cu']
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
def d_ss(a,b,c,d):
    def dp(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy
        t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
    def ccw(p,q,r): return (r[1]-p[1])*(q[0]-p[0])-(q[1]-p[1])*(r[0]-p[0])
    if ccw(a,b,c)*ccw(a,b,d)<0 and ccw(c,d,a)*ccw(c,d,b)<0: return 0.0
    return min(dp(a,c,d),dp(b,c,d),dp(c,a,b),dp(d,a,b))
S=collections.defaultdict(list)
for x in kids(T,'segment'):
    l=str(kid(x,'layer')[1]).strip('"')
    if l in LY: S[l].append((nm(x),tuple(map(f,kid(x,'start')[1:3])),tuple(map(f,kid(x,'end')[1:3])),f(kid(x,'width')[1])))
short=lambda n:re.sub(r'(I_MON|V_ELEC)\d','\\1n',re.sub(r'/CH\d/.*/','CHx/',n))
for l,G in S.items():
    R=collections.defaultdict(list)
    for i in range(len(G)):
        for j in range(i+1,len(G)):
            a,b=G[i],G[j]
            if a[0]==b[0]: continue
            if max(a[1][0],a[2][0])+1<min(b[1][0],b[2][0]) or max(b[1][0],b[2][0])+1<min(a[1][0],a[2][0]) or max(a[1][1],a[2][1])+1<min(b[1][1],b[2][1]) or max(b[1][1],b[2][1])+1<min(a[1][1],a[2][1]): continue
            g=d_ss(a[1],a[2],b[1],b[2])-(a[3]+b[3])/2
            if g<0: R[tuple(sorted((short(a[0]),short(b[0]))))].append((round((a[1][0]+a[2][0])/2),round((a[1][1]+a[2][1])/2)))
    print(l,'touching pairs:',sum(len(v) for v in R.values()))
    for k,v in sorted(R.items(),key=lambda kv:-len(kv[1])): print('  ',len(v),k,v[:12])
