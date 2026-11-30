"""silkfix.py in out drc.json|- : (1) reference designators flagged by DRC (silk_overlap / silk_over_copper) are re-placed next to their part, clear of
exposed copper, other silk and other designators; (2) J3 / J4 bottom-side pin labels rewritten from the real pad nets, J4 column moved off the pads;
(3) isolation-barrier dashed lines regenerated (top: broken only where a part's courtyard crosses, bottom: continuous);
(4) banana-jack silk outside the board outline removed; (5) 3D models for U8 / U15 / U16."""
import sys,math,json,re,copy,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q,parse,dump
T,tail=load(sys.argv[1]); f=float
drc=json.load(open(sys.argv[3])) if len(sys.argv)>3 and sys.argv[3]!='-' else None
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
def pose(fp): a=kid(fp,'at'); return f(a[1]),f(a[2]),(f(a[3]) if len(a)>3 else 0.0)
def tb(fp,px,py):
    x0,y0,r=pose(fp); t=math.radians(r); return x0+px*math.cos(t)+py*math.sin(t),y0-px*math.sin(t)+py*math.cos(t)
def tl(fp,X,Y):
    x0,y0,r=pose(fp); t=math.radians(r); dx,dy=X-x0,Y-y0; return dx*math.cos(t)-dy*math.sin(t),dx*math.sin(t)+dy*math.cos(t)
FP={fp_prop(x,'Reference'):x for x in kids(T,'footprint')}
def refprop(fp): return [p for p in kids(fp,'property') if p[1]=='Reference'][0]
def hidden(p): h=kid(p,'hide'); return bool(h) and str(h[1])=='yes'
def tbox(cx,cy,n,size,ang,m=0.0):
    w=n*size*0.88+0.15; h=size*1.15
    if int(round(ang))%180: w,h=h,w
    return (cx-w/2-m,cy-h/2-m,cx+w/2+m,cy+h/2+m)
def refbox(fp,m=0.0):
    p=refprop(fp); a=kid(p,'at'); X,Y=tb(fp,f(a[1]),f(a[2])); s=f(kid(kid(kid(p,'effects'),'font'),'size')[1])
    return tbox(X,Y,len(str(p[2])),s,f(a[3]) if len(a)>3 else 0,m)
def padbox(fp,p):
    pa=kid(p,'at'); X,Y=tb(fp,f(pa[1]),f(pa[2])); s=kid(p,'size'); w,h=f(s[1]),f(s[2]); ang=f(pa[3]) if len(pa)>3 else 0
    if int(round(ang))%180: w,h=h,w
    return (X-w/2,Y-h/2,X+w/2,Y+h/2)
hit=lambda a,b:a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
# ---------- obstacles
copper=[]; silk=[]; bodies={}
for r,fp in FP.items():
    pb=[]
    for p in kids(fp,'pad'):
        L=' '.join(map(str,kid(p,'layers')[1:]))
        if 'F.Cu' in L or '*.Cu' in L or 'F.Mask' in L: b=padbox(fp,p); copper.append(b); pb.append(b)
    for g in fp:
        if isinstance(g,list) and g and g[0] in('fp_line','fp_rect','fp_circle','fp_poly','fp_arc') and kid(g,'layer') and 'F.SilkS' in str(kid(g,'layer')[1]):
            pts=[]
            if g[0]=='fp_poly': pts=[tb(fp,f(z[1]),f(z[2])) for z in kids(kid(g,'pts'),'xy')]
            elif g[0]=='fp_circle':
                c=kid(g,'center'); e=kid(g,'end'); rr=math.hypot(f(e[1])-f(c[1]),f(e[2])-f(c[2])); C=tb(fp,f(c[1]),f(c[2])); pts=[(C[0]-rr,C[1]-rr),(C[0]+rr,C[1]+rr)]
            else: pts=[tb(fp,f(kid(g,k)[1]),f(kid(g,k)[2])) for k in('start','end') if kid(g,k)]
            if g[0]=='fp_rect':
                (xa,ya),(xb,yb)=pts[0],pts[-1]; edges=[((xa,ya),(xb,ya)),((xb,ya),(xb,yb)),((xb,yb),(xa,yb)),((xa,yb),(xa,ya))]
            elif g[0] in('fp_line','fp_arc'): edges=[(pts[0],pts[-1])]
            else: edges=[]
            if edges:
              for (x1,y1),(x2,y2) in edges:
                n=max(1,int(math.hypot(x2-x1,y2-y1)/0.4))
                for i in range(n): 
                    a=(x1+(x2-x1)*i/n,y1+(y2-y1)*i/n); b=(x1+(x2-x1)*(i+1)/n,y1+(y2-y1)*(i+1)/n)
                    silk.append((r,(min(a[0],b[0])-0.1,min(a[1],b[1])-0.1,max(a[0],b[0])+0.1,max(a[1],b[1])+0.1)))
            elif pts: silk.append((r,(min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts))))
    if pb: bodies[r]=(min(b[0] for b in pb),min(b[1] for b in pb),max(b[2] for b in pb),max(b[3] for b in pb))
