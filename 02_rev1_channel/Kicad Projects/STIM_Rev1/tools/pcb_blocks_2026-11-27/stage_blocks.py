"""Build one pre-arranged cell per IC (anchor + its decoupling and passives), group the cells per subsystem, park them off the board.
Geometry is computed from footprint pads and courtyards; intent (which part serves which pin) is the table below."""
import sys,math,json,uuid,collections
from pcbio import *
from kb import load_nets, fm
SRC,DST,NET=sys.argv[1],sys.argv[2],sys.argv[3]
T,tail=load(SRC); p2n=load_nets(NET)
FP={fp_prop(f,'Reference'):f for f in kids(T,'footprint')}
GAP=0.25
def rot_xy(x,y,r):
    a=math.radians(r); return (x*math.cos(a)+y*math.sin(a), -x*math.sin(a)+y*math.cos(a))
def pads(ref): return {str(p[1]):(float(kid(p,'at')[1]),float(kid(p,'at')[2])) for p in kids(FP[ref],'pad') if str(p[1])}
def cyard(ref):
    xs=[];ys=[]
    for k in('fp_rect','fp_line','fp_poly'):
        for g in kids(FP[ref],k):
            if kid(g,'layer')[1]=='F.CrtYd':
                for key in('start','end'):
                    a=kid(g,key)
                    if a: xs.append(float(a[1])); ys.append(float(a[2]))
                p=kid(g,'pts')
                if p:
                    for a in kids(p,'xy'): xs.append(float(a[1])); ys.append(float(a[2]))
    for g in kids(FP[ref],'fp_circle'):
        if kid(g,'layer')[1]=='F.CrtYd':
            cx,cy_=float(kid(g,'center')[1]),float(kid(g,'center')[2]); rr=math.hypot(float(kid(g,'end')[1])-cx,float(kid(g,'end')[2])-cy_)
            xs+=[cx-rr,cx+rr]; ys+=[cy_-rr,cy_+rr]
    assert xs,('no courtyard',ref); return (min(xs),min(ys),max(xs),max(ys))
def rect_at(ref,x,y,r):
    c=cyard(ref); pts=[rot_xy(px,py,r) for px in (c[0],c[2]) for py in (c[1],c[3])]
    return (x+min(p[0] for p in pts),y+min(p[1] for p in pts),x+max(p[0] for p in pts),y+max(p[1] for p in pts))
