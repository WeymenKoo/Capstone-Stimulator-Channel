"""Board cleanup: stale graphics out, board ID / warnings / pin tables placed on the board, isolation barrier redrawn,
reference designators re-placed clear of pads, silk and each other. usage: cleanup_board.py in.kicad_pcb out.kicad_pcb"""
import sys,math,uuid,collections
from pcbio import *
from kb import fm
from geom import crt
SRC,DST=sys.argv[1],sys.argv[2]
T,tail=load(SRC)
fl=float
def U(): return q(str(uuid.uuid4()))
def lay(x): l=kid(x,'layer'); return str(l[1]).strip('"') if l else ''
def uid(x): u=kid(x,'uuid'); return str(u[1]).strip('"') if u else None
def txt(x): return str(x[1]).strip('"')
log=collections.Counter()
BX0,BX1=92.1,99.1                     # barrier band (7.0 mm), centred on the isolator bodies
EDGE=(72.0,52.0,237.0,190.0)
# ------------------------------------------------------------------ 1. delete stale graphics, zones, groups
grp_members=collections.defaultdict(set)
for g in kids(T,'group'):
    for m in kid(g,'members')[1:]: grp_members[txt(g)].add(str(m).strip('"'))
stale_ids=grp_members['AUTO_TABLE_J3']|grp_members['AUTO_TABLE_J4']
STALE_TXT={'CLOSE=BYP','BYPASS','GND','3V3','FPGA E1','VMIN 9V\\nVMAX 12V6','ISOLATION BARRIER 7.00 mm'}
offboard=[]
out=[]
for x in T:
    if isinstance(x,list) and x and str(x[0]).startswith('gr_') and lay(x)!='Edge.Cuts':
        L=lay(x)
        if L=='Cmts.User' or uid(x) in stale_ids: log['del '+L]+=1; continue
        if x[0]=='gr_text' and txt(x) in STALE_TXT and fl(kid(x,'at')[1])<240: log['del stale text']+=1; continue
        if x[0]=='gr_line' and 'SilkS' in L and fl(kid(x,'start')[1]) in(90.5,97.5) and fl(kid(x,'end')[1]) in(90.5,97.5): log['del old barrier silk']+=1; continue
        pts=[c for c in x[1:] if isinstance(c,list) and c[0] in('at','start')] or [kid(kid(x,'pts'),'xy')]
        if pts and fl(pts[0][1])>240:
            if x[0]=='gr_rect': log['del offboard rect']+=1; continue
            offboard.append(x); continue
    if isinstance(x,list) and x and x[0]=='group' and txt(x).startswith('AUTO_TABLE'): log['del group']+=1; continue
    if isinstance(x,list) and x and x[0]=='zone' and kid(x,'name') and txt(kid(x,'name'))=='ISOLATION_BARRIER_1': log['del zone ISOLATION_BARRIER_1']+=1; continue
    out.append(x)
T[:]=out
def stroke_font(node):
    """KiCad stroke font: the TrueType ExtraBold strokes are under the 0.15 mm minimum at these sizes."""
    e=kid(node,'effects'); f=kid(e,'font') if e else None
    if f is None: return
    f[:]=[c for c in f if not(isinstance(c,list) and c[0] in('face','italic','bold'))]
    th=kid(f,'thickness'); sz=fl(kid(f,'size')[1]); t=fm(max(0.15,round(sz*0.15,3)))
    if th is None: f.append(['thickness',t])
    else: th[1]=t
    node[:]=[c for c in node if not(isinstance(c,list) and c and c[0]=='render_cache')]
for x in kids(T,'gr_text'):
    if 'SilkS' in lay(x): stroke_font(x)
for f in kids(T,'footprint'):
    for p in kids(f,'property')+kids(f,'fp_text'):
        if 'SilkS' in lay(p): stroke_font(p)
