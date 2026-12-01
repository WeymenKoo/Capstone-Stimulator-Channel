"""voidchk.py board pro : pump void geometry check (read-only). Uses the real keepout polygons."""
import sys,math,collections,json,re,fnmatch; sys.path.insert(0,'.')
from pcbio import *
from ksx import dump
T,_=load(sys.argv[1]); pro=json.load(open(sys.argv[2])); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
pats=pro['net_settings'].get('netclass_patterns') or []; asg=pro['net_settings'].get('netclass_assignments') or {}
def classes(n): return {p['netclass'] for p in pats if fnmatch.fnmatchcase(n,p['pattern'])}|set(asg.get(n,[]))
FL=lambda n:'PUMP_FLOAT' in classes(n)
sh=lambda n:n.split('/')[-1]
V={}
for z in kids(T,'zone'):
    if kid(z,'keepout') and kid(z,'name') and 'PUMP_VOID' in str(kid(z,'name')[1]):
        V[str(kid(z,'name')[1]).strip('"')[-1]]=[(f(a[1]),f(a[2])) for a in kids(kid(kid(z,'polygon'),'pts'),'xy')]
def inpoly(pt,poly):
    x,y=pt; c=False
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def dedge(pt,poly):
    def dp(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
    return min(dp(pt,poly[i],poly[(i+1)%len(poly)]) for i in range(len(poly)))
p1=V['1']; print('CH1 void polygon:',[(round(x,1),round(y,1)) for x,y in p1])
area=lambda p:abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
print('area mm2',{k:round(area(v)) for k,v in sorted(V.items())},' same shape at 27 mm pitch:',all(all(abs(a[0]-b[0])<.01 and abs(a[1]-b[1]-27*(int(k)-1))<.01 for a,b in zip(V[k],p1)) for k in V))
# ribs: min gap between consecutive voids
for k in '123':
    a,b=V[k],V[str(int(k)+1)]; print(' rib CH%s/CH%d: void y max %.1f -> next y min %.1f'%(k,int(k)+1,max(y for _,y in a),min(y for _,y in b)))
# pads of channel 1
ins=collections.defaultdict(list); outs=collections.defaultdict(list); lv_in=collections.defaultdict(list)
for fp in kids(T,'footprint'):
    sn=kid(fp,'sheetname'); r=fp_prop(fp,'Reference'); a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0)
    for p in kids(fp,'pad'):
        n=nm(p)
        if '/CH1/' not in n and not (sn and '/CH1' in str(sn[1])): continue
        pa=kid(p,'at'); pt=(x0+f(pa[1])*math.cos(t)+f(pa[2])*math.sin(t),y0-f(pa[1])*math.sin(t)+f(pa[2])*math.cos(t)); i=inpoly(pt,p1)
        if FL(n): (ins if i else outs)[sh(n)].append((r+'.'+str(p[1]).strip('"'),round(pt[0],1),round(pt[1],1),round(dedge(pt,p1),1)))
        elif i and n: lv_in[sh(n)].append(r+'.'+str(p[1]).strip('"'))
print('FLOATING-net pads, CH1: inside void / outside void')
for n in sorted(set(ins)|set(outs)): print('  %-12s in %2d  out %2d'%(n,len(ins[n]),len(outs[n])),' OUTSIDE:',[(a,d) for a,x,y,d in outs[n]][:8])
print('NON-floating pads inside the CH1 void (they have no plane under them):')
for n,v in sorted(lv_in.items(),key=lambda kv:-len(kv[1])): print('  %-22s %2d'%(n,len(v)),v[:10])
# tracks
ti=collections.Counter(); to=collections.Counter(); margin=[]
for x in kids(T,'segment'):
    n=nm(x)
    if '/CH1/' not in n or not FL(n): continue
    l=str(kid(x,'layer')[1]).strip('"'); a=tuple(map(f,kid(x,'start')[1:3])); b=tuple(map(f,kid(x,'end')[1:3])); L=math.dist(a,b); k=max(1,int(L/0.2)); c=0
    for i in range(k+1):
        p=(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k)
        if inpoly(p,p1): c+=1; margin.append((dedge(p,p1),sh(n),l))
    ti[(sh(n),l)]+=L*c/(k+1); to[(sh(n),l)]+=L*(1-c/(k+1))
print('FLOATING-net track length CH1 (mm): inside / outside the void')
for k in sorted(set(ti)|set(to)): print('  %-12s %-7s in %5.1f  out %5.1f'%(k[0],k[1],ti[k],to[k]))
margin.sort(); print('track points inside but < 0.5 mm from the void edge (plane edge fringing):',collections.Counter((n,l) for d,n,l in margin if d<0.5))
vi=collections.Counter()
for v in kids(T,'via'):
    if inpoly((f(kid(v,'at')[1]),f(kid(v,'at')[2])),p1): vi[sh(nm(v))]+=1
print('vias inside CH1 void:',dict(vi))