def overlap(a,b,m=0.05): return a[0]<b[2]-m and b[0]<a[2]-m and a[1]<b[3]-m and b[1]<a[3]-m
GNDS=('GND','ISO_GND')
class Cell:
    def __init__(s,name,anchor):
        s.name=name; s.anchor=anchor; s.pose={anchor:(0.0,0.0,0)}; s.rects=[rect_at(anchor,0,0,0)]; s.report=[]
    def free(s,r): return not any(overlap(r,o) for o in s.rects)
    def put(s,ref,x,y,r):
        s.pose[ref]=(round(x,4),round(y,4),r%360); s.rects.append(rect_at(ref,x,y,r))
    def side_of(s,px,py):
        c=cyard(s.anchor); return ('L' if px<0 else 'R') if abs(px)/c[2]>=abs(py)/c[3] else ('T' if py<0 else 'B')
    def pin(s,ref,apin=None,tan=None,row=0):
        """Radial satellite at an anchor pin. tan=(pinA,pinB): lie along the edge across two adjacent pins instead."""
        A=pads(s.anchor); sp=pads(ref); c=cyard(s.anchor)
        if apin is None:
            cand=[(k,n) for k in A for n in [p2n.get((s.anchor,k))] if n and n not in GNDS and n in {p2n.get((ref,q)) for q in sp}]
            assert len({n for k,n in cand})==1 and len(cand)==1,(ref,cand); apin=cand[0][0]
        apin=str(apin); net=p2n[(s.anchor,apin)]; px,py=A[apin]; side=s.side_of(px,py)
        face=[q for q in sp if p2n.get((ref,q))==net]; assert face,(ref,apin,net); face=face[0]
        if tan:
            qa,qb=A[str(tan[0])],A[str(tan[1])]; mid=((qa[0]+qb[0])/2,(qa[1]+qb[1])/2)
            # part axis along the edge; the pad on `net` sits at pin apin's end
            first = (px,py)==min(qa,qb,key=lambda t:(t[1],t[0])) if side in 'LR' else (px,py)==min(qa,qb)
            for r in ((270,90) if side in 'LR' else (0,180)):
                fx,fy=rot_xy(*sp[face],r)
                ok=(fy<0)==first if side in 'LR' else (fx<0)==first
                if ok: break
            rc=rect_at(ref,0,0,r); half=(rc[2]-rc[0])/2 if side in 'LR' else (rc[3]-rc[1])/2
            for extra in [0,0.5,1,1.5,2,3]:
                d=(c[2] if side in 'LR' else c[3])+GAP+half+extra
                x,y=(mid[0],mid[1]); 
                if side=='L': x=-d
                if side=='R': x=d
                if side=='T': y=-d
                if side=='B': y=d
                if s.free(rect_at(ref,x,y,r)): break
        else:
            # radial: facing pad towards the anchor
            want={'L':(1,0),'R':(-1,0),'T':(0,1),'B':(0,-1)}[side]
            r=[r for r in (0,90,180,270) if (lambda f:(round(f[0]/max(abs(f[0]),abs(f[1]),1e-9)),round(f[1]/max(abs(f[0]),abs(f[1]),1e-9))))(rot_xy(*sp[face],r))==want] if len(sp)>1 else [0]
            r=r[0]; rc=rect_at(ref,0,0,r); hl=(rc[2]-rc[0])/2 if side in 'LR' else (rc[3]-rc[1])/2; hw=(rc[3]-rc[1]) if side in 'LR' else (rc[2]-rc[0])
            best=None
            for rw in range(row,row+4):
                d=(c[2] if side in 'LR' else c[3])+GAP+hl+rw*(2*hl+GAP)
                for k in range(0,41):
                    for sgn in ((1,-1) if k else (1,)):
                        sh=sgn*k*0.25
                        x,y={'L':(-d,py+sh),'R':(d,py+sh),'T':(px+sh,-d),'B':(px+sh,d)}[side]
                        if s.free(rect_at(ref,x,y,r)):
                            cost=abs(sh)+ (rw-row)*(2*hl+GAP)*1.2
                            if best is None or cost<best[0]: best=(cost,x,y)
                    if best and best[0]<=k*0.25: break
                if best and best[0] < (rw-row+1)*(2*hl+GAP)*1.2: break
            assert best,(ref,apin); _,x,y=best
        s.put(ref,x,y,r)
        fx,fy=rot_xy(*sp[face],r); dist=math.hypot(x+fx-px,y+fy-py); s.report.append((ref,s.anchor,apin,net.split('/')[-1],round(dist,2)))
    def fan(s,items,row=0):
        """Several satellites on one edge: keep pin order (no crossing fan-out), one row, centred so the largest sideways offset is smallest."""
        A=pads(s.anchor); c=cyard(s.anchor); side=s.side_of(*A[str(items[0][1])]); ax=1 if side in 'LR' else 0
        items=sorted(items,key=lambda it:A[str(it[1])][ax]); info=[]
        want={'L':(1,0),'R':(-1,0),'T':(0,1),'B':(0,-1)}[side]
        for ref,pn in items:
            sp=pads(ref); net=p2n[(s.anchor,str(pn))]; face=[q_ for q_ in sp if p2n.get((ref,q_))==net]; assert face,(ref,pn,net); face=face[0]
            if len(sp)>1:
                r=[r for r in (0,90,180,270) if (lambda f:(round(f[0]/max(abs(f[0]),abs(f[1]),1e-9)),round(f[1]/max(abs(f[0]),abs(f[1]),1e-9))))(rot_xy(*sp[face],r))==want][0]
            else: r=0
            rc=rect_at(ref,0,0,r); w=(rc[3]-rc[1]) if side in 'LR' else (rc[2]-rc[0]); hl=(rc[2]-rc[0])/2 if side in 'LR' else (rc[3]-rc[1])/2
            info.append([ref,str(pn),net,face,r,w,hl])
        rel=[];acc=0
        for it in info: rel.append(acc+it[5]/2); acc+=it[5]+GAP
        off=[rel[i]-A[info[i][1]][ax] for i in range(len(info))]; start=-(max(off)+min(off))/2
        for rw in range(row,row+5):
            poses=[]
            for i,(ref,pn,net,face,r,w,hl) in enumerate(info):
                t=start+rel[i]; d=(c[2] if side in 'LR' else c[3])+GAP+hl+rw*(2*hl+GAP)
                poses.append({'L':(-d,t),'R':(d,t),'T':(t,-d),'B':(t,d)}[side])
            if all(s.free(rect_at(info[i][0],poses[i][0],poses[i][1],info[i][4])) for i in range(len(info))): break
        for i,(ref,pn,net,face,r,w,hl) in enumerate(info):
            x,y=poses[i]; s.put(ref,x,y,r); fx,fy=rot_xy(*pads(ref)[face],r); px,py=A[pn]
            s.report.append((ref,s.anchor,pn,net.split('/')[-1],round(math.hypot(x+fx-px,y+fy-py),2)))
    def next(s,ref,other,side,r=None,gap=GAP):
        ox,oy,orr=s.pose[other]; r=orr if r is None else r; ro=rect_at(other,ox,oy,orr); rc=rect_at(ref,0,0,r)
        for extra in [0,0.5,1,1.5,2,3,4,5,6]:
            x,y={'L':(ro[0]-gap-rc[2]-extra,oy),'R':(ro[2]+gap-rc[0]+extra,oy),'T':(ox,ro[1]-gap-rc[3]-extra),'B':(ox,ro[3]+gap-rc[1]+extra)}[side]
            if s.free(rect_at(ref,x,y,r)): break
        s.put(ref,x,y,r)
    def bbox(s): return (min(r[0] for r in s.rects),min(r[1] for r in s.rects),max(r[2] for r in s.rects),max(r[3] for r in s.rects))

