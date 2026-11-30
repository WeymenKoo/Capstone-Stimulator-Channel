"""Placement candidates for the parked blocks. Pure geometry on the JSON dump; writes poses_<X>.json + a score table.
usage: plan.py stretched.json groups.json outdir"""
import sys,json,math,itertools,collections
J,GJ,OUT=sys.argv[1:4]
d=json.load(open(J)); G=json.load(open(GJ)); F={f['ref']:f for f in d['fp']}
PITCH=27.0
def rxy(x,y,a):
    a=math.radians(a); return (x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a))
class P:      # a pose set: ref -> (x,y,rot)
    def __init__(s,base=None): s.p=dict(base.p) if base else {}
    def pose(s,r): return s.p.get(r,(F[r]['x'],F[r]['y'],F[r]['rot']))
    def rect(s,r):
        f=F[r]; X,Y,Rr=s.pose(r); dd=Rr-f['rot']; b=f['bb']
        c=[rxy(px-f['x'],py-f['y'],dd) for px in(b[0],b[2]) for py in(b[1],b[3])]
        return (X+min(q[0] for q in c),Y+min(q[1] for q in c),X+max(q[0] for q in c),Y+max(q[1] for q in c))
    def pads(s,r):
        f=F[r]; X,Y,Rr=s.pose(r); dd=Rr-f['rot']; out=[]
        for p in f['pads']:
            q=rxy(p[1]-f['x'],p[2]-f['y'],dd); out.append((p[0],X+q[0],Y+q[1],p[3]))
        return out
    def pad(s,r,n): return [(p[1],p[2]) for p in s.pads(r) if p[0]==n][0]
    def padnet(s,r,net): return [(p[1],p[2]) for p in s.pads(r) if p[3].endswith(net)]
    def bbox(s,refs): R_=[s.rect(r) for r in refs]; return (min(q[0] for q in R_),min(q[1] for q in R_),max(q[2] for q in R_),max(q[3] for q in R_))
    def block(s,refs,a,x0,y0,ax='l'):
        """rotate the group by a about the origin, then put its bbox: left edge (ax 'l') or centre ('c') at x0, top at y0"""
        for r in refs:
            X,Y,Rr=s.pose(r); q=rxy(X,Y,a); s.p[r]=(q[0],q[1],(Rr+a)%360)
        b=s.bbox(refs); dx=(x0-b[0]) if ax=='l' else x0-(b[0]+b[2])/2; dy=y0-b[1]
        dx=round(dx/0.05)*0.05; dy=round(dy/0.05)*0.05
        for r in refs: X,Y,Rr=s.p[r]; s.p[r]=(round(X+dx,4),round(Y+dy,4),Rr)
        return s.bbox(refs)
    def put(s,r,x,y,rot=None): s.p[r]=(round(x,4),round(y,4),s.pose(r)[2] if rot is None else rot%360)
    def row(s,items,x,yc,gap,dirx=1):
        """parts in a row from x going dirx; items = (ref, rot) ; returns end x"""
        for r,rot in items:
            s.put(r,0,0,rot); b=s.rect(r); w=b[2]-b[0]
            cx=x+dirx*(w/2); s.put(r,cx-(b[0]+b[2])/2,yc-(b[1]+b[3])/2,rot); x+=dirx*(w+gap)
        return x
def onboard(s,r): X,Y,_=s.pose(r); return 72<=X<=245 and 50<=Y<=192
def overlaps(s,refs=None,m=0.0):
    on=[r for r in F if onboard(s,r)]; R_={r:s.rect(r) for r in on}; out=[]
    for i,a in enumerate(on):
        for b in on[i+1:]:
            if refs and a not in refs and b not in refs: continue
            A,B=R_[a],R_[b]
            if A[0]<B[2]-.05+m and B[0]<A[2]-.05+m and A[1]<B[3]-.05+m and B[1]<A[3]-.05+m: out.append((a,b))
    return out
PWR={'ISO_GND','GND'}; RAILS={'+3V3','+5V','+9V','-9V','+12V','-12V','+HV','-HV','VBAT'}
def hpwl(s):
    nets=collections.defaultdict(list)
    for r in F:
        if not onboard(s,r): continue
        for p in s.pads(r):
            if p[3] and not p[3].startswith('unconnected'): nets[p[3]].append((p[1],p[2]))
    sig=pw=0; per={}
    for n,pts in nets.items():
        if n in PWR or len(pts)<2: continue
        w=max(p[0] for p in pts)-min(p[0] for p in pts)+max(p[1] for p in pts)-min(p[1] for p in pts); per[n]=w
        if n in RAILS: pw+=w
        else: sig+=w
    return sig,pw,per