# ------------------------------------------------------------------ 2. footprints that move
FP={fp_prop(f,'Reference'):f for f in kids(T,'footprint')}
def set_at(f,x,y): a=kid(f,'at'); a[1:3]=[fm(x),fm(y)]
set_at(FP['U1'],fl(kid(FP['U1'],'at')[1])+1.0,fl(kid(FP['U1'],'at')[2]))     # +12 V pin 6 out of the barrier band
set_at(FP['LOGO1'],87.6,88.0)      # ESD logo, FPGA side next to J3
set_at(FP['LOGO2'],122.5,170.6)    # HV triangle above the warning text
def reftext(f):
    for p in kids(f,'property'):
        if txt(p)=='Reference': return p
for r in ('H1','H2','H3','H4','H5','H6'):
    p=reftext(FP[r])
    if kid(p,'hide') is None: p.insert(4,['hide','yes'])
# ------------------------------------------------------------------ 3. new silk
def gtext(s,x,y,layer,size=1.0,rot=0,just=None,knock=False):
    th=max(0.15,round(size*0.15,3)); j=([just] if just else [])+(['mirror'] if layer.startswith('B.') else [])
    n=['gr_text',q(s),['at',fm(x),fm(y)]+([fm(rot)] if rot else []),['layer',q(layer)]+(['knockout'] if knock else []),['uuid',U()],
       ['effects',['font',['size',fm(size),fm(size)],['thickness',fm(th)]]]+([['justify']+j] if j else [])]
    T.append(n); return n
def gline(x0,y0,x1,y1,layer,w=0.15,typ='solid'):
    n=['gr_line',['start',fm(x0),fm(y0)],['end',fm(x1),fm(y1)],['stroke',['width',fm(w)],['type',typ]],['layer',q(layer)],['uuid',U()]]
    T.append(n); return n
NEWGROUPS={}
def group(name,nodes): NEWGROUPS[name]=[kid(n,'uuid')[1] for n in nodes]
front=[x for x in offboard if lay(x)=='F.SilkS']; back=[x for x in offboard if lay(x)=='B.SilkS']
# board ID, front: FPGA-side strip top left, reading bottom to top
group('SILK_ID_FRONT',[gtext('${BOARD_NAME}',75.0,94.5,'F.SilkS',1.2,90,'left',knock=True),
     gtext('${COMPANY}',77.4,94.5,'F.SilkS',1.0,90,'left'),
     gtext('BENCH PROTOTYPE',79.4,94.5,'F.SilkS',1.0,90,'left'),
     gtext('NOT FOR USE ON PEOPLE',81.2,94.5,'F.SilkS',1.0,90,'left')])
log['front ID rebuilt (old items dropped)']=len(front)
# HV warning, front, under the HV triangle
group('SILK_HV_FRONT',[gtext('HIGH VOLTAGE ±110 V DC',122.5,175.4,'F.SilkS',1.0),gtext('DO NOT TOUCH WHEN POWERED',122.5,177.4,'F.SilkS',1.0)])
# board ID, back: old back block moved as a whole into the free back area above J4
DX,DY=119.0-307.8,63.0-74.0
for x in back:
    for c in x:
        if isinstance(c,list) and c[0] in('at','start','end'): c[1]=fm(fl(c[1])+DX); c[2]=fm(fl(c[2])+DY)
    if x[0]=='gr_poly':
        for p in kids(kid(x,'pts'),'xy'): p[1]=fm(fl(p[1])+DX); p[2]=fm(fl(p[2])+DY)
    if x[0]=='gr_text': stroke_font(x)
    T.append(x)
group('SILK_ID_BACK',back); log['back ID items moved']=len(back)
def padmap(ref):
    f=FP[ref]; a=kid(f,'at'); X,Y=fl(a[1]),fl(a[2]); r=math.radians(fl(a[3]) if len(a)>3 else 0); out={}
    for p in kids(f,'pad'):
        pa=kid(p,'at'); n=kid(p,'net'); px,py=fl(pa[1]),fl(pa[2])
        out[txt(p)]=(X+px*math.cos(r)+py*math.sin(r),Y-px*math.sin(r)+py*math.cos(r),txt(n) if n else '')
    return out
