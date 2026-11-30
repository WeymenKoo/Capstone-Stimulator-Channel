"""Make channels 2-4 exact copies of channel 1 on the PCB: footprint poses, tracks, vias and zones of channel nets, 24 mm per channel."""
import sys,math,copy,uuid,collections
from pcbio import *
from kb import fm
SRC,DST=sys.argv[1],sys.argv[2]; SKIP=set(sys.argv[3:])   # channel-1 refs whose pose and tracks are not copied
T,tail=load(SRC)
ch=collections.defaultdict(dict)
for f in kids(T,'footprint'):
    sn=kid(f,'sheetname')
    if sn and str(sn[1]).startswith('/CH'): ch[str(sn[1])[3]][tuple(str(kid(f,'path')[1]).strip('/').split('/')[-2:])]=f
assert set(ch)==set('1234') and all(set(ch[c])==set(ch['1']) for c in '234')
def at(n): a=kid(n,'at'); return float(a[1]),float(a[2])
anchor=[k for k,f in ch['1'].items() if fp_prop(f,'Reference')=='U110'][0]
DELTA={c:(round(at(ch[c][anchor])[0]-at(ch['1'][anchor])[0],4),round(at(ch[c][anchor])[1]-at(ch['1'][anchor])[1],4)) for c in '234'}
# net map from pad correspondence
NM={c:{} for c in '234'}
for k,f in ch['1'].items():
    for c in '234':
        p1=kids(f,'pad'); pn=kids(ch[c][k],'pad'); assert [str(p[1]) for p in p1]==[str(p[1]) for p in pn],fp_prop(f,'Reference')
        for a,b in zip(p1,pn):
            n1=str(kid(a,'net')[1]) if kid(a,'net') else ''; nn=str(kid(b,'net')[1]) if kid(b,'net') else ''
            if n1: assert NM[c].setdefault(n1,nn)==nn,(n1,nn,NM[c][n1])
CHNETS={n for n in NM['2'] if NM['2'][n]!=n and not n.startswith('unconnected')}          # nets that are different per channel
def nets_of(c): return {NM[c][n] for n in CHNETS} if c!='1' else CHNETS
def netof(x): n=kid(x,'net'); return str(n[1]) if n else ''
# 1. footprints
moved=collections.Counter()
SKPADS=[]
for k,f in ch['1'].items():
    a=kid(f,'at'); x,y=float(a[1]),float(a[2])
    if fp_prop(f,'Reference') in SKIP:
        r=math.radians(float(a[3]) if len(a)>3 else 0)
        for p in kids(f,'pad'):
            px,py=at(p); SKPADS.append((x+px*math.cos(r)+py*math.sin(r),y-px*math.sin(r)+py*math.cos(r),str(kid(p,'net')[1])))
        continue
    for c in '234':
        g=ch[c][k]; b=kid(g,'at'); old=list(b[1:]); b[1:]=[fm(x+DELTA[c][0]),fm(y+DELTA[c][1])]+list(a[3:])
        if [float(v) for v in old]!=[float(v) for v in b[1:]]: moved[c]+=1
        ly=kid(g,'layer'); assert ly[1]==kid(f,'layer')[1]
        for pa,pb in zip(kids(f,'pad'),kids(g,'pad')): kid(pb,'at')[1:]=list(kid(pa,'at')[1:])
        for kind in('property','fp_text'):
            for pa,pb in zip(kids(f,kind),kids(g,kind)):
                if kid(pa,'at') is not None and kid(pb,'at') is not None and (kind!='property' or pa[1]==pb[1]): kid(pb,'at')[1:]=list(kid(pa,'at')[1:])
# 2. channel-net copper: drop the copies, re-copy from channel 1
def shift(node,d):
    for x in node:
        if isinstance(x,list):
            if x and x[0] in('xy','start','end','at','mid','center') and len(x)>=3:
                try: x[1]=fm(float(x[1])+d[0]); x[2]=fm(float(x[2])+d[1])
                except ValueError: pass
            else: shift(x,d)