# ---------------------------------------------------------------- common part
B=P()
for c in('C18','C19','C51','C101'): x,y,r=B.pose(c); B.put(c,x+0.2,y)            # barrier pad gap 6.85 -> 7.05 mm
x,y,r=B.pose('J4'); B.put('J4',x-5.0,y)                                           # test header next to the isolators
x,y,r=B.pose('R150')
for k,c in enumerate(('R250','R350','R450'),1): B.put(c,x,y+PITCH*k,r)            # 27 mm pitch clears R151 of the channel above
# HV input: fuses above J1, + chain to the right, - chain to the left, dividers as 2x2 blocks at the chain ends
j1p,j1n=B.pad('J1','1'),B.pad('J1','3'); top=B.rect('J1')[1]; YC=round(top-1.3-4.25,2); GH=1.6
def orient(s,r,net,to):      # 90 or 270, whichever puts the pad on `net` nearer point `to`
    best=None
    for rot in(90,270):
        x,y,_=s.pose(r); s.put(r,x,y,rot); p=s.padnet(r,net)[0]; dd=math.hypot(p[0]-to[0],p[1]-to[1])
        if best is None or dd<best[0]: best=(dd,rot)
    x,y,_=s.pose(r); s.put(r,x,y,best[1])
def chain(s,parts,x,dirx,start):
    prev=start
    for r,net in parts:
        s.put(r,0,0,90); b=s.rect(r); w=b[2]-b[0]; cx=x+dirx*w/2; s.put(r,cx,YC,90); orient(s,r,net,prev)
        other=[p for p in s.pads(r) if not p[3].endswith(net)]; prev=(other[0][1],other[0][2]) if other else prev; x+=dirx*(w+GH)
    return x
B.put('F1',j1p[0]+0.7,YC,90); orient(B,'F1','+HV_IN',j1p); B.put('F2',j1n[0]-0.7,YC,90); orient(B,'F2','-HV_IN',j1n)
xr=chain(B,[('RSP1','+HV_FUSED'),('C1','+HV'),('D1','+HV'),('R1','+HV')],B.rect('F1')[2]+GH,1,B.padnet('F1','+HV_FUSED')[0])
xl=chain(B,[('RSN1','-HV_FUSED'),('C2','-HV'),('D2','-HV'),('R2','-HV')],B.rect('F2')[0]-GH,-1,B.padnet('F2','-HV_FUSED')[0])
def divider(s,rtop,rmid,rbot,cap,x,dirx,hv):
    yt,yb=YC-2.9,YC+2.9; w=2.3; x1=x+dirx*w/2; x2=x+dirx*(w+1.4+w/2)
    s.put(rtop,x1,yt,90); orient(s,rtop,hv,(x1-dirx*9,yt-9)); n=[p for p in s.pads(rtop) if not p[3].endswith(hv)][0]
    s.put(rmid,x2,yt,90); orient(s,rmid,n[3],(n[1],n[2]))
    s.put(rbot,x2,yb,90); orient(s,rbot,'ISO_GND',(x2,yb+9)); s.put(cap,x1,yb,90); orient(s,cap,'ISO_GND',(x1,yb+9))
divider(B,'R52','R53','R54','C90',xr-GH+1.4,1,'+HV'); divider(B,'R55','R56','R57','C91',xl+GH-1.4,-1,'-HV')
# aux input bits
u1=B.pad('U1','2'); B.put('C3',u1[0]-1.3,B.rect('U1')[1]-2.1,180)
B.put('TP6',134.0,56.5); B.put('TP8',B.rect('R57')[0]-4.0 if B.rect('R57')[0]<B.rect('R55')[0] else B.rect('R55')[0]-4.0,YC)
# monitor buffers: one cell per channel at the divider tap, same offset in all four channels
BUF=[('U21','C83','C82'),('U22','C85','C84'),('U23','C87','C86'),('U24','C89','C88')]
tap=B.padnet('R128','V_MON1')[0]; best=None
others=[r for r in F if onboard(B,r)]
RB={r:B.rect(r) for r in others}
def clear(rc,m):
    return not any(rc[0]<o[2]+m and o[0]<rc[2]+m and rc[1]<o[3]+m and o[1]<rc[3]+m for o in RB.values()) and rc[2]<=236.0 and rc[1]>=53.3
