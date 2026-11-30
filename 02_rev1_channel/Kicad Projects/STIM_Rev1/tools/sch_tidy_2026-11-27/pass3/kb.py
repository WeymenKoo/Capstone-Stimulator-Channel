"""Schematic builder helpers: everything in grid units (1 gu = 1.27 mm)."""
import uuid, copy, re
from ksx import *
from kpins import *
G=1.27
def mm(g):
    return ('%.4f'%round(g*G,4)).rstrip('0').rstrip('.')
def fm(v):
    return ('%.4f'%round(v,4)).rstrip('0').rstrip('.')
def U(): return q(str(uuid.uuid4()))
def font(): return ['font',['face',q('JetBrains Mono')],['size','1.27','1.27']]
def load_nets(path):
    d=parse(open(path).read()); p2n={}
    for n in kids(kid(d,'nets'),'net'):
        name=str(kid(n,'name')[1])
        for nd in kids(n,'node'): p2n[(str(kid(nd,'ref')[1]),str(kid(nd,'pin')[1]))]=name
    return p2n
def short(name): return name.split('/')[-1]
class Sheet:
    def __init__(s,path):
        s.path=path; s.t=parse(open(path).read()); s.L=libpins(s.t); s.syms={}
        for x in kids(s.t,'symbol'): s.syms[str(prop(x,'Reference')[2])]=x
        s.h={}
        for x in kids(s.t,'hierarchical_label'): s.h.setdefault(str(x[1]),[]).append(x)
        s.hused=set(); s.stats={'wires':0}
    def strip(s,kinds):
        s.t[:]=[x for x in s.t if not(isinstance(x,list) and x and x[0] in kinds)]
        if 'label' in kinds:                     # repeated port labels from an earlier build: keep one per name
            extra=[n for v in s.h.values() for n in v[1:]]
            s.t[:]=[x for x in s.t if not any(x is e for e in extra)]
            for k_ in s.h: s.h[k_]=s.h[k_][:1]
    def add(s,node): s.t.append(node)
    def remove_sym(s,ref):
        n=s.syms.pop(ref); s.t[:]=[x for x in s.t if x is not n]
    def place(s,ref,gx,gy):
        sym=s.syms[ref]; a=kid(sym,'at'); ox,oy=float(a[1]),float(a[2]); nx,ny=gx*G,gy*G
        a[1]=mm(gx); a[2]=mm(gy)
        for p in kids(sym,'property'):
            pa=kid(p,'at'); pa[1]=fm(float(pa[1])+nx-ox); pa[2]=fm(float(pa[2])+ny-oy)
    def ptext(s,ref,name,gx,gy,just=None):
        p=prop(s.syms[ref],name); pa=kid(p,'at'); pa[1]=mm(gx); pa[2]=mm(gy)
        if len(pa)>3: pa[3]='0'
        eff=kid(p,'effects'); eff[:]=[x for x in eff if not(isinstance(x,list) and x[0]=='justify')]
        if just: eff.append(['justify']+just.split())
    def unhide(s,ref,name):
        p=prop(s.syms[ref],name); p[:]=[x for x in p if not(isinstance(x,list) and x[0]=='hide')]
    def pin(s,ref,num):
        sym=s.syms[ref]; lid=kid(sym,'lib_id')[1]; a=kid(sym,'at'); m=kid(sym,'mirror'); m=m[1] if m else None
        unit=int(kid(sym,'unit')[1])
        for u in (unit,0):
            d=s.L[lid].get(u,{})
            if str(num) in d:
                x,y,ang,nm=d[str(num)]; dx,dy=xf(x,y,a[3],m)
                gx=(float(a[1])+dx)/G; gy=(float(a[2])+dy)/G
                assert abs(gx-round(gx))<1e-4 and abs(gy-round(gy))<1e-4,('off grid',ref,num,gx,gy)
                return (round(gx),round(gy))
        raise KeyError((ref,num))
    def wire(s,*pts):
        for a,b in zip(pts,pts[1:]):
            assert a!=b and (a[0]==b[0] or a[1]==b[1]),('bad wire',a,b)
            s.add(['wire',['pts',['xy',mm(a[0]),mm(a[1])],['xy',mm(b[0]),mm(b[1])]],['stroke',['width','0'],['type','default']],['uuid',U()]])
            s.stats['wires']+=1
    def junction(s,p):
        s.add(['junction',['at',mm(p[0]),mm(p[1])],['diameter','0'],['color','0','0','0','0'],['uuid',U()]])
    def nc(s,p): s.add(['no_connect',['at',mm(p[0]),mm(p[1])],['uuid',U()]])
    def label(s,name,p,side):
        ang,j=('180','right bottom') if side=='L' else ('0','left bottom')
        s.add(['label',q(name),['at',mm(p[0]),mm(p[1]),ang],['effects',font(),['justify']+j.split()],['uuid',U()]])
    def hlabel(s,name,p,side):
        n=s.h[name][0]; assert name not in s.hused; s.hused.add(name)
        a=kid(n,'at'); a[1]=mm(p[0]); a[2]=mm(p[1]); a[3]='180' if side=='L' else '0'
        eff=kid(n,'effects'); eff[:]=[x for x in eff if not(isinstance(x,list) and x[0]=='justify')]
        eff.append(['justify','right' if side=='L' else 'left'])
    def anylabel(s,name,p,side):
        if name in s.h and name not in s.hused: s.hlabel(name,p,side)
        elif name in s.h:                       # same port again: repeat the hierarchical label so a column reads as one kind
            n=copy.deepcopy(s.h[name][0]); kid(n,'uuid')[1]=U(); a=kid(n,'at'); a[1]=mm(p[0]); a[2]=mm(p[1]); a[3]='180' if side=='L' else '0'
            eff=kid(n,'effects'); eff[:]=[x for x in eff if not(isinstance(x,list) and x[0]=='justify')]; eff.append(['justify','right' if side=='L' else 'left']); s.add(n)
        else: s.label(name,p,side)
    def rect(s,x1,y1,x2,y2):
        s.add(['rectangle',['start',mm(x1),mm(y1)],['end',mm(x2),mm(y2)],['stroke',['width','1'],['type','solid'],['color','72','72','72','1']],['fill',['type','none']],['uuid',U()]])
    def caption(s,txt,x,y):
        s.add(['text',q(txt),['exclude_from_sim','no'],['at',mm(x),mm(y),'0'],['effects',['font',['face',q('JetBrains Mono')],['size','2.54','2.54'],['thickness','0.508'],['bold','yes'],['italic','yes'],['color','162','22','34','1']],['justify','left','bottom']],['uuid',U()]])
    def note(s,txt,x,y):
        s.add(['text',q(txt),['exclude_from_sim','no'],['at',mm(x),mm(y),'0'],['effects',['font',['face',q('JetBrains Mono')],['size','1.27','1.27'],['thickness','0.254'],['bold','no'],['italic','no'],['color','0','0','0','1']],['justify','left']],['uuid',U()]])
    def clone_sym(s,src,newref):
        n=copy.deepcopy(s.syms[src])
        for x in n:
            if isinstance(x,list) and x[0]=='uuid': x[1]=U()
            if isinstance(x,list) and x[0]=='pin':
                for y in x:
                    if isinstance(y,list) and y[0]=='uuid': y[1]=U()
        prop(n,'Reference')[2]=q(newref)
        for pth in kids(kid(kid(n,'instances'),'project'),'path'): kid(pth,'reference')[1]=q(newref)
        s.syms[newref]=n; s.add(n); return newref
    def pwr_pool(s):
        pool={}
        for r,n in s.syms.items():
            if r.startswith('#'): pool.setdefault(str(prop(n,'Value')[2]),[]).append(r)
        for v in pool.values(): v.sort()
        s.pool=pool; s._newpwr=s._free_pwr()
    def _free_pwr(s):
        import glob,os,re
        nums=[int(m) for f in glob.glob(os.path.join(os.path.dirname(s.path),'*.kicad_sch')) for m in re.findall(r'\(reference "#PWR0*(\d+)"',open(f).read())]
        return max(nums+[0])+1
    def pwr(s,value,p,rot=0):
        if s.pool.get(value): r=s.pool[value].pop(0)
        else:
            src=[r for r,n in s.syms.items() if r.startswith('#') and str(prop(n,'Value')[2])==value][0]
            r=s.clone_sym(src,'#PWR%05d'%s._newpwr); s._newpwr+=1
        kid(s.syms[r],'at')[3]=str(rot); s.place(r,p[0],p[1])
        if value!='PWR_FLAG':
            down=(rot==180) or value in('GND','ISO_GND')
            s.ptext(r,'Value',p[0],p[1]+(3.39 if down else -2.83))
        return r
    def drop_unused_pwr(s):
        for v,rs in s.pool.items():
            for r in rs: s.remove_sym(r)
            s.pool[v]=[]
    def save(s,path=None):
        open(path or s.path,'w').write(dump(s.t)+'\n')