cells=collections.OrderedDict()
# ---- DAC
c=Cell('DAC_U8','U8')
c.fan([('C56',40),('C60',39),('C53',38),('C54',37),('C63',34),('C62',33),('C59',32),('C57',31)])      # top edge, pin order
c.pin('C52',9); c.pin('R46',19)
c.pin('R47',21); c.fan([('TP47',22),('TP43',23),('TP44',24),('TP45',25),('TP46',26)],row=1)
for ref,o,sd in (('C55','C53','T'),('C58','C57','T'),('C61','C59','T'),('R44','C58','T'),('R45','C61','T')): c.next(ref,o,sd)
cells['DAC']=[c]
# ---- ADC
adc=[]
for u,caps,spare in (('U15',('C64','C65','C66','C67','C68','C69','C70','C71','C72'),()),('U16',('C73','C74','C75','C76','C77','C78','C79','C80','C81'),(('R48','TP49'),('R49','TP50'),('R50','TP51'),('R51','TP52')))):
    c=Cell('ADC_'+u,u); a,b,d,bulk,vd,r1,r2,rc_,rf=caps
    c.fan([(r1,36),(b,37),(r2,39),(rf,42),(rc_,44),(d,48)]); c.pin(a,1); c.pin(vd,23)
    c.next(bulk,b,'R')
    for r,tp in spare: c.pin(r); c.next(tp,r,'T')
    if u=='U16': c.pin('TP48',14,row=1)
    adc.append(c)