for x in T:
    if isinstance(x,list) and x and x[0]=='gr_text' and 'F.SilkS' in str(kid(x,'layer')[1]):
        a=kid(x,'at'); s=f(kid(kid(kid(x,'effects'),'font'),'size')[1]); txt=str(x[1]); L=len(txt)*s*0.9; ang=f(a[3]) if len(a)>3 else 0
        j=kid(kid(x,'effects'),'justify'); left=j is not None and 'left' in map(str,j)
        cx,cy=f(a[1]),f(a[2])
        if left: cx,cy=(cx,cy-L/2) if int(ang)%180 else (cx+L/2,cy)
        silk.append(('gr',tbox(cx,cy,len(txt),s,ang,0.1)))
    if isinstance(x,list) and x and x[0]=='gr_line' and 'F.SilkS' in str(kid(x,'layer')[1]):
        s,e=(f(kid(x,'start')[1]),f(kid(x,'start')[2])),(f(kid(x,'end')[1]),f(kid(x,'end')[2])); silk.append(('gr',(min(s[0],e[0])-.15,min(s[1],e[1])-.15,max(s[0],e[0])+.15,max(s[1],e[1])+.15)))
refs={r:refbox(fp) for r,fp in FP.items() if not hidden(refprop(fp)) and 'F.SilkS' in str(kid(refprop(fp),'layer')[1])}
# ---------- (1) designators
todo=set()
if drc:
    for v in drc['violations']:
        if v['type'] in('silk_overlap','silk_over_copper'):
            for i in v['items']:
                m=re.match(r'Reference field of (\w+)',i['description'])
                if m: todo.add(m.group(1))
moved=[];fail=[]
def free(b,me):
    if not(72.6<b[0] and b[2]<236.4 and 52.6<b[1] and b[3]<189.4): return False
    if any(hit(b,c) for c in copper): return False
    if any(hit(b,s) for r,s in silk if r!=me) : return False
    if any(hit(b,s) for r,s in silk if r==me and (s[2]-s[0])*(s[3]-s[1])<4): return False
    if any(hit(b,o) for r,o in refs.items() if r!=me): return False
    return True
for r in sorted(todo, key=lambda r:(bodies.get(r,(0,0,0,0))[2]-bodies.get(r,(0,0,0,0))[0])):
    fp=FP[r]; p=refprop(fp); a=kid(p,'at'); s=f(kid(kid(kid(p,'effects'),'font'),'size')[1]); n=len(r); bd=bodies[r]; cx,cy=(bd[0]+bd[2])/2,(bd[1]+bd[3])/2
    cur=refbox(fp,0.12)
    if free(cur,r): continue
    best=None
    for ang in (0,90):
        w=n*s*0.88+0.15; h=s*1.15
        if ang: w,h=h,w
        for d in [0.35+0.25*k for k in range(0,14)]:
            for side,(X,Y) in {'N':(cx,bd[1]-d-h/2),'S':(cx,bd[3]+d+h/2),'W':(bd[0]-d-w/2,cy),'E':(bd[2]+d+w/2,cy)}.items():
                for sh in (0,0.5,-0.5,1.0,-1.0,1.5,-1.5):
                    XX,YY=(X+sh,Y) if side in 'NS' else (X,Y+sh)
                    b=tbox(XX,YY,n,s,ang,0.12)
                    if free(b,r):
                        cost=d+abs(sh)*0.6+(0.4 if ang else 0)
                        if best is None or cost<best[0]: best=(cost,XX,YY,ang)
            if best and best[0]<d: break
    if best:
        _,X,Y,ang=best; lx,ly=tl(fp,X,Y); a[1:]=[fm(lx),fm(ly),fm(ang)]; refs[r]=tbox(X,Y,n,s,ang); moved.append(r)
        rc=kid(p,'render_cache')
        if rc: p.remove(rc)
    else: fail.append(r)
print('designators flagged',len(todo),'moved',len(moved),'no free spot',fail)
# ---------- (2) J3 / J4 bottom labels
def short(n):
    n=n.split('/')[-1]
    if n.startswith('unconnected'): return 'NC'
    n=n.replace('ISO_','').replace('SPI_','').replace('ADC_CONVST','CONVST').replace('ADC_BUSY','BUSY').replace('+3V3_FPGA','3V3').replace('CS_ADC_B','CS_ADCB')
    return n
pins={}
for r in('J3','J4'):
    for p in kids(FP[r],'pad'):
        pa=kid(p,'at'); X,Y=tb(FP[r],f(pa[1]),f(pa[2])); pins[(r,round(X,2),round(Y,2))]=short(nm(p))