# ---------------------------------------------------------------- cell helpers (added for the full rollout)
def setrot(S,ref,rot): kid(S.syms[ref],'at')[3]=str(rot)
def poly_rail(S,pts_x,y):
    xs=sorted(set(pts_x))
    S.wire(*[(x,y) for x in xs])
    return xs
def shelf(S,net,u,pins,ry,dirx,caps,gnd='ISO_GND',first=None,pitch=18,sym=None,ser=None,label=None,flag=None,symdown=False,bar=False):
    """Decoupling shelf: risers from adjacent IC pins to a rail at y=ry, caps hang from the rail as rungs.
    sym: power symbol value drawn on the riser nearest the caps.  ser=(Rref, supply): series R + supply symbol at the far end.
    symdown: negative rail below the part, symbols point down."""
    P=sorted(S.pin(u,p) for p in pins); rail=net(u,pins[0])
    for p in pins: assert net(u,p)==rail,(u,p)
    xr=P[0][0] if dirx<0 else P[-1][0]                       # riser nearest the caps
    if first is None: first=19 if dirx<0 else 8
    xs=[xr] if bar else [p[0] for p in P]; xc=[]
    for i,c in enumerate(caps):
        x=xr+dirx*(first+pitch*i); xc.append(x)
        assert net(c,1)==rail and net(c,2)==gnd,(c,rail)
        S.place(c,x,ry+3); assert S.pin(c,1)==(x,ry)
        S.ptext(c,'Reference',x+2.5,ry+2,'left'); S.ptext(c,'Value',x+2.5,ry+4,'left'); S.unhide(c,'Value')
        S.pwr(gnd,(x,ry+6))
    xe=None
    if ser:
        r,sup=ser; xe=(xc[-1] if xc else xr)+dirx*(19 if dirx>0 else 8)
        assert net(r,2)==rail and net(r,1)==sup,(r,)
        if symdown:
            setrot(S,r,180); S.place(r,xe,ry+3); assert S.pin(r,2)==(xe,ry); S.pwr(sup,(xe,ry+6),rot=180)
            S.ptext(r,'Reference',xe+1.5,ry+2,'right'); S.ptext(r,'Value',xe+1.5,ry+4,'right')
        else:
            setrot(S,r,0); S.place(r,xe,ry-3); assert S.pin(r,2)==(xe,ry); S.pwr(sup,(xe,ry-6))
            S.ptext(r,'Reference',xe+1.5,ry-4,'left'); S.ptext(r,'Value',xe+1.5,ry-2,'left')
    allx=xs+xc+([xe] if xe is not None else [])
    xf_=None
    if flag:
        xf_=xe if xe is not None else (xc[-1] if xc else xr); S.pwr('PWR_FLAG',(xf_,ry),rot=0 if symdown else 180); S.junction((xf_,ry))
    xs_all=poly_rail(S,allx,ry)
    if bar:
        if len(P)>1: S.wire(*P); S.junction((xr,P[0][1]))
        S.wire((xr,P[0][1]),(xr,ry))
    else:
        for p in P: S.wire(p,(p[0],ry))
    ends={xs_all[0],xs_all[-1]}
    for x in xs_all:
        if x not in ends: S.junction((x,ry))
    if sym:
        d=2 if symdown else -2
        xs_=xr if (bar or len(P)==1) else (P[-1][0] if dirx<0 else P[0][0])     # several risers: use the corner one, so no 4-way junction
        S.wire((xs_,ry),(xs_,ry+d)); S.pwr(sym,(xs_,ry+d),rot=180 if symdown else 0)
        if xs_ in ends: S.junction((xs_,ry))
    if label:
        S.label(label,(xr+dirx*2,ry),'R' if dirx>0 else 'L')
    return xs_all