cells['ADC']=adc
# ---- LDO: the user's earlier placement style, taken from the board before staging (same for U3, U4, U5 there):
#      IC at 180 deg, satellites at these IC-frame offsets, LDOs in one column on a 7.5 mm pitch, order U3, U5, U4, U2
LDO_TPL=dict(cin=(2.0,-3.0,180),cnr=(5.0,0.25,0),cout=(-1.75,-3.0,0),rt=(-6.0,0.5,270),rb=(-4.25,0.5,270))
ldo=[]
for u,cin,cnr,cout,rt,rb in (('U3','C5','C7','C9','R5','R6'),('U5','C11','C13','C15','R9','R10'),('U4','C10','C12','C14','R7','R8'),('U2','C4','C6','C8','R3','R4')):
    c=Cell('LDO_'+u,u); c.pose[u]=(0.0,0.0,180); c.rects=[rect_at(u,0,0,180)]; A=pads(u)
    for role,ref in (('cin',cin),('cnr',cnr),('cout',cout),('rt',rt),('rb',rb)):
        dx,dy,dr=LDO_TPL[role]; x,y=rot_xy(dx,dy,180); r=(dr+180)%360; assert c.free(rect_at(ref,x,y,r)),(u,ref); c.put(ref,x,y,r)
        best=None
        for q_,(sx,sy) in pads(ref).items():
            n=p2n.get((ref,q_))
            if n in GNDS: continue
            fx,fy=rot_xy(sx,sy,r)
            for k,(px,py) in A.items():
                if p2n.get((u,k))==n:
                    gx,gy=rot_xy(px,py,180); d=math.hypot(x+fx-gx,y+fy-gy)
                    if best is None or d<best[0]: best=(d,k,n)
        if best: c.report.append((ref,u,best[1],best[2].split('/')[-1],round(best[0],2)))
    if u=='U2': c.next('R11',rt,'R'); c.next('D3','R11','R')
    ldo.append(c)
cells['LDO']=ldo
# ---- isolators
iso=[]
for u,c1,c2,pull in (('U6','C16','C18',(('R12',11),)),('U7','C17','C19',(('R43',13),('R13',11))),('U19','C50','C51',(('R42',11),)),('U20','C100','C101',())):
    c=Cell('ISO_'+u,u); c.pin(c1,1,tan=(1,2)); c.pin(c2,16,tan=(16,15))
    for r,pn in pull: c.pin(r,pn)
    iso.append(c)
c=Cell('ISO_J3','J3'); c.next('TP13','J3','T'); c.next('TP15','J3','B'); iso.append(c)
iso.append(Cell('ISO_J4','J4'))
cells['ISO']=iso

# ---- arrange cells inside each subsystem block, then park the blocks in a row below-right of the board
def stack(cs,cols=1,pitch_gap=3.0):
    """cells in a grid, origin = top-left of the block; returns {cell:(dx,dy)}, w, h"""
    out={}; x=0; colw=0; y=0; hmax=0; n=0; W=0
    rows=math.ceil(len(cs)/cols)
    for i,cc in enumerate(cs):
        b=cc.bbox()
        if i and i%rows==0: x+=colw+pitch_gap; y=0; colw=0
        out[cc.name]=(x-b[0],y-b[1]); y+=b[3]-b[1]+pitch_gap; colw=max(colw,b[2]-b[0]); hmax=max(hmax,y); W=max(W,x+colw)
    return out,W,hmax
PARK_X,PARK_Y=246.0,186.0
layout={}; x=PARK_X
order=[('ISO',dict(custom=True)),('ADC',dict(cols=1)),('DAC',dict(cols=1)),('LDO',dict(column=7.5))]
for name,opt in order:
    cs=cells[name]
    if opt.get('custom'):          # isolators in one column so one straight barrier fits; J3 on the FPGA side, J4 on the board side
        col=[cc for cc in cs if cc.anchor.startswith('U')]; off,W,H=stack(col,1,2.0)
        j3=[cc for cc in cs if cc.anchor=='J3'][0]; j4=[cc for cc in cs if cc.anchor=='J4'][0]
        b3=j3.bbox(); b4=j4.bbox(); w3=b3[2]-b3[0]; 
        off={k:(v[0]+w3+6,v[1]) for k,v in off.items()}
        off[j3.name]=(-b3[0],-b3[1]+(H-(b3[3]-b3[1]))/2); off[j4.name]=(w3+6+W+6-b4[0],-b4[1]+(H-(b4[3]-b4[1]))/2); W=w3+6+W+6+(b4[2]-b4[0])
    elif opt.get('column'):        # anchors on a fixed pitch, as on the earlier board
        x0=-min(cc.bbox()[0] for cc in cs); y0=-cs[0].bbox()[1]; off={cc.name:(x0,y0+opt['column']*i) for i,cc in enumerate(cs)}
        W=max(cc.bbox()[2] for cc in cs)+x0; H=y0+opt['column']*(len(cs)-1)+cs[-1].bbox()[3]
    else: off,W,H=stack(cs,opt['cols'])
    for cc in cs: layout[cc.name]=(x+off[cc.name][0],PARK_Y+off[cc.name][1])
    x+=W+8
