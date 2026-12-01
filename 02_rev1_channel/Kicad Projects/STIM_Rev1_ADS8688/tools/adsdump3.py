import sys,math,pickle; sys.path.insert(0,'.')
from pcbio import *
T,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
P=[];S=[];V=[]
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0); r=fp_prop(fp,'Reference')
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); X=x0+f(pa[1])*math.cos(t)+f(pa[2])*math.sin(t); Y=y0-f(pa[1])*math.sin(t)+f(pa[2])*math.cos(t); sz=kid(p,'size')
        P.append((r,str(p[1]).strip('"'),nm(p),X,Y,f(sz[1]),f(sz[2]),(f(pa[3]) if len(pa)>3 else 0),str(p[2]),str(p[3]),' '.join(str(q) for q in kid(p,'layers')[1:])))
for x in kids(T,'segment'):
    s=kid(x,'start');e=kid(x,'end'); S.append((str(kid(x,'layer')[1]).strip('"'),nm(x),f(s[1]),f(s[2]),f(e[1]),f(e[2]),f(kid(x,'width')[1])))
for v in kids(T,'via'):
    a=kid(v,'at'); V.append((nm(v),f(a[1]),f(a[2]),f(kid(v,'size')[1])))
pickle.dump((P,S,V),open(sys.argv[2],'wb')); print(len(P),len(S),len(V))
