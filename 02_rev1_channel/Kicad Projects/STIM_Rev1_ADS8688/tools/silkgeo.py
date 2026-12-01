"""silkgeo.py board.kicad_pcb geo.pkl : silkscreen placement model.
texts (all silk texts, new font metrics), footprints (pose, courtyard, pads), mask openings, silk graphics, board edge."""
import sys,math,pickle,re
sys.path.insert(0,'.')
from pcbio import *
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import affinity
f=float; S=lambda v:str(v).strip('"')
T,_=load(sys.argv[1])
CW,CH=0.84,1.10                         # JetBrains Mono (Bold): advance 600/1000 em x KiCad outline compensation 1.4; box height ~ cap height + margin
MASK=0.05
def rot(px,py,a):                       # KiCad: positive angle = counter-clockwise on screen (y down)
    t=math.radians(a); return (px*math.cos(t)+py*math.sin(t), -px*math.sin(t)+py*math.cos(t))
def tbox(x,y,ang,txt,h,just='',mirror=False):
    lines=txt.split('\\n'); w=CW*h*max(len(l) for l in lines); hh=CH*h+(len(lines)-1)*1.6*h
    j=just.split(); dx=0.0
    if 'left' in j: dx=w/2
    if 'right' in j: dx=-w/2
    if mirror: dx=-dx
    dy=0.0
    if 'top' in j: dy=hh/2
    if 'bottom' in j: dy=-hh/2
    b=box(-w/2+dx,-hh/2+dy,w/2+dx,hh/2+dy)
    b=affinity.rotate(b,-ang,origin=(0,0))      # shapely ccw in y-up; board is y-down -> negate
    return affinity.translate(b,x,y)
def font(n):
    e=kid(n,'effects'); fo=kid(e,'font') if e else None
    sz=kid(fo,'size') if fo else None; return f(sz[2]) if sz else 1.0
def just(n):
    e=kid(n,'effects'); j=kid(e,'justify') if e else None; return ' '.join(S(x) for x in j[1:]) if j else ''
def hidden(n):
    h=kid(n,'hide'); return bool(h and (len(h)==1 or S(h[1])=='yes'))
def silkside(l): return 'F' if l.startswith('F.') else 'B'
def geom(g,tf,lay):
    """graphic item -> shapely geometry (buffered by stroke), tf maps local->abs"""
    st=kid(g,'stroke'); w=f(kid(st,'width')[1]) if st and kid(st,'width') else 0.12
    fill=kid(g,'fill'); filled=bool(fill and S(fill[1]) in('yes','solid'))
    k=g[0].split('_')[1]
    if k=='line': return LineString([tf(f(kid(g,'start')[1]),f(kid(g,'start')[2])),tf(f(kid(g,'end')[1]),f(kid(g,'end')[2]))]).buffer(w/2)
    if k=='rect':
        a=(f(kid(g,'start')[1]),f(kid(g,'start')[2])); b=(f(kid(g,'end')[1]),f(kid(g,'end')[2]))
        p=[tf(*a),tf(b[0],a[1]),tf(*b),tf(a[0],b[1])]
        return Polygon(p).buffer(w/2) if filled else LineString(p+[p[0]]).buffer(w/2)
    if k=='circle':
        c=tf(f(kid(g,'center')[1]),f(kid(g,'center')[2])); e=tf(f(kid(g,'end')[1]),f(kid(g,'end')[2])); r=math.dist(c,e)
        return Point(c).buffer(r+w/2) if filled else Point(c).buffer(r+w/2).difference(Point(c).buffer(max(r-w/2,0)))
    if k=='arc':
        s=tf(f(kid(g,'start')[1]),f(kid(g,'start')[2])); m=tf(f(kid(g,'mid')[1]),f(kid(g,'mid')[2])); e=tf(f(kid(g,'end')[1]),f(kid(g,'end')[2]))
        return LineString([s,m,e]).buffer(w/2)
    if k=='poly':
        pts=[tf(f(q[1]),f(q[2])) for q in kids(kid(g,'pts'),'xy')]
        if len(pts)<3: return LineString(pts).buffer(w/2) if len(pts)>1 else None
        return Polygon(pts).buffer(w/2) if filled else LineString(pts+[pts[0]]).buffer(w/2)
    if k=='curve':
        pts=[tf(f(q[1]),f(q[2])) for q in kids(kid(g,'pts'),'xy')]; return LineString(pts).buffer(w/2)
    return None