def gndbar(S,net,u,pins,gnd='ISO_GND',drop=2):
    """Adjacent bottom pins on one ground: one bar at the pin ends, one symbol."""
    P=sorted(S.pin(u,p) for p in pins)
    for p in pins: assert net(u,p)==gnd,(u,p,net(u,p))
    y=P[0][1]; assert all(p[1]==y for p in P)
    m=P[len(P)//2] if len(P)%2 else ((P[len(P)//2-1][0]+P[len(P)//2][0])//2,y)
    pts=sorted(set(P+[m]))
    if len(pts)>1: S.wire(*pts)
    S.wire(m,(m[0],y+drop)); S.pwr(gnd,(m[0],y+drop))
    if len(P)>1: S.junction(m)
def stub(S,net,ref,pin,side,n=4,hier=True):
    p=S.pin(ref,pin); e=(p[0]-n,p[1]) if side=='L' else (p[0]+n,p[1]); S.wire(p,e)
    (S.anylabel if hier else S.label)(net(ref,pin),e,side); return e
def tmpl(src_sheet_path):
    P=parse(open(src_sheet_path).read())
    return dict(rect=kids(P,'rectangle')[0],cap=[x for x in kids(P,'text') if str(x[1]).startswith('B  ')][0],note=[x for x in kids(P,'text') if kid(kid(kid(x,'effects'),'font'),'size')[1]=='1.27'][0],title=[x for x in kids(P,'text') if kid(kid(kid(x,'effects'),'font'),'size')[1]=='7'][0])
def add_rect(S,T,x1,y1,x2,y2):
    n=copy.deepcopy(T['rect']); kid(n,'start')[1:]=[mm(x1),mm(y1)]; kid(n,'end')[1:]=[mm(x2),mm(y2)]; kid(n,'uuid')[1]=U(); S.add(n)
def add_text(S,T,kind,txt,x,y):
    n=copy.deepcopy(T[kind]); n[1]=q(txt); kid(n,'at')[1:3]=[mm(x),mm(y)]; kid(n,'uuid')[1]=U()
    if kind=='note':
        e=kid(n,'effects'); e[:]=[z for z in e if not(isinstance(z,list) and z[0]=='justify')]+[['justify','left']]
    S.add(n); return n

RENAME={**{'I_SENSE%d'%i:'I_MON%d'%i for i in range(1,5)},'ISO_ENABLE':'ISO_EN_CH1'}
def netfn(p2n):
    def net(ref,pin):
        n=short(p2n[(ref,str(pin))]); return RENAME.get(n,n)
    return net
def region_pool(S,inreg,start):
    S.pool={}
    for r,n in list(S.syms.items()):
        a=kid(n,'at')
        if r.startswith('#') and inreg(float(a[1])/G,float(a[2])/G): S.pool.setdefault(str(prop(n,'Value')[2]),[]).append(r)
    S._newpwr=max(start,S._free_pwr())
def strip_region(S,inreg,kinds=('wire','junction','label','no_connect')):
    def pos(n):
        a=kid(n,'at')
        if a is None: a=kids(kid(n,'pts'),'xy')[0]
        return float(a[1])/G,float(a[2])/G
    S.t[:]=[x for x in S.t if not(isinstance(x,list) and x and x[0] in kinds and inreg(*pos(x)))]

# ---------------------------------------------------------------- block-diagram helpers (cover and channel pages)
COL=dict(PUR=('110','40','170'),MAG=('200','0','160'),BLU=('0','100','200'),ORG=('230','120','0'),RED=('200','30','30'))
def cwire(S,col,*pts):
    for a,b in zip(pts,pts[1:]):
        assert a!=b and (a[0]==b[0] or a[1]==b[1]),(a,b)
        S.add(['wire',['pts',['xy',mm(a[0]),mm(a[1])],['xy',mm(b[0]),mm(b[1])]],['stroke',['width','0.3'],['type','default'],['color',*col,'1']],['uuid',U()]])
def arrowhead(S,col,tip,d):
    x,y=tip; dx,dy=d; L,W=1.57,0.63
    pts=[(x,y),(x-dx*L-dy*W,y-dy*L-dx*W),(x-dx*L+dy*W,y-dy*L+dx*W),(x,y)]
    S.add(['polyline',['pts']+[['xy',fm(px*G),fm(py*G)] for px,py in pts],['stroke',['width','0.1'],['type','solid'],['color',*col,'1']],['fill',['type','color'],['color',*col,'1']],['uuid',U()]])
def setsheet(S,PINS,s,key,x,y,w,h,pins):
    kid(s,'at')[1:]=[mm(x),mm(y)]; kid(s,'size')[1:]=[mm(w),mm(h)]
    for p in kids(s,'property'):
        a=kid(p,'at')
        if p[1]=='Sheetname': a[1:3]=[mm(x),fm(y*G-1.08)]
        if p[1]=='Sheetfile': a[1:3]=[mm(x),fm((y+h)*G+0.6)]
    have={str(p[1]):p for p in kids(s,'pin')}; assert set(have)==set(pins),(key,set(have)^set(pins))
    for n,(side,c) in pins.items():
        p=have[n]; a=kid(p,'at'); eff=kid(p,'effects'); eff[:]=[z for z in eff if not(isinstance(z,list) and z[0]=='justify')]
        if side=='L': pos=(x,c); a[1:]=[mm(x),mm(c),'180']; eff.append(['justify','left'])
        if side=='R': pos=(x+w,c); a[1:]=[mm(x+w),mm(c),'0']; eff.append(['justify','right'])
        if side=='B': pos=(c,y+h); a[1:]=[mm(c),mm(y+h),'270']; eff.append(['justify','left'])
        PINS[(key,n)]=pos
def color_text(S,tpl,txt,x,y,col,size='1.27'):
    n=copy.deepcopy(tpl); n[1]=q(txt); kid(n,'at')[1:3]=[mm(x),fm(y*G)]; kid(n,'uuid')[1]=U()
    f=kid(kid(n,'effects'),'font'); kid(f,'size')[1:]=[size,size]; kid(f,'color')[1:4]=list(col); S.add(n); return n
def make_conn(src,n,name):
    """Single-row connector lib symbol with n pins from any Conn_01xNN node."""
    s=copy.deepcopy(src); s[1]=q(name); base=name.split(':')[-1]
    prop(s,'Value')[2]=q(base); top=2.54*((n-1)//2)
    kid(prop(s,'Reference'),'at')[1:3]=['0',fm(top+2.54)]; kid(prop(s,'Value'),'at')[1:3]=['0',fm(top-2.54*n-2.54)]
    import re as _re
    prop(s,'Description')[2]=q(_re.sub(r'01x\d+','01x%02d'%n,str(prop(s,'Description')[2])))
    u=kid(s,'symbol'); u[1]=q(base+'_1_1'); rs=kids(u,'rectangle'); ps=kids(u,'pin'); body,small,pt=rs[0],rs[1],ps[0]
    u[:]=[u[0],u[1]]
    b=copy.deepcopy(body); kid(b,'start')[1:]=['-1.27',fm(top+1.27)]; kid(b,'end')[1:]=['1.27',fm(top-2.54*(n-1)-1.27)]; u.append(b)
    for i in range(n):
        y=top-2.54*i; r=copy.deepcopy(small); kid(r,'start')[1:]=['-1.27',fm(y+0.127)]; kid(r,'end')[1:]=['0',fm(y-0.127)]; u.append(r)
    for i in range(n):
        y=top-2.54*i; p=copy.deepcopy(pt); kid(p,'at')[1:]=['-5.08',fm(y),'0']; kid(p,'name')[1]=q('Pin_%d'%(i+1)); kid(p,'number')[1]=q(str(i+1)); u.append(p)
    return s