# ---- apply to the board
def set_pose(f,X,Y,r):
    a=kid(f,'at'); old=float(a[3]) if len(a)>3 else 0.0; a[1:]=[fm(X),fm(Y)]+([fm(r)] if r else [])
    d=r-old
    for p in kids(f,'pad'):
        pa=kid(p,'at'); pr=float(pa[3]) if len(pa)>3 else 0.0; nr=(pr+d)%360; pa[1:]=[pa[1],pa[2]]+([fm(nr)] if nr else [])
    for p in kids(f,'property')+kids(f,'fp_text'):
        pa=kid(p,'at')
        if pa is not None:
            pr=float(pa[3]) if len(pa)>3 else 0.0; nr=(pr+d)%360; pa[1:]=[pa[1],pa[2],fm(nr)]
moved=set(); grp=[]
T[:]=[x for x in T if not(isinstance(x,list) and x[0]=='group' and str(x[1]).startswith(('BLOCK_','CELL_')))]
for name,cs in cells.items():
    gids=[]
    for cc in cs:
        ox,oy=layout[cc.name]; ids=[]
        for ref,(lx,ly,r) in cc.pose.items():
            set_pose(FP[ref],ox+lx,oy+ly,r); moved.add(ref); ids.append(kid(FP[ref],'uuid')[1])
        gid=q(str(uuid.uuid4())); gids.append(gid); grp.append(['group',q('CELL_'+cc.name),['uuid',gid],['members']+ids])
    grp.append(['group',q('BLOCK_'+name),['uuid',q(str(uuid.uuid4()))],['members']+gids])
T.extend(grp)
# every part of the four sheets must be in a cell
SH={'/[3] Interface - DAC (DAC81408)/','/[22] Interface - ADC (2 x AD7606B)/','/[25] Power - LDO Rails/','/[2] Interface - FPGA J3 & SPI Isolator/'}
allp={r for r,f in FP.items() if kid(f,'sheetname') and str(kid(f,'sheetname')[1]) in SH}
print('parts in the four sheets:',len(allp),'placed in cells:',len(moved),'missing:',sorted(allp-moved),'extra:',sorted(moved-allp))
# parking area must be clear of anything else
allr=[(cc.name,)+tuple(v+o for v,o in zip(cc.bbox(),layout[cc.name]*2)) for cs in cells.values() for cc in cs]
px0=min(r[1] for r in allr); py0=min(r[2] for r in allr); px1=max(r[3] for r in allr); py1=max(r[4] for r in allr)
others=[r for r,f in FP.items() if r not in moved and px0-2<float(kid(f,'at')[1])<px1+2 and py0-2<float(kid(f,'at')[2])<py1+2]
print('parking area x %.0f..%.0f y %.0f..%.0f | other footprints inside: %s'%(px0,px1,py0,py1,others))
save(DST,T,tail)
rep=[r for cs in cells.values() for cc in cs for r in cc.report]
json.dump(dict(report=rep,cells={cc.name:dict(n=len(cc.pose),bbox=[round(v,1) for v in cc.bbox()],at=[round(v,1) for v in layout[cc.name]]) for cs in cells.values() for cc in cs}),open('/tmp/stage_report.json','w'))
far=[r for r in rep if r[4]>2.0]
print('satellites placed at a pin:',len(rep),'| within 2 mm:',len(rep)-len(far),'| over 2 mm:',[(r[0],r[1]+'.'+r[2],r[4]) for r in far])
for cs in cells.values():
    for cc in cs: b=cc.bbox(); print('  %-9s parts %2d  size %.1f x %.1f mm'%(cc.name,len(cc.pose),b[2]-b[0],b[3]-b[1]))