TX=[];FP={};MK={'F':[],'B':[]};SG={'F':[],'B':[]};CRT={}
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); A=f(a[3]) if len(a)>3 else 0.0; ref=fp_prop(fp,'Reference')
    tf=lambda px,py,x0=x0,y0=y0,A=A:(lambda r:(x0+r[0],y0+r[1]))(rot(px,py,A))
    xs=[];ys=[]
    for k in('fp_line','fp_rect','fp_poly','fp_circle','fp_arc'):
        for g in kids(fp,k):
            ly=S(kid(g,'layer')[1]) if kid(g,'layer') else ''
            if 'CrtYd' in ly:
                for key in('start','end','mid'):
                    q=kid(g,key)
                    if q: xs.append(f(q[1])); ys.append(f(q[2]))
                if k=='fp_circle':
                    c=kid(g,'center'); e=kid(g,'end'); r=math.hypot(f(e[1])-f(c[1]),f(e[2])-f(c[2])); xs+=[f(c[1])-r,f(c[1])+r]; ys+=[f(c[2])-r,f(c[2])+r]
                if kid(g,'pts'):
                    for q in kids(kid(g,'pts'),'xy'): xs.append(f(q[1])); ys.append(f(q[2]))
            elif 'SilkS' in ly:
                gg=geom(g,tf,ly)
                if gg is not None and not gg.is_empty: SG[silkside(ly)].append((ref,gg))
    crt=Polygon([tf(min(xs),min(ys)),tf(max(xs),min(ys)),tf(max(xs),max(ys)),tf(min(xs),max(ys))]) if xs else None
    pads=[]
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); X,Y=tf(f(pa[1]),f(pa[2])); pang=f(pa[3]) if len(pa)>3 else 0.0; sz=kid(p,'size'); w,h=f(sz[1]),f(sz[2])
        lays=[S(v) for v in kid(p,'layers')[1:]]; sh=S(p[3]); th=S(p[2]) in('thru_hole','np_thru_hole')
        for side in('F','B'):
            if not('*.Mask' in lays or side+'.Mask' in lays): continue
            if sh=='circle': g=Point(X,Y).buffer(w/2+MASK)
            else:
                g=box(-w/2-MASK,-h/2-MASK,w/2+MASK,h/2+MASK); g=affinity.rotate(g,-pang,origin=(0,0)); g=affinity.translate(g,X,Y)
            MK[side].append((ref,g))
            if side=='F': pads.append(g)
    FP[ref]=dict(x=x0,y=y0,a=A,crt=crt,pads=unary_union(pads) if pads else None,lib=S(fp[1]),sheet=S(kid(fp,'sheetname')[1]) if kid(fp,'sheetname') else '')
    for p in kids(fp,'property')+kids(fp,'fp_text'):
        ly=kid(p,'layer')
        if not ly or 'SilkS' not in S(ly[1]): continue
        pa=kid(p,'at'); lx,ly_=f(pa[1]),f(pa[2]); ang=f(pa[3]) if len(pa)>3 else 0.0
        X,Y=tf(lx,ly_); kind=S(p[1]) if p[0]=='property' else 'fp_text:'+S(p[1]); txt=S(p[2]); h=font(p)
        txt2=re.sub(r'\$\{(\w+)\}',lambda m:(ref if m.group(1)=='REFERENCE' else fp_prop(fp,m.group(1)) or m.group(0)),txt)
        TX.append(dict(owner=ref,kind=kind,text=txt2,x=X,y=Y,ang=ang,h=h,just=just(p),side=silkside(S(ly[1])),hidden=hidden(p),
                       mirror='mirror' in just(p),movable=(kind=='Reference')))
for gi,g in enumerate(kids(T,'gr_text')):
    ly=kid(g,'layer')
    if not ly or 'SilkS' not in S(ly[1]): continue
    pa=kid(g,'at'); txt=S(g[1]); txt=txt.replace('${BOARD_NAME}','STIM Rev 1 Channel').replace('${COMPANY}','UBC ELEC 491 - JY063')
    TX.append(dict(owner='BOARD#%d'%gi,kind='gr_text',text=txt,x=f(pa[1]),y=f(pa[2]),ang=f(pa[3]) if len(pa)>3 else 0.0,h=font(g),just=just(g),
                   side=silkside(S(ly[1])),hidden=False,mirror='mirror' in just(g),movable=False))
for k in('gr_line','gr_rect','gr_poly','gr_circle','gr_arc'):
    for g in kids(T,k):
        ly=S(kid(g,'layer')[1]) if kid(g,'layer') else ''
        if 'SilkS' in ly:
            gg=geom(g,lambda x,y:(x,y),ly)
            if gg is not None: SG[silkside(ly)].append(('BOARD',gg))
# board edge -> polygon from Edge.Cuts outline (bbox of edge items, rounded corners ignored)
ex=[];ey=[]
for k in('gr_line','gr_rect','gr_arc','gr_poly'):
    for g in kids(T,k):
        if kid(g,'layer') and S(kid(g,'layer')[1])=='Edge.Cuts':
            for key in('start','end','mid'):
                q=kid(g,key)
                if q: ex.append(f(q[1])); ey.append(f(q[2]))
EDGE=box(min(ex),min(ey),max(ex),max(ey))
for t in TX: t['box']=tbox(t['x'],t['y'],t['ang'],t['text'],t['h'],t['just'],t['mirror'])
pickle.dump(dict(TX=TX,FP=FP,MK=MK,SG=SG,EDGE=EDGE,CW=CW,CH=CH),open(sys.argv[2],'wb'))
print('texts',len(TX),'visible',sum(1 for t in TX if not t['hidden']),'fps',len(FP),'mask',{k:len(v) for k,v in MK.items()},'silk graphics',{k:len(v) for k,v in SG.items()},'edge',EDGE.bounds)