# J2 input range, front
group('SILK_J2',[gtext('VBAT 9-12.6 V',85.2,167.6,'F.SilkS',1.0,90)])
# J3 pin names, back: even pins in the column nearest the header, odd pins outside it
SHORT={'+3V3_FPGA':'3V3','GND':'GND','ADC_BUSY':'BUSY','ADC_RST':'RST','SPI_MISO':'MISO','SPI_CS_ADC_B':'CSADCB','SPI_CS_DAC':'CS_DAC',
       'ADC_CONVST':'CONVST','SPI_LDAC':'LDAC','SPI_CLR':'CLR','SPI_CS_ADC':'CS_ADC','FAULT_N':'FAULT','SPI_SCLK':'SCLK','SPI_MOSI':'MOSI','ENABLE':'ENABLE'}
j3=[]
for k,(x,y,n) in padmap('J3').items():
    nm=SHORT.get(n.split('/')[-1],'NC' if n.startswith('unconnected') else n.split('/')[-1][:7])
    j3.append(gtext(nm,81.0 if int(k)%2==0 else 86.6,y,'B.SilkS',0.8,0,'right'))   # right+mirror: runs towards +x from the anchor
j3+=[gtext('EVEN',81.0,103.2,'B.SilkS',0.8,0,'right'),gtext('ODD',86.6,103.2,'B.SilkS',0.8,0,'right'),gtext('J3 FPGA E1',81.0,101.6,'B.SilkS',0.8,0,'right'),
     gtext('RED PITAYA E1',85.6,120.9,'F.SilkS',1.0,90)]
group('SILK_J3_TABLE',j3)
# J4 pin names, back, right of the header
j4=[]
for k,(x,y,n) in padmap('J4').items():
    nm=n.split('/')[-1].replace('ISO_',''); nm={'CS_ADC_B':'CS_ADCB'}.get(nm,nm)
    j4.append(gtext(nm,109.0,y,'B.SilkS',0.8,0,'right'))
j4+=[gtext('J4 ISO TEST',109.0,99.7,'B.SilkS',0.8,0,'right'),gtext('SHUNT 14-15',109.0,141.6,'B.SilkS',0.8,0,'right'),gtext('= EN2 BYPASS',109.0,143.0,'B.SilkS',0.8,0,'right')]
group('SILK_J4_TABLE',j4)
# ------------------------------------------------------------------ 4. isolation barrier
bz=None
for z in kids(T,'zone'):
    nm=kid(z,'name'); nm=txt(nm) if nm else ''
    if not nm: continue
    pts=kid(kid(z,'polygon'),'pts')
    def setpts(P): pts[:]=['pts']+[['xy',fm(a),fm(b)] for a,b in P]
    if nm=='ISOLATION_BARRIER': setpts([(BX0,51.5),(BX1,51.5),(BX1,190.5),(BX0,190.5)]); bz=z
    if nm=='GND_FPGA_L2_L3': setpts([(72.5,52.5),(BX0,52.5),(BX0,189.5),(72.5,189.5)])
    if nm=='ISO_GND_L2_L3': setpts([(BX1,52.5),(236.5,52.5),(236.5,189.5),(BX1,189.5)])
    z[:]=[c for c in z if not(isinstance(c,list) and c and c[0]=='filled_polygon')]
assert bz is not None
# connected copper inside the band (pads of unconnected pins are allowed)
inband=[]
for f in kids(T,'footprint'):
    ref=fp_prop(f,'Reference'); a=kid(f,'at'); X,Y=fl(a[1]),fl(a[2]); r=math.radians(fl(a[3]) if len(a)>3 else 0)
    for p in kids(f,'pad'):
        n=kid(p,'net'); n=txt(n) if n else ''
        if not n or n.startswith('unconnected'): continue
        pa=kid(p,'at'); sz=kid(p,'size'); w,h=fl(sz[1]),fl(sz[2])
        if abs((fl(pa[3]) if len(pa)>3 else 0)%180-90)<1: w,h=h,w
        px=X+fl(pa[1])*math.cos(r)+fl(pa[2])*math.sin(r)
        if px+w/2>BX0 and px-w/2<BX1: inband.append((ref,txt(p),n,round(px,2)))
