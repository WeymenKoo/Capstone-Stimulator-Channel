"""stitch.py : candidate return ("transfer") vias, stitching vias and ground test point sites for STIM_Rev1.
Method (all distances in mm, raster 0.05 mm):
 1. Rasterise every copper object that is not ground, per layer, in two classes (other nets: PULL = 0.5 mm, the user's pull-back; HV: 1.2 mm outer = rule + 20 % margin, PULL inner),
    plus pads of any net, the isolation barrier, mounting-hole keepouts and the board edge.
 2. Euclidean distance transform per layer and class -> B(x,y) = min over the six layers of (distance - required clearance).
    A through via of radius r is DRC-legal where B - r >= margin. B is the "worst layer" clearance, so a local maximum of B
    is a point that is equidistant from its nearest foreign copper across all layers.
 3. The via must land inside its own ground plane on In1 and In4 (not in a pump void, not in the barrier).
 4. Order: ground test points (1.7 mm pads = large vias) -> transfer vias (one within DT of every signal via that changes
    reference plane; greedy set cover, most demands per via first, then the most centred point) -> stitching vias
    (farthest-point fill until no legal point of the plane is further than DS from a ground via).
 5. Inside the channel band (x >= 141.75, y 53.5..161.5) everything is solved on the four channels folded on top of each
    other (27 mm pitch), so a site is legal in all four and the result is identical per channel."""
import pickle,math,json,sys,time,collections
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
t0=time.time(); G=pickle.load(open('geo.pkl','rb'))
RES=0.05; X0,Y0=72.0,52.0; W=int(round(165/RES))+1; H=int(round(138/RES))+1
LAY=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']; OUTER={'F.Cu','B.Cu'}; REF={'F.Cu':'In1','In2.Cu':'In1','In3.Cu':'In4','B.Cu':'In4'}
HVC={'HV_POS','HV_NEG','HV_OUT','HV_FLT_P','HV_FLT_N','HV_ELEC'}; GROUND={'GND','ISO_GND'}
PWRC={'AUX12','BUF9','LOGIC5'}; PWRN={'VBAT','+3V3_FPGA','+3V3','+5V'}
RV,RTP=0.30,0.85; MARG=0.10; PULL=float(sys.argv[3]) if len(sys.argv)>3 else 0.5; EDGE=float(sys.argv[4]) if len(sys.argv)>4 else 1.0   # user: >= 0.5 mm to any other copper, vias pulled back from the edge
DT=float(sys.argv[1]) if len(sys.argv)>1 else 2.0; DS=float(sys.argv[2]) if len(sys.argv)>2 else 6.0; SP=1.0
cls=G['cls']; C=lambda n:set(cls.get(n,[])); isHV=lambda n:bool(C(n)&HVC)
PX=lambda x,y:((x-X0)/RES,(y-Y0)/RES); IJ=lambda x,y:(int(round((y-Y0)/RES)),int(round((x-X0)/RES)))
img={(l,c):Image.new('L',(W,H),0) for l in LAY for c in('lv','hv')}; drw={k:ImageDraw.Draw(v) for k,v in img.items()}
def circ(d,x,y,r): cx,cy=PX(x,y); rr=r/RES; d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=255)
def cap(d,x1,y1,x2,y2,w): d.line([PX(x1,y1),PX(x2,y2)],fill=255,width=max(1,int(math.ceil(w/RES)))); circ(d,x1,y1,w/2); circ(d,x2,y2,w/2)
def poly(d,pts):
    if len(pts)>=3: d.polygon([PX(x,y) for x,y in pts],fill=255)
K=lambda l,n:(l,'hv' if isHV(n) else 'lv')
gpts=[]                                                    # existing ground connections between the planes
for n,l,x1,y1,x2,y2,w in G['seg']:
    if n not in GROUND and l in LAY: cap(drw[K(l,n)],x1,y1,x2,y2,w)
for n,x,y,s,dr in G['via']:
    if n in GROUND: gpts.append((x,y))
    else:
        for l in LAY: circ(drw[K(l,n)],x,y,s/2)
def padlayers(kind,lay):
    if kind in('thru_hole','np_thru_hole'): return LAY
    out=[]
    for v in lay:
        if v=='*.Cu': return LAY
        if v=='F&B.Cu': out+=['F.Cu','B.Cu']
        elif v in LAY: out.append(v)
    return out