def clone(node,c):
    n=copy.deepcopy(node); shift([n],DELTA[c]); kid(n,'net')[1]=q(NM[c][netof(node)])
    for x in n:
        if isinstance(x,list) and x[0]=='uuid': x[1]=q(str(uuid.uuid4()))
    return n
stat=collections.Counter(); newitems=[]
for kind in('segment','via','arc','zone'):
    src=[x for x in kids(T,kind) if netof(x) in CHNETS]
    if kind=='segment':
        def onskip(x): return any(math.hypot(float(kid(x,e)[1])-p[0],float(kid(x,e)[2])-p[1])<0.6 and netof(x)==p[2] for e in('start','end') for p in SKPADS)
        stat['skipped']=sum(map(onskip,src)); src=[x for x in src if not onskip(x)]
    for c in '234':
        tgt=nets_of(c); n0=len(T); T[:]=[x for x in T if not(isinstance(x,list) and x and x[0]==kind and netof(x) in tgt)]
        stat[(kind,'removed',c)]=n0-len(T); newitems+=[clone(x,c) for x in src]; stat[(kind,'copied',c)]=len(src)
T.extend(newitems)
# 3. shared nets (ISO_GND, +/-9 V ...): report copper near channel 1 that has no twin in the copies; add it
def key(x,d=(0,0)):
    if x[0]=='via': return ('via',round(at(x)[0]+d[0],3),round(at(x)[1]+d[1],3),netof(x))
    s,e=kid(x,'start'),kid(x,'end'); p=sorted([(round(float(s[1])+d[0],3),round(float(s[2])+d[1],3)),(round(float(e[1])+d[0],3),round(float(e[2])+d[1],3))]); return ('seg',p[0],p[1],kid(x,'layer')[1],netof(x))
shared=[x for k_ in('segment','via') for x in kids(T,k_) if netof(x) not in CHNETS and not any(netof(x) in nets_of(c) for c in '234')]
have={key(x) for x in shared}
pads1=[]
for f in ch['1'].values():
    x0,y0=at(f); a=kid(f,'at'); r=math.radians(float(a[3]) if len(a)>3 else 0)
    for p in kids(f,'pad'):
        px,py=at(p); pads1.append((x0+px*math.cos(r)+py*math.sin(r),y0-px*math.sin(r)+py*math.cos(r)))
ys=[p[1] for p in pads1]; xs=[p[0] for p in pads1]; box=(min(xs)-1,min(ys)-1,max(xs)+1,min(ys)+24-0.01)     # one 24 mm band starting at channel 1's first pad
def inbox(x):
    pts=[at(x)] if x[0]=='via' else [(float(kid(x,'start')[1]),float(kid(x,'start')[2])),(float(kid(x,'end')[1]),float(kid(x,'end')[2]))]
    return all(box[0]<=p[0]<=box[2] and box[1]<=p[1]<=box[3] for p in pts)
add=[]; miss=collections.Counter()
for x in shared:
    if not inbox(x): continue
    for c in '234':
        if key(x,DELTA[c]) not in have:
            miss[c]+=1; n=copy.deepcopy(x); shift([n],DELTA[c])
            for z in n:
                if isinstance(z,list) and z[0]=='uuid': z[1]=q(str(uuid.uuid4()))
            add.append(n)
T.extend(add)
save(DST,T,tail)
print('delta per channel',DELTA); print('channel-specific nets:',len(CHNETS))
print('footprints moved',dict(moved),'skipped',sorted(SKIP),'segments on skipped pads not copied:',stat['skipped'],[(round(p[0],2),round(p[1],2),p[2]) for p in SKPADS])
for kind in('segment','via','zone'): print(' ',kind,{c:(stat[(kind,'removed',c)],'->',stat[(kind,'copied',c)]) for c in '234'})
print('shared-net tracks/vias in channel 1 band without a twin (added):',dict(miss))