for s in kids(T,'segment')+kids(T,'via'):
    xs=[fl(kid(s,k)[1]) for k in('start','end','at') if kid(s,k)]
    if max(xs)>BX0 and min(xs)<BX1: inband.append(('copper',s[0],txt(kid(s,'net')),xs))
print('connected copper in the barrier band:',inband)
def blocked_y(xline,m=0.35):
    iv=[]
    for f in kids(T,'footprint'):
        a=kid(f,'at'); X,Y=fl(a[1]),fl(a[2]); r=math.radians(fl(a[3]) if len(a)>3 else 0)
        for p in kids(f,'pad'):
            pa=kid(p,'at'); sz=kid(p,'size'); w,h=fl(sz[1]),fl(sz[2])
            if abs((fl(pa[3]) if len(pa)>3 else 0)%180-90)<1: w,h=h,w
            px=X+fl(pa[1])*math.cos(r)+fl(pa[2])*math.sin(r); py=Y-fl(pa[1])*math.sin(r)+fl(pa[2])*math.cos(r)
            if abs(px-xline)<w/2+m: iv.append((py-h/2-m,py+h/2+m))
        cy=crt(f)
        if cy and cy[0]-m<xline<cy[2]+m: iv.append((cy[1]-m,cy[3]+m))
    return sorted(iv)
segs=[]
for xl in(BX0,BX1):
    y=53.0; free=[]
    for a,b in blocked_y(xl):
        if a>y: free.append((y,a))
        y=max(y,b)
    if y<189.0: free.append((y,189.0))
    for a,b in free:
        if b-a>1.0:
            for L in('F.SilkS','B.SilkS'): segs.append(gline(xl,a,xl,b,L,0.15,'dash'))
lab=[gtext('ISOLATION BARRIER 7 mm',(BX0+BX1)/2,73.0,'F.SilkS',1.2,90),gtext('ISOLATION BARRIER 7 mm',(BX0+BX1)/2,73.0,'B.SilkS',1.2,90)]
group('ISO_BARRIER_SILK',segs+lab)
# ------------------------------------------------------------------ 5. reference designators
def fpxf(f):
    a=kid(f,'at'); X,Y=fl(a[1]),fl(a[2]); r=math.radians(fl(a[3]) if len(a)>3 else 0); c,s=math.cos(r),math.sin(r)
    return X,Y,c,s,(lambda px,py:(X+px*c+py*s,Y-px*s+py*c))
OB=collections.defaultdict(list); LABELS=[]
def tbox(s,x,y,size,rot):
    W=len(s)*0.95*size+0.35+(0.5 if s in('POWER',) else 0); H=size*1.15+0.25
    if rot in(90,270): W,H=H,W
    return (x-W/2,y-H/2,x+W/2,y+H/2)