inboard=lambda x,y:X0<x<X0+165 and Y0<y<Y0+138
for ref,num,n,kind,shape,x,y,w,h,ang,drill,lay in G['pad']:
    if not inboard(x,y): continue
    if kind=='thru_hole' and n in GROUND: gpts.append((x,y))
    for l in padlayers(kind,lay):
        d=drw[K(l,n)]
        if shape=='circle' or abs(w-h)<1e-6 and shape in('oval',): circ(d,x,y,max(w,h)/2)
        else:
            t=math.radians(ang); poly(d,[(x+px*math.cos(t)+py*math.sin(t),y-px*math.sin(t)+py*math.cos(t)) for px,py in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))])
plane={l:Image.new('L',(W,H),0) for l in('In1.Cu','In4.Cu')}; pdr={l:ImageDraw.Draw(v) for l,v in plane.items()}
soft=Image.new('L',(W,H),0); sdr=ImageDraw.Draw(soft)
for n,name,l,td,pts in G['fill']:
    if l in OUTER:
        if n not in GROUND: poly(drw[K(l,n)],pts)
    elif n in GROUND and l in plane: poly(pdr[l],pts)
    elif n not in GROUND: poly(sdr,pts)
VOID=[]; BAR=None
for name,lay,ko,pts in G['keep']:
    if ko.get('vias')=='not_allowed':
        BAR=pts
        for l in LAY: poly(drw[(l,'lv')],pts)
    if 'PUMP_VOID' in name: VOID.append(pts)
for ref,pts in G['fpkeep']:
    for l in LAY: poly(drw[(l,'lv')],pts)
ins=Image.new('L',(W,H),0); ImageDraw.Draw(ins).rounded_rectangle([0,0,W-1,H-1],radius=4/RES,fill=255)
crt=Image.new('L',(W,H),0); cdr=ImageDraw.Draw(crt)
for ref,side,pts in G['crt']:
    if any(inboard(x,y) for x,y in pts): poly(cdr,pts)                 # parts that overhang the edge (banana jacks) count too
edt=lambda m:ndi.distance_transform_edt(m).astype(np.float32)*RES
insm=np.asarray(ins)>0; insm=insm.copy(); insm[0,:]=insm[-1,:]=False; insm[:,0]=insm[:,-1]=False      # the array border is the board edge
B=edt(insm)-EDGE; hvF=None; cop={}
for l in LAY:
    for c in('lv','hv'):
        m=np.asarray(img[(l,c)])>0; cop[(l,c)]=m; d=edt(~m)
        if l=='F.Cu' and c=='hv': hvF=d.copy()
        B=np.minimum(B,d-(PULL if c=='lv' else (1.2 if l in OUTER else max(0.3,PULL))))        # outer HV: 1.0 mm rule + the 20 % margin rule
PL=np.minimum(edt(np.asarray(plane['In1.Cu'])>0),edt(np.asarray(plane['In4.Cu'])>0))       # depth inside both planes
CR=ndi.distance_transform_cdt(~(np.asarray(crt)>0),metric='chessboard').astype(np.float32)*RES
print('fields ready',round(time.time()-t0,1),'s; legal for a 0.6 mm via: %.1f %% of the board'%(100*np.mean((B-RV>=MARG)&(PL>=RV+0.25))))
yy,xx=np.mgrid[0:H,0:W]
def disc_slices(i,j,r):
    k=int(math.ceil(r/RES)); a,b,c,d=max(0,i-k),min(H,i+k+1),max(0,j-k),min(W,j+k+1); return (slice(a,b),slice(c,d)),np.hypot(yy[a:b,c:d]-i,xx[a:b,c:d]-j)*RES
gm=np.ones((H,W),bool)
for x,y in gpts:
    if inboard(x,y): gm[IJ(x,y)]=False
DN=edt(gm)                                                 # distance to the nearest existing ground via / ground THT pad
BLK=np.zeros((H,W),bool)                                   # around placed test points
def place(x,y,blk=0.0):
    i,j=IJ(x,y); sl,d=disc_slices(i,j,14.0); DN[sl]=np.minimum(DN[sl],d)
    if blk: sl,d=disc_slices(i,j,blk); BLK[sl]|=d<=blk
