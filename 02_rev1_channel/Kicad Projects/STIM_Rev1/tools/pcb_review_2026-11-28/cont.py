"""Track continuity repair. Per net and layer: a track end that lands on the body of another track is moved onto that
track's centreline and the host is split there (junction = shared vertex); an end inside a pad / via whose line passes
through the centre is moved to the centre; collinear same-width segments meeting at a plain vertex are merged; duplicates
and zero-length segments are removed. Angles never change. usage: cont.py in out [audit]"""
import sys,math,uuid,collections
from pcbio import *
from kb import fm
from gconn import padgeo
SRC,DST=sys.argv[1:3]; T,tail=load(SRC); fl=float; EPS=1e-4
R=lambda p:(round(p[0],4),round(p[1],4))
pads=[p for f in kids(T,'footprint') for p in padgeo(f)]
def anchors(net,layer):
    A=[]
    for p in pads:
        if p['net']==net and (p['kind'] in('thru_hole',) or layer in p['layers'] or '*.Cu' in p['layers']): A.append((R((p['x'],p['y'])),p['w']/2,p['h']/2))
    for v in kids(T,'via'):
        if str(kid(v,'net')[1]).strip('"')==net: r=fl(kid(v,'size')[1])/2; A.append((R((fl(kid(v,'at')[1]),fl(kid(v,'at')[2]))),r,r))
    return A
class S:
    __slots__=('a','b','w','node')
    def __init__(s,a,b,w,node): s.a,s.b,s.w,s.node=a,b,w,node
def dline(p,a,b):          # distance point - infinite line, and parameter t along a->b
    dx,dy=b[0]-a[0],b[1]-a[1]; L2=dx*dx+dy*dy
    if L2<1e-12: return math.hypot(p[0]-a[0],p[1]-a[1]),0.0
    t=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L2; return abs((p[0]-a[0])*dy-(p[1]-a[1])*dx)/math.sqrt(L2),t
def isect(a,b,c,d):
    x1,y1,x2,y2,x3,y3,x4,y4=*a,*b,*c,*d; den=(x1-x2)*(y3-y4)-(y1-y2)*(x3-x4)
    if abs(den)<1e-9: return None
    px=((x1*y2-y1*x2)*(x3-x4)-(x1-x2)*(x3*y4-y3*x4))/den; py=((x1*y2-y1*x2)*(y3-y4)-(y1-y2)*(x3*y4-y3*x4))/den; return (px,py)
groups=collections.defaultdict(list)
for sg in kids(T,'segment'):
    groups[(str(kid(sg,'net')[1]).strip('"'),str(kid(sg,'layer')[1]).strip('"'))].append(S(R((fl(kid(sg,'start')[1]),fl(kid(sg,'start')[2]))),R((fl(kid(sg,'end')[1]),fl(kid(sg,'end')[2]))),fl(kid(sg,'width')[1]),sg))
stat=collections.Counter(); left=collections.Counter(); dead=[]; new=[]
def audit(G,A):
    ends=collections.Counter(p for s in G for p in(s.a,s.b)); ac={a for a,_,_ in A}
    return [p for p,c in ends.items() if c==1 and p not in ac]
for (net,layer),G in groups.items():
    A=anchors(net,layer); ac={a for a,_,_ in A}
    for rnd in range(4):
        ends=collections.Counter(p for s in G for p in(s.a,s.b)); changed=False
        for s in list(G):
            for which in('a','b'):
                E=getattr(s,which); O=s.b if which=='a' else s.a
                if ends[E]>1 or E in ac or math.hypot(E[0]-O[0],E[1]-O[1])<EPS: continue
                done=False
                # (1) pad / via centre on this track's line
                for c,hw,hh in A:
                    if abs(E[0]-c[0])<=hw+0.05 and abs(E[1]-c[1])<=hh+0.05:
                        d,t=dline(c,O,E)
                        if d<0.006 and t>0: setattr(s,which,c); stat['end -> pad/via centre']+=1; done=changed=True; break
                if done: continue
                # (2) lands on another track: existing vertex first, else split the host at the crossing point
                for t_ in G:
                    if t_ is s: continue
                    for V in(t_.a,t_.b):
                        if math.hypot(V[0]-E[0],V[1]-E[1])<=max(s.w,t_.w)/2+0.02 and dline(V,O,E)[0]<0.006: setattr(s,which,V); stat['end -> existing vertex']+=1; done=changed=True; break
                    if done: break
                if done: continue
                for t_ in list(G):
                    if t_ is s: continue
                    d,t=dline(E,t_.a,t_.b); L=math.hypot(t_.b[0]-t_.a[0],t_.b[1]-t_.a[1])
                    if d<=t_.w/2+0.02 and 0<t*L<L:
                        X=isect(O,E,t_.a,t_.b)
                        if X is None or math.hypot(X[0]-E[0],X[1]-E[1])>t_.w/2+s.w/2+0.05: continue
                        X=R(X)
                        if min(math.hypot(X[0]-t_.a[0],X[1]-t_.a[1]),math.hypot(X[0]-t_.b[0],X[1]-t_.b[1]))<0.01: continue
                        n2=[list(z) if isinstance(z,list) else z for z in t_.node]
                        for z in n2:
                            if isinstance(z,list) and z[0]=='uuid': z[1]=q(str(uuid.uuid4()))
                        s2=S(X,t_.b,t_.w,n2); t_.b=X; G.append(s2); new.append(s2); setattr(s,which,X); stat['T junction -> split host']+=1; done=changed=True; break
        if not changed: break
    # merge collinear plain vertices; drop duplicates / zero length
    for rnd in range(6):
        merged=False; inc=collections.defaultdict(list)
        for s in G:
            if s.node is None: continue
            inc[s.a].append(s); inc[s.b].append(s)
        for V,L in inc.items():
            L=[s for s in L if s.node is not None]
            if len(L)!=2 or V in ac or L[0] is L[1] or abs(L[0].w-L[1].w)>1e-6: continue
            s1,s2=L; o1=s1.b if s1.a==V else s1.a; o2=s2.b if s2.a==V else s2.a
            if o1==o2: continue
            d,t=dline(V,o1,o2)
            if d<0.001 and 0<t<1: s1.a,s1.b=o1,o2; s2.node=None; dead.append(s2); stat['collinear merged']+=1; merged=True
        G[:]=[s for s in G if s.node is not None]
        if not merged: break
    seen=set()
    for s in G:
        k=frozenset((s.a,s.b))
        if s.a==s.b or k in seen: s.node=None; dead.append(s); stat['zero-length / duplicate removed']+=1
        seen.add(k)
    G[:]=[s for s in G if s.node is not None]
    for p in audit(G,A): left[net.split('/')[-1]]+=1
deadn={id(s) for s in dead}
dn=[s for s in dead]
rm={id(x) for x in []}
keepnodes=[]
alive={id(s.node) for G in groups.values() for s in G}
orig={id(sg) for sg in kids(T,'segment')}
T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]=='segment' and id(x) in orig and id(x) not in alive)]
for G in groups.values():
    for s in G:
        kid(s.node,'start')[1:3]=[fm(s.a[0]),fm(s.a[1])]; kid(s.node,'end')[1:3]=[fm(s.b[0]),fm(s.b[1])]
        if id(s.node) not in orig: T.append(s.node)
save(DST,T,tail)
print('segments',sum(len(G) for G in groups.values())); print(dict(stat)); print('ends still not on a vertex / pad / via centre:',sum(left.values()),left.most_common(25))