def add(side,r,kind,owner): OB[side].append((r[0],r[1],r[2],r[3],kind,owner))
CY={}
for f in kids(T,'footprint'):
    ref=fp_prop(f,'Reference'); X,Y,c,s,g=fpxf(f); CY[ref]=crt(f)
    if CY[ref] and CY[ref][0]==CY[ref][2]: CY[ref]=None
    for p in kids(f,'pad'):
        pa=kid(p,'at'); sz=kid(p,'size'); w,h=fl(sz[1]),fl(sz[2]); ang=(fl(pa[3]) if len(pa)>3 else 0)%180
        if abs(ang-90)<1: w,h=h,w
        elif ang%90>1: w=h=max(w,h)*1.42
        px,py=g(fl(pa[1]),fl(pa[2])); r=(px-w/2-0.1,py-h/2-0.1,px+w/2+0.1,py+h/2+0.1)
        L=str(kid(p,'layers'))
        for side in('F','B'):
            if (side+'.Cu') in L or '*.Cu' in L: add(side,r,'pad',ref)
    for t in kids(f,'fp_text'):
        tt=str(t[2]).strip('"')
        if 'SilkS' not in lay(t) or kid(t,'hide') is not None or tt=='${REFERENCE}': continue
        if tt=='${LABEL}': LABELS.append((ref,t)); continue
        ta=kid(t,'at'); gx,gy=g(fl(ta[1]),fl(ta[2])); rot=int(round(fl(ta[3]))) if len(ta)>3 else 0
        sz=fl(kid(kid(kid(t,'effects'),'font'),'size')[1]); add(lay(t)[0],tbox(tt,gx,gy,sz,rot%180),'gsilk',ref)
    for e in f:
        if not(isinstance(e,list) and e and str(e[0]).startswith('fp_') and e[0]!='fp_text'): continue
        L=lay(e)
        if 'SilkS' not in L: continue
        side=L[0]; st=kid(e,'stroke'); w=(fl(kid(st,'width')[1]) if st else 0.12)/2+0.1
        if e[0]=='fp_circle':
            cc=kid(e,'center'); ee=kid(e,'end'); rr=math.hypot(fl(ee[1])-fl(cc[1]),fl(ee[2])-fl(cc[2])); cx,cy=g(fl(cc[1]),fl(cc[2]))
            add(side,(cx-rr-w,cy-rr-w,cx+rr+w,cy+rr+w),'silk',ref); continue
        if e[0]=='fp_arc':
            P=[g(fl(kid(e,k)[1]),fl(kid(e,k)[2])) for k in('start','mid','end')]
            add(side,(min(p[0] for p in P)-w,min(p[1] for p in P)-w,max(p[0] for p in P)+w,max(p[1] for p in P)+w),'silk',ref); continue
        if e[0]=='fp_rect':
            s0,e0=kid(e,'start'),kid(e,'end'); P=[g(fl(s0[1]),fl(s0[2])),g(fl(e0[1]),fl(s0[2])),g(fl(e0[1]),fl(e0[2])),g(fl(s0[1]),fl(e0[2])),g(fl(s0[1]),fl(s0[2]))]
        elif e[0]=='fp_poly': P=[g(fl(q_[1]),fl(q_[2])) for q_ in kids(kid(e,'pts'),'xy')]; P.append(P[0])
        else: P=[g(fl(kid(e,k)[1]),fl(kid(e,k)[2])) for k in('start','end')]
        for a,b in zip(P,P[1:]):
            n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/1.0))
            for i in range(n):
                p0=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n); p1=(a[0]+(b[0]-a[0])*(i+1)/n,a[1]+(b[1]-a[1])*(i+1)/n)
                add(side,(min(p0[0],p1[0])-w,min(p0[1],p1[1])-w,max(p0[0],p1[0])+w,max(p0[1],p1[1])+w),'silk',ref)
def tbox(s,x,y,size,rot):
    W=len(s)*0.95*size+0.35+(0.5 if s in('POWER',) else 0); H=size*1.15+0.25
    if rot in(90,270): W,H=H,W
    return (x-W/2,y-H/2,x+W/2,y+H/2)
for x in T:
    if not(isinstance(x,list) and x and str(x[0]).startswith('gr_')) or 'SilkS' not in lay(x): continue
    side=lay(x)[0]
    if x[0]=='gr_text':
        a=kid(x,'at'); sz=fl(kid(kid(kid(x,'effects'),'font'),'size')[1]); rot=int(fl(a[3])) if len(a)>3 else 0
        jj=kid(kid(x,'effects'),'justify'); j=[str(v) for v in (jj[1:] if jj else [])]
        t=txt(x).replace('${BOARD_NAME}','STIM Rev 1 Channel').replace('${COMPANY}','UBC ELEC 491 - JY063')
        lines=t.split('\\n'); W=max(len(l) for l in lines)*0.82*sz+0.2; H=len(lines)*sz*1.6+0.2
        X,Y=fl(a[1]),fl(a[2]); mir='mirror' in j
        if rot in(90,270): r=(X-H/2,Y-W,X+H/2,Y) if 'left' in j else (X-H/2,Y-W/2,X+H/2,Y+W/2)
        elif ('left' in j)!=mir and ('left' in j or 'right' in j): r=(X,Y-H/2,X+W,Y+H/2)
        elif 'left' in j or 'right' in j: r=(X-W,Y-H/2,X,Y+H/2)
        else: r=(X-W/2,Y-H/2,X+W/2,Y+H/2)
        add(side,r,'gsilk','board')
    else:
        P=[(fl(c[1]),fl(c[2])) for c in x[1:] if isinstance(c,list) and c[0] in('start','end')] or [(fl(p[1]),fl(p[2])) for p in kids(kid(x,'pts'),'xy')]
        add(side,(min(p[0] for p in P)-0.2,min(p[1] for p in P)-0.2,max(p[0] for p in P)+0.2,max(p[1] for p in P)+0.2),'gsilk','board')