# ---- periodic channel window
r0=int(round((53.5-Y0)/RES)); PITCH=int(round(27/RES)); c0=int(round((141.75-X0)/RES)); c1=int(round((226.4-X0)/RES))
def fold(a,op): s=[a[r0+PITCH*k:r0+PITCH*(k+1),c0:c1] for k in range(4)]; return op.reduce(s)
inP=lambda x,y:141.75<=x<=226.4 and 53.5<=y<161.5
class Dom:
    def __init__(s,per): s.per=per
    def fields(s):
        if s.per: return fold(B,np.minimum),fold(PL,np.minimum),fold(DN,np.minimum),fold(DN,np.maximum),fold(BLK,np.logical_or),fold(CR,np.minimum),fold(hvF,np.minimum)
        return B,PL,DN,DN,BLK,CR,hvF
    def to_xy(s,i,j): return (X0+(j+c0)*RES,Y0+(i+r0)*RES) if s.per else (X0+j*RES,Y0+i*RES)
    def to_ij(s,x,y):
        if s.per: yb=53.5+((y-53.5)%27.0); return int(round((yb-53.5)/RES)),int(round((x-141.75)/RES))
        return IJ(x,y)
    def reps(s,x,y): return [(x,y+27*k) for k in range(4)] if s.per else [(x,y)]
    def mask(s,shape):
        if s.per or s.per is None: return np.ones(shape,bool)
        m=np.ones(shape,bool); m[r0:r0+4*PITCH,c0:c1]=False; return m
def local(shape,i,j,r):
    k=int(math.ceil(r/RES)); a,b,c,d=max(0,i-k),min(shape[0],i+k+1),max(0,j-k),min(shape[1],j+k+1)
    return (slice(a,b),slice(c,d)),np.hypot(np.arange(a,b)[:,None]-i,np.arange(c,d)[None,:]-j)*RES
OUT={'tp':{},'transfer':[],'stitch':[],'unmet':[]}
# ---- 1. ground test points
tps=G['tp']; parked={r:v for r,v in tps.items() if v[2] in GROUND and not inboard(v[0],v[1]) and v[4]=='thru_hole'}
peers=collections.defaultdict(list)
for r,(x,y,n,sh,kind) in tps.items():
    if inboard(x,y) and n not in GROUND: peers[sh].append((x,y,r))
print('parked ground test points:',sorted(parked)); 
def tp_legal(dom):
    Bf,PLf,DNn,DNx,BLf,CRf,HVf=dom.fields(); F=(Bf-RTP>=MARG)&(PLf>=RTP+0.25)&(CRf>=1.85)&(DNn>=1.2)&~BLf&dom.mask(Bf.shape)
    F&=((np.arange(F.shape[0])[:,None]+(r0 if dom.per else 0))%5==0)&((np.arange(F.shape[1])[None,:]+(c0 if dom.per else 0))%5==0)      # 0.25 mm grid
    ii,jj=np.nonzero(F); xs=X0+(jj+(c0 if dom.per else 0))*RES; ys=Y0+(ii+(r0 if dom.per else 0))*RES; return xs,ys,Bf[ii,jj]-RTP
gtp=[(x,y) for r,(x,y,n,sh,kind) in tps.items() if n in GROUND and inboard(x,y)]          # ground test points already on the board
sig=np.array([(x,y) for r,(x,y,n,sh,kind) in tps.items() if n not in GROUND and inboard(x,y) and x>99.1])
print('  ground test points on the board now:',sorted(r for r,v in tps.items() if v[2] in GROUND and inboard(v[0],v[1])),'| signal test points on the isolated side:',len(sig))
def d0(): g=np.array(gtp); return np.min(np.hypot(sig[:,None,0]-g[None,:,0],sig[:,None,1]-g[None,:,1]),axis=1)
def best_site(dom):
    """the legal site that most reduces the worst signal-test-point to ground-test-point distance (ties: the mean, then the most clearance)"""
    xs,ys,sl=tp_legal(dom)
    if not len(xs): return None
    base=d0(); best=None
    for k0 in range(0,len(xs),4000):
        X=xs[k0:k0+4000]; Y=ys[k0:k0+4000]; dd=np.full((len(X),len(sig)),1e9,np.float32)
        for k in (range(4) if dom.per else range(1)): dd=np.minimum(dd,np.hypot(sig[None,:,0]-X[:,None],sig[None,:,1]-(Y[:,None]+27*k)))
        dd=np.minimum(dd,base[None,:]); cost=dd.max(axis=1)+0.05*dd.mean(axis=1)-0.01*np.minimum(sl[k0:k0+4000],1.0); k=int(np.argmin(cost))
        if best is None or cost[k]<best[0]: best=(float(cost[k]),float(X[k]),float(Y[k]),float(dd[k].max()))
    return best