nl=0
for x in T:
    if isinstance(x,list) and x and x[0]=='gr_text' and 'B.SilkS' in str(kid(x,'layer')[1]):
        a=kid(x,'at'); X,Y=f(a[1]),f(a[2]); new=None
        if abs(X-109)<0.01:
            new=pins.get(('J4',108.5,round(Y,2)))
            a[1]=fm(109.9)
        elif abs(X-81)<0.01: new=pins.get(('J3',79.69,round(Y,2)))
        elif abs(X-86.6)<0.01: new=pins.get(('J3',77.15,round(Y,2)))
        if new and str(x[1])!=new:
            x[1]=q(new); nl+=1
            rc=kid(x,'render_cache')
            if rc: x.remove(rc)
        elif abs(X-109)<0.01 or abs(f(a[1])-109.9)<0.01:
            rc=kid(x,'render_cache')
            if rc: x.remove(rc)
print('pin labels rewritten',nl)
# ---------- (3) barrier lines
old=[x for x in T if isinstance(x,list) and x and x[0]=='gr_line' and 'SilkS' in str(kid(x,'layer')[1]) and abs(f(kid(x,'start')[1])-f(kid(x,'end')[1]))<1e-6 and round(f(kid(x,'start')[1]),1) in(92.1,99.1)]
tmpl={ 'F.SilkS':[x for x in old if 'F.SilkS' in str(kid(x,'layer')[1])][0], 'B.SilkS':[x for x in old if 'B.SilkS' in str(kid(x,'layer')[1])][0]}
idx=T.index(old[0])
for x in old: T.remove(x)
court=[]; THT={r for r,fp in FP.items() if any('thru_hole' in str(p[2]) for p in kids(fp,'pad'))}
for r,fp in FP.items():
    pts=[]
    for g in fp:
        if isinstance(g,list) and g and g[0].startswith('fp_') and kid(g,'layer') and 'F.CrtYd' in str(kid(g,'layer')[1]):
            if g[0]=='fp_poly': pts+=[tb(fp,f(z[1]),f(z[2])) for z in kids(kid(g,'pts'),'xy')]
            elif g[0]=='fp_circle':
                c=kid(g,'center'); e=kid(g,'end'); rr=math.hypot(f(e[1])-f(c[1]),f(e[2])-f(c[2])); C=tb(fp,f(c[1]),f(c[2])); pts+=[(C[0]-rr,C[1]-rr),(C[0]+rr,C[1]+rr)]
            else: pts+=[tb(fp,f(kid(g,k)[1]),f(kid(g,k)[2])) for k in('start','end') if kid(g,k)]
    if pts: court.append((r,min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)))
new=[]
for L in('F.SilkS','B.SilkS'):
    for X in(92.1,99.1):
        gaps=sorted((c[2]-0.4,c[4]+0.4,c[0]) for c in court if c[1]<X<c[3] and (L=='F.SilkS' or c[0] in THT))
        y=53.0
        for g0,g1,r in gaps:
            if g0-y>1.0: new.append((L,X,y,g0))
            y=max(y,g1)
        if 189.0-y>1.0: new.append((L,X,y,189.0))
        if L=='F.SilkS': print('  top barrier line x',X,'breaks at',[(g[2],round(g[0],1),round(g[1],1)) for g in gaps])
for k,(L,X,y0,y1) in enumerate(new):
    n=copy.deepcopy(tmpl[L]); kid(n,'start')[1:3]=[fm(X),fm(y0)]; kid(n,'end')[1:3]=[fm(X),fm(y1)]; kid(n,'uuid')[1]=q(str(uuid.uuid4())); T.insert(idx+k,n)
print('barrier lines',len(old),'->',len(new))
# ---------- (4) jack silk outside the outline
nj=0
for r in('J105','J205','J305','J405','J6'):
    fp=FP[r]
    for g in [g for g in fp if isinstance(g,list) and g and g[0]=='fp_line' and kid(g,'layer') and 'F.SilkS' in str(kid(g,'layer')[1])]:
        P=[tb(fp,f(kid(g,k)[1]),f(kid(g,k)[2])) for k in('start','end')]
        if max(p[0] for p in P)>236.4: fp.remove(g); nj+=1
print('jack silk segments outside the board removed',nj)
# ---------- (5) 3D models
for r,mdl in (('U8','QFN-40-1EP_6x6mm_P0.5mm_EP4.6x4.6mm.step'),('U15','LQFP-64_10x10mm_P0.5mm.step'),('U16','LQFP-64_10x10mm_P0.5mm.step')):
    fp=FP[r]
    for m in kids(fp,'model'): fp.remove(m)
    fp.append(parse('(model "${KIPRJMOD}/lib/3d_models/%s" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'%mdl))
save(sys.argv[2],T,tail)