for r_ in('LOGO1','LOGO2'):
    X,Y=fl(kid(FP[r_],'at')[1]),fl(kid(FP[r_],'at')[2]); add('F',(X-3.5,Y-3.3,X+3.5,Y+3.3),'gsilk',r_)
CELL=4.0
def build(side):
    G=collections.defaultdict(list)
    for o in OB[side]:
        for i in range(int(o[0]//CELL),int(o[2]//CELL)+1):
            for j in range(int(o[1]//CELL),int(o[3]//CELL)+1): G[(i,j)].append(o)
    return G
GI={'F':build('F'),'B':build('B')}
PLACED=collections.defaultdict(list)
def hits(side,r):
    for i in range(int(r[0]//CELL),int(r[2]//CELL)+1):
        for j in range(int(r[1]//CELL),int(r[3]//CELL)+1):
            for o in GI[side][(i,j)]:
                if o[0]<r[2] and r[0]<o[2] and o[1]<r[3] and r[1]<o[3]: return True
    for o in PLACED[side]:
        if o[0]<r[2] and r[0]<o[2] and o[1]<r[3] and r[1]<o[3]: return True
    return r[0]<EDGE[0]+0.3 or r[1]<EDGE[1]+0.3 or r[2]>EDGE[2]-0.3 or r[3]>EDGE[3]-0.3
def cy_pen(r,own):
    n=0
    for k,b in CY.items():
        if k==own or b is None: continue
        if b[0]<r[2]-0.05 and r[0]<b[2]-0.05 and b[1]<r[3]-0.05 and r[1]<b[3]-0.05: n+=1
    return n
def candidates(ref,size,s_=None):
    s_=s_ or ref; b=CY[ref]; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2; cw,ch=b[2]-b[0],b[3]-b[1]; out=[]
    for rot in(0,90):
        x0,y0,x1,y1=tbox(s_,0,0,size,rot); tw,th=x1-x0,y1-y0
        for ring,gap in((0,0.05),(1,0.5),(2,1.2),(3,2.0),(4,3.0),(5,4.0),(6,5.0)):
            for side,pen in(('top',0),('bottom',0.15),('left',0.3),('right',0.3)):
                span=(cw if side in("top","bottom") else ch)/2+1.5+ring*0.5
                for k in range(-20,21):
                    o=k*0.25
                    if abs(o)>span: continue
                    if side=='top': x,y=cx+o,b[1]-gap-th/2
                    elif side=='bottom': x,y=cx+o,b[3]+gap+th/2
                    elif side=='left': x,y=b[0]-gap-tw/2,cy+o
                    else: x,y=b[2]+gap+tw/2,cy+o
                    cost=abs(o)*0.4+pen+ring*1.0+(0.6 if rot==90 else 0)
                    if rot==90 and side in('left','right') and ch>cw*1.3: cost-=0.45
                    out.append((cost,x,y,rot))
        if cw>tw+0.6 and ch>th+0.6 and cw*ch>16: out.append(((-0.5 if rot==0 else 0),cx,cy,rot))
    out.sort(); return out
def place(ref,shifts,size=0.8,node=None,s_=None):
    p=node if node is not None else reftext(FP[ref]); s_=s_ or ref
    if kid(p,'hide') is not None or CY.get(ref) is None: return None
    side=lay(p)[0]; best=None
    for cost,x,y,rot in candidates(ref,size,s_):
        if best is not None and cost>=best[0]: break
        ok=True; pen=0
        for dx,dy in shifts:
            r=tbox(s_,x+dx,y+dy,size,rot)
            if hits(side,r): ok=False; break
            pen+=cy_pen(r,ref)
        if not ok: continue
        c=cost+pen*3.0/len(shifts)
        if best is None or c<best[0]: best=(c,x,y,rot)
    return best
def write_ref(ref,x,y,rot,size=0.8,node=None,s_=None):
    p=node if node is not None else reftext(FP[ref]); s_=s_ or ref; X,Y,c,s,_=fpxf(FP[ref]); dx,dy=x-X,y-Y
    kid(p,'at')[1:]=[fm(dx*c-dy*s),fm(dx*s+dy*c),fm(rot)]
    e=kid(p,'effects'); e[:]=['effects',['font',['size',fm(size),fm(size)],['thickness','0.15']]]+([['justify','mirror']] if lay(p).startswith('B') else [])
    PLACED[lay(p)[0]].append(tbox(s_,x,y,size,rot))
ch=collections.defaultdict(dict)
for f in kids(T,'footprint'):
    sn=kid(f,'sheetname')
    if sn and txt(sn).startswith('/CH'): ch[txt(sn)[3]][tuple(txt(kid(f,'path')).strip('/').split('/')[-2:])]=fp_prop(f,'Reference')
a1=[k for k,r in ch['1'].items() if r=='U110'][0]
D={c:(fl(kid(FP[ch[c][a1]],'at')[1])-fl(kid(FP['U110'],'at')[1]),fl(kid(FP[ch[c][a1]],'at')[2])-fl(kid(FP['U110'],'at')[2])) for c in '1234'}
fail=[]
def area(r): b=CY.get(r); return 0 if b is None else (b[2]-b[0])*(b[3]-b[1])
# LED labels (${LABEL}: OUT EN per channel, POWER on D3): placed first, like the references
lab={ref:t for ref,t in LABELS}
for k in ch['1']:
    r1=ch['1'][k]
    if r1 not in lab: continue
    s1=fp_prop(FP[r1],'LABEL') or 'OUT EN'; bst=place(r1,[D[c] for c in '1234'],0.8,lab[r1],s1)
    if bst is None: fail.append(r1+' label'); continue
    _,x,y,rot=bst
    for c in '1234':
        rc=ch[c][k]
        if rc in lab: write_ref(rc,x+D[c][0],y+D[c][1],rot,0.8,lab[rc],s1); log['led labels']+=1
chrefs0={r for c in ch for r in ch[c].values()}
for r1,t in LABELS:
    if r1 in chrefs0: continue
    s1=fp_prop(FP[r1],'LABEL') or 'LABEL'; bst=place(r1,[(0,0)],0.8,t,s1)
    if bst is None: fail.append(r1+' label'); continue
    _,x,y,rot=bst; write_ref(r1,x,y,rot,0.8,t,s1); log['other labels']+=1
for k in sorted(ch['1'],key=lambda k:-area(ch['1'][k])):
    r1=ch['1'][k]; bst=place(r1,[D[c] for c in '1234'])
    if bst is None:
        if kid(reftext(FP[r1]),'hide') is None: fail.append(r1)
        continue
    _,x,y,rot=bst
    for c in '1234': write_ref(ch[c][k],x+D[c][0],y+D[c][1],rot)
    log['refs channel']+=4
chrefs={r for c in ch for r in ch[c].values()}
for ref in sorted([r for r in FP if r not in chrefs],key=lambda r:-area(r)):
    bst=place(ref,[(0,0)])
    if bst is None:
        if kid(reftext(FP[ref]),'hide') is None and CY.get(ref): fail.append(ref)
        continue
    _,x,y,rot=bst; write_ref(ref,x,y,rot); log['refs other']+=1
# ------------------------------------------------------------------ 6. groups for the new silk
for name,ids in NEWGROUPS.items(): T.append(['group',q(name),['uuid',U()],['members']+ids])
save(DST,T,tail)
print(dict(log)); print('refs with no clean spot (left where they were):',fail)