chan=collections.defaultdict(list); other=[]
for r,v in parked.items():
    if v[3].startswith('/CH'): chan[v[3].split('/',2)[2]].append(r)
    else: other.append(r)
def cen(pts): return (sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts))
print('  worst signal-test-point to ground-test-point distance before: %.0f mm'%d0().max())
left=dict(chan)
while left:                                                # channel sites: same position in every channel
    res=best_site(Dom(True))
    if not res: print('  no channel site'); break
    _,x,y,w=res
    sub=min(left,key=lambda k:math.hypot(*(np.array(cen(peers.get('/CH1/'+k,[(x,y)])))-np.array((x,y))))); refs=left.pop(sub)
    for r in sorted(refs):
        k=int(tps[r][3][3])-1; OUT['tp'][r]=(round(x,3),round(y+27*k,3)); place(x,y+27*k,1.7); gtp.append((x,y+27*k))
    print('  %s -> (%.2f, %.2f)+27k; worst distance now %.0f mm'%(sorted(refs),x,y,w))
for r in sorted(other):
    res=best_site(Dom(None))
    if not res: print('  no site for',r); continue
    _,x,y,w=res; OUT['tp'][r]=(round(x,3),round(y,3)); place(x,y,1.7); gtp.append((x,y)); print('  %s -> (%.2f, %.2f); worst distance now %.0f mm'%(r,x,y,w))
# ---- 2. transfer vias
ends=collections.defaultdict(set)
for n,l,x1,y1,x2,y2,w in G['seg']:
    ends[(n,round(x1,2),round(y1,2))].add(l); ends[(n,round(x2,2),round(y2,2))].add(l)
def cat(n):
    c=C(n)
    if c&HVC or 'PUMP_FLOAT' in c: return None
    if c&PWRC or n in PWRN: return 'pwr'
    return 'sig'
dem=[]
for n,x,y,s,dr in G['via']:
    if n in GROUND or not n: continue
    ct=cat(n)
    if not ct: continue
    ls=set(ends.get((n,round(x,2),round(y,2)),()))
    for ref,num,pn,kind,shape,px_,py_,w,h,ang,drill,lay in G['pad']:
        if pn==n and kind=='smd' and abs(px_-x)<=max(w,h)/2 and abs(py_-y)<=max(w,h)/2: ls|=set(padlayers(kind,lay))
    if len({REF[l] for l in ls if l in REF})<2: continue
    i,j=IJ(x,y); sl,d=disc_slices(i,j,3.0)
    if not (PL[sl]>=0.3).any(): continue                  # no ground plane nearby (pump void)
    dem.append({'net':n,'x':x,'y':y,'cat':ct,'have':float(DN[i,j])})
print('layer-changing vias that swap reference plane: %d signal, %d power'%(sum(d['cat']=='sig' for d in dem),sum(d['cat']=='pwr' for d in dem)))
print('  already within %.1f mm of a ground via: %d signal, %d power'%(DT,sum(d['cat']=='sig' and d['have']<=DT for d in dem),sum(d['cat']=='pwr' and d['have']<=DT for d in dem)))
def cover(dom,todo,dt,tag):
    while True:
        Bf,PLf,DNn,DNx,BLf,CRf,HVf=dom.fields(); F=(Bf-RV>=MARG)&(PLf>=RV+0.25)&(DNn>=SP)&~BLf&dom.mask(Bf.shape)
        live=[d for d in todo if DN[IJ(d['x'],d['y'])]>dt]
        if not live: return
        Kc=np.zeros(Bf.shape,np.float32); Cn=np.zeros(Bf.shape,np.float32); seen=set()
        for d in live:
            i,j=dom.to_ij(d['x'],d['y'])
            if (i,j) in seen: continue
            seen.add((i,j)); sl,dd=local(Bf.shape,i,j,dt); Kc[sl]+=(dd<=dt); Cn[sl]+=np.maximum(0,1-dd/dt)
        sc=np.where(F&(Kc>0),10*Kc+2*Cn+3*np.minimum(Bf-RV,0.6)/0.6,-1)
        k=int(np.argmax(sc))
        if sc.flat[k]<0:
            for d in live: d['unmet_'+tag]=True
            return
        i,j=np.unravel_index(k,sc.shape); x,y=dom.to_xy(i,j)
        for rx,ry in dom.reps(x,y):
            place(rx,ry); OUT['transfer'].append({'x':round(rx,3),'y':round(ry,3),'slack':round(float(B[IJ(rx,ry)]-RV),2),'tier':tag,'side':'GND' if rx<95 else 'ISO_GND'})
        for d in live:
            if d.get('unmet_'+tag): pass
