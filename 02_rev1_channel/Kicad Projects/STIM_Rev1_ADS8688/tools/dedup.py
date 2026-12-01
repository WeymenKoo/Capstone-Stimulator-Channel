"""dedup.py in out : remove a track that lies completely on another track of the same net, layer and width (overlapping duplicate)."""
import sys,math; sys.path.insert(0,'.')
from pcbio import *
T,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
def dps(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
S=[(i,nm(x),str(kid(x,'layer')[1]),(f(kid(x,'start')[1]),f(kid(x,'start')[2])),(f(kid(x,'end')[1]),f(kid(x,'end')[2])),f(kid(x,'width')[1])) for i,x in enumerate(T) if isinstance(x,list) and x and x[0]=='segment']
rm=[]
for i,n,l,a,b,w in S:
    for j,n2,l2,c,d,w2 in S:
        if j!=i and n2==n and l2==l and w2==w and math.dist(c,d)>math.dist(a,b)+1e-6 and dps(a,c,d)<1e-4 and dps(b,c,d)<1e-4: rm.append(i); print('dup',n,l,a,b); break
for i in sorted(rm,reverse=True): del T[i]
save(sys.argv[2],T,tail); print('removed',len(rm))