for urot in(0,180,90,270):
    for ix in range(-60,121):
        for iy in range(-40,61):
            cx,cy=tap[0]+ix*0.25,tap[1]+iy*0.25; T=P(B); ok=True; cells=[]
            for k,(u,cn,cp) in enumerate(BUF):
                y=cy+PITCH*k; T.put(u,cx,y,urot)
                pn,pp=T.padnet(u,'-9V')[0],T.padnet(u,'+9V')[0]; ur=T.rect(u)
                for c,pin in((cn,pn),(cp,pp)):
                    if urot in(0,180): side=1 if pin[0]>cx else -1; T.put(c,cx+side*((ur[2]-ur[0])/2+0.25+0.74),y,90)
                    else: side=1 if pin[1]>y else -1; T.put(c,cx,y+side*((ur[3]-ur[1])/2+0.25+0.74),0)
                    net='-9V' if c==cn else '+9V'
                    for rr in((90,270) if urot in(0,180) else (0,180)):
                        X,Y,_=T.pose(c); T.put(c,X,Y,rr); q=T.padnet(c,net)[0]
                        if math.hypot(q[0]-pin[0],q[1]-pin[1])<2.2: break
                if not all(clear(T.rect(r),0.8) for r in(u,cn,cp)): ok=False; break
            if not ok: continue
            inp=T.padnet('U21','V_MON1')[0]; dist=math.hypot(inp[0]-tap[0],inp[1]-tap[1])
            if best is None or dist<best[0]: best=(dist,T)
assert best,'no room for the monitor buffers'
B=best[1]; print('monitor buffer: U21 at',B.pose('U21'),'input pin to tap %.2f mm'%best[0])
# ---------------------------------------------------------------- the column: ADC x2, DAC, LDO
BL={'U15':G['CELL_ADC_U15'],'U16':G['CELL_ADC_U16'],'DAC':G['CELL_DAC_U8'],'LDO':G['CELL_LDO_U3']+G['CELL_LDO_U5']+G['CELL_LDO_U4']+G['CELL_LDO_U2']}
X0,X1,Y0,Y1=110.8,138.3,61.0,177.0
res=[]
for order in itertools.permutations(BL):
    for rots in itertools.product((0,90,180,270),(0,90,180,270),(0,90,180,270),(0,180)):
        rot=dict(zip(('U15','U16','DAC','LDO'),rots)); T=P(B); hs={}
        for n in order:
            b=T.block(BL[n],rot[n],0,0); hs[n]=(b[2]-b[0],b[3]-b[1])
        if max(w for w,h in hs.values())>X1-X0: continue
        free=Y1-Y0-sum(h for w,h in hs.values()); gap=free/3
        if gap<2.6: continue
        y=Y0
        for n in order: T.block(BL[n],0,(X0+X1)/2,y,'c'); y+=hs[n][1]+gap
        sig,pw,per=hpwl(T); res.append((sig,pw,order,rot,T,gap))
res.sort(key=lambda r:r[0]+0.3*r[1])
picked=[]
for r in res:
    if all(r[2]!=p[2] and r[2][0]!=p[2][0] for p in picked): picked.append(r)
    if len(picked)==3: break
table=[]
for name,(sig,pw,order,rot,T,gap) in zip('ABC',picked):
    # 5 V monitor divider in the gap next to U16; GND post beside the DAC
    b=T.bbox(BL['U16']); i=order.index('U16'); yg=b[1]-gap/2 if i>0 else b[3]+gap/2
    T.put('R58',X0+1.6,yg,0); T.put('R59',X0+5.2,yg,0)
    bd=T.bbox(BL['DAC']); T.put('TP7',107.4,max(143.5,min(170.0,(bd[1]+bd[3])/2)) if not(100<(bd[1]+bd[3])/2<142) else 146.0)
    ov=overlaps(T); sig,pw,per=hpwl(T)
    ldo=T.pose('U2'); u1p=T.pad('U1','6')
    an=sum(per.get(n,0) for n in per if 'MON' in n or 'I_RET' in n); dig=sum(per.get(n,0) for n in per if n.startswith('/ISO_')); dac=sum(per.get('/DAC_CMD%d'%k,0) for k in(1,2,3,4))
    table.append(dict(name=name,order=' > '.join(order),rot=rot,signal=round(sig),power=round(pw),analog_mon=round(an),digital=round(dig),dac_cmd=round(dac),ldo_to_u1=round(math.hypot(ldo[0]-u1p[0],ldo[1]-u1p[1])),gap=round(gap,1),overlaps=ov))
    json.dump({r:T.pose(r) for r in T.p},open('%s/poses_%s.json'%(OUT,name),'w'))
    print(table[-1])
json.dump(table,open(OUT+'/scores.json','w'),indent=1)
print('worst/best signal HPWL over %d legal column layouts: %.0f / %.0f'%(len(res),res[-1][0],res[0][0]))