for tier in('sig','pwr'):
    for dt,tag in((DT,tier),(3.0,tier+'-far')):
        cover(Dom(True),[d for d in dem if d['cat']==tier and inP(d['x'],d['y'])],dt,tag)
        cover(Dom(False),[d for d in dem if d['cat']==tier and not inP(d['x'],d['y'])],dt,tag)
        cover(Dom(None),[d for d in dem if d['cat']==tier],dt,tag)
for d in dem:
    d['now']=float(DN[IJ(d['x'],d['y'])])
    if d['now']>3.0: OUT['unmet'].append({'net':d['net'],'x':d['x'],'y':d['y'],'cat':d['cat'],'nearest':round(d['now'],1)})
print('transfer vias proposed:',len(OUT['transfer']),collections.Counter(t['tier'] for t in OUT['transfer']),'| still > 3 mm from a ground via:',collections.Counter(u['cat'] for u in OUT['unmet']))
# ---- 3. stitching
def stitch(dom,ds):
    n=0
    while n<400:
        Bf,PLf,DNn,DNx,BLf,CRf,HVf=dom.fields(); F=(Bf-RV>=MARG)&(PLf>=RV+0.25)&(DNn>=SP)&~BLf&dom.mask(Bf.shape)
        sc=np.where(F,DNx+0.3*np.minimum(Bf-RV,1.0),-1); k=int(np.argmax(sc)); i,j=np.unravel_index(k,sc.shape)
        if DNx[i,j]<ds: return n
        x,y=dom.to_xy(i,j)
        for rx,ry in dom.reps(x,y):
            place(rx,ry); OUT['stitch'].append({'x':round(rx,3),'y':round(ry,3),'slack':round(float(B[IJ(rx,ry)]-RV),2),'side':'GND' if rx<95 else 'ISO_GND'})
        n+=1
    return n
om=PL>=0.55
print('plane coverage before stitching: median %.1f, 95 %% %.1f, worst %.1f mm to the nearest ground via'%tuple(np.percentile(DN[om],[50,95,100])))
a=stitch(Dom(True),DS); b=stitch(Dom(False),DS)
print('stitching vias proposed: %d (%d channel sites x 4, %d elsewhere)'%(len(OUT['stitch']),a,b))
print('plane coverage after: median %.1f, 95 %% %.1f, worst %.1f mm'%tuple(np.percentile(DN[om],[50,95,100])))
ribm=np.zeros((H,W),bool)
for k in range(3): ribm[int((79.5+27*k-Y0)/RES):int((85.0+27*k-Y0)/RES),int((150.5-X0)/RES):int((205.5-X0)/RES)]=True
print('ribs: worst %.1f mm, median %.1f mm to a ground via'%(DN[ribm&om].max(),np.median(DN[ribm&om])))
print('slack of the proposed vias (clearance beyond the rule on the tightest layer): min %.2f, median %.2f mm'%(min(v['slack'] for v in OUT['transfer']+OUT['stitch']),float(np.median([v['slack'] for v in OUT['transfer']+OUT['stitch']]))))
print('unmet:',[(u['net'].split('/')[-1],u['x'],u['y'],u['nearest']) for u in OUT['unmet']])
print('by side:',collections.Counter(s['side'] for s in OUT['stitch']),collections.Counter(s['side'] for s in OUT['transfer']))
OUT['demand']=[{k:(round(v,3) if isinstance(v,float) else v) for k,v in d.items()} for d in dem]; OUT['ground_existing']=[(round(x,3),round(y,3)) for x,y in gpts if inboard(x,y)]
OUT['void']=VOID; OUT['barrier']=BAR; json.dump(OUT,open('stitch.json','w'))
# ---- preview background
bg=np.zeros((H,W,3),np.uint8)+np.array([14,16,22],np.uint8)
for (l,c),m in cop.items():
    col={'F.Cu':(120,60,60),'B.Cu':(50,70,120)}.get(l,(55,60,50)); 
    if l in OUTER or True: bg[m]=np.maximum(bg[m],np.array(col,np.uint8))
Image.fromarray(bg).save('bg.png'); np.save('legal.npy',((B-RV>=MARG)&(PL>=RV+0.25)).astype(np.uint8)); print('done',round(time.time()-t0,1),'s')
