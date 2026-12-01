"""rep4 = rep3 + monitor nets (V_ELECn_MON, I_MONn) left alone: their In3 runs to the ADC differ per channel. rep3 = rep2 + nets matching DAC_CMD are left alone (their DAC-side routing leaves the channel band). Replicate channel 1 (v2): footprint poses; tracks, vias, zones (guard, teardrops) of channel nets; the shared-net copper inside the channel band (ISO_GND, +-9V, +-12V escapes and their vias); the +-12V inner-layer branches; NORAIL rule areas. Buses (+HV, spines) are left alone."""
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
_s=next(iter(NM['2'])); _q=(lambda t:'"%s"'%t) if _s.startswith('"') else (lambda t:t)
for c in '234': NM[c][_q('/V_ELEC1_MON')]=_q('/V_ELEC%s_MON'%c)          # buffer feedback: U21-U24 are not on the channel sheet
CHNETS={n for n in NM['2'] if NM['2'][n]!=n and not n.startswith('unconnected') and 'DAC_CMD' not in n and '_MON' not in n}          # nets that are different per channel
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
        if isinstance(x,list) and x[0]=='name': x[1]=q(str(x[1]).strip('"').replace('CH1','CH'+c))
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
# 3. shared nets inside the channel band: CH2-4 get exactly what CH1 has
PITCH=DELTA['2'][1]; nm=lambda x:netof(x).strip('"'); fl=float
pads1=[]
for f in ch['1'].values():
    if fp_prop(f,'Reference') in SKIP: continue
    x0,y0=at(f); a=kid(f,'at'); r=math.radians(float(a[3]) if len(a)>3 else 0)
    for p in kids(f,'pad'):
        px,py=at(p); pads1.append((x0+px*math.cos(r)+py*math.sin(r),y0-px*math.sin(r)+py*math.cos(r)))
ys=[p[1] for p in pads1]; xs=[p[0] for p in pads1]; box=(min(xs)-1,min(ys)-1,max(xs)+1,min(ys)-1+PITCH-0.001)
def pts(x):
    if x[0]=='via': return [at(x)]
    if x[0]=='segment': return [(fl(kid(x,'start')[1]),fl(kid(x,'start')[2])),(fl(kid(x,'end')[1]),fl(kid(x,'end')[2]))]
    return [(fl(p[1]),fl(p[2])) for p in kids(kid(kid(x,'polygon'),'pts'),'xy')]
def inb(x,c=None,xmax=None):
    d=DELTA[c] if c else (0,0)
    return all(box[0]+d[0]<=p[0]<=(xmax or box[2])+d[0] and box[1]+d[1]<=p[1]<=box[3]+d[1] for p in pts(x))
lay=lambda x:str(kid(x,'layer')[1]).strip('"') if kid(x,'layer') else ''
is_td=lambda z:kid(z,'attr') is not None and 'teardrop' in str(kid(z,'attr'))
SH={'ISO_GND','+9V','-9V','+12V','-12V','+HV'}   # ISO_ENABLE is a hand-routed bus across channels: left alone
def cand(x): return isinstance(x,list) and x and nm(x) in SH and ((x[0]=='via') or (x[0]=='segment' and lay(x) in('F.Cu','B.Cu')) or (x[0]=='zone' and is_td(x)))
def inner(x):
    return False                     # +-12V inner layers: the user routes spine + branches per channel; not replicated
    if not(isinstance(x,list) and x and x[0]=='segment' and nm(x) in('+12V','-12V') and lay(x) in('In2.Cu','In3.Cu')): return False
    p=pts(x); return not(abs(p[0][0]-p[1][0])<1e-6 and p[0][0]>=226) and min(p[0][0],p[1][0])>185
def cl2(x,c):
    n=copy.deepcopy(x); shift([n],DELTA[c])
    for z in n:
        if isinstance(z,list) and z[0]=='uuid': z[1]=q(str(uuid.uuid4()))
        if isinstance(z,list) and z[0]=='name': z[1]=q(str(z[1]).strip('"').replace('CH1','CH'+c))
    return n
srcS=[x for x in T if cand(x) and inb(x)]; srcI=[x for x in T if inner(x) and inb(x,xmax=236.9)]
srcN=[x for x in kids(T,'zone') if kid(x,'name') and str(kid(x,'name')[1]).strip('"').startswith('NORAIL_CH1')]
rep={}
for c in '234':
    n0=len(T)
    T[:]=[x for x in T if not((cand(x) and inb(x,c)) or (inner(x) and inb(x,c,xmax=236.9)) or (isinstance(x,list) and x and x[0]=='zone' and kid(x,'name') and str(kid(x,'name')[1]).strip('"').startswith('NORAIL_CH'+c)))]
    rep[c]=(n0-len(T),len(srcS)+len(srcI)+len(srcN))
    T.extend(cl2(x,c) for x in srcS+srcI+srcN)
save(DST,T,tail)
print('delta per channel',DELTA); print('channel-specific nets:',len(CHNETS),'band box',[round(v,2) for v in box])
print('footprints moved',dict(moved))
for kind in('segment','via','zone'): print(' ',kind,{c:(stat[(kind,'removed',c)],'->',stat[(kind,'copied',c)]) for c in '234'})
print('shared-net band items (removed -> copied):',rep,' of which inner 12V',len(srcI),'NORAIL',len(srcN))
