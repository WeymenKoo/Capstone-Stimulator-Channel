"""rep_adc.py in out : copy the U15 (ADC A) cell to U16 (ADC B): poses of C64..C72 -> C73..C81, and the cell copper
(segments, vias, zones, teardrops on +5V, +3V3, ISO_GND, ADCA_*) shifted by U16-U15, ADCA_* -> ADCB_*."""
import sys,math,copy,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q
T,tail=load(sys.argv[1]); f=float
PRE='/[22] Interface - ADC (2 x AD7606B)/'
MAP={'U15':'U16','C64':'C73','C65':'C74','C66':'C75','C67':'C76','C68':'C77','C69':'C78','C70':'C79','C71':'C80','C72':'C81'}
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
lay=lambda x:' '.join(str(v).strip('"') for v in (kid(x,'layer') or kid(x,'layers') or ['',''])[1:])
fps={fp_prop(x,'Reference'):x for x in kids(T,'footprint')}
def pose(fp): a=kid(fp,'at'); return f(a[1]),f(a[2]),(f(a[3]) if len(a)>3 else 0.0)
def padinfo(fp):
    x0,y0,r=pose(fp); r=math.radians(r); out=[]
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); px,py=f(pa[1]),f(pa[2]); s=kid(p,'size')
        out.append((x0+px*math.cos(r)+py*math.sin(r),y0-px*math.sin(r)+py*math.cos(r),max(f(s[1]),f(s[2]))/2,nm(p)))
    return out
def pts(x):
    if x[0]=='via': a=kid(x,'at'); return [(f(a[1]),f(a[2]))]
    if x[0]=='segment': return [(f(kid(x,k)[1]),f(kid(x,k)[2])) for k in('start','end')]
    if x[0]=='arc': return [(f(kid(x,k)[1]),f(kid(x,k)[2])) for k in('start','mid','end')]
    return [(f(p[1]),f(p[2])) for p in kids(kid(kid(x,'polygon'),'pts'),'xy')]
ax,ay,_=pose(fps['U15']); bx,by,_=pose(fps['U16']); DX,DY=bx-ax,by-ay
pads=[p for r in MAP for p in padinfo(fps[r])]; nets={p[3] for p in pads if p[3] and not p[3].startswith('unconnected')}
CELL={n for n in nets if n in('+5V','+3V3','ISO_GND') or n.startswith(PRE+'ADCA_')}
nmap=lambda n:n.replace(PRE+'ADCA_',PRE+'ADCB_')
box=[min(p[0]-p[2] for p in pads)-1.6,min(p[1]-p[2] for p in pads)-1.6,max(p[0]+p[2] for p in pads)+1.6,max(p[1]+p[2] for p in pads)+1.6]
inb=lambda P,d=(0,0):all(box[0]+d[0]<=a<=box[2]+d[0] and box[1]+d[1]<=b<=box[3]+d[1] for a,b in P)
anyb=lambda P,d=(0,0):any(box[0]+d[0]<=a<=box[2]+d[0] and box[1]+d[1]<=b<=box[3]+d[1] for a,b in P)
print('delta',(DX,DY),'box',[round(v,2) for v in box])
items=[x for x in T if isinstance(x,list) and x and x[0] in('segment','via','arc','zone')]
src=[];strad=[]
for x in items:
    if nm(x) not in CELL or (x[0]=='zone' and kid(x,'keepout')): continue
    P=pts(x)
    if inb(P): src.append(x)
    elif anyb(P) and x[0]!='zone': strad.append(x)
for x in strad: print('  straddles box, NOT copied:',x[0],nm(x),lay(x),pts(x))
# destination: remove cell-net copper already inside the shifted box
dn={nmap(n) for n in CELL}; rm=0
for x in items:
    if nm(x) in dn and not(x[0]=='zone' and kid(x,'keepout')) and inb(pts(x),(DX,DY)) and not any(x is s for s in src):
        T.remove(x); rm+=1
# poses
for a,b in MAP.items():
    if a=='U15': continue
    x,y,r=pose(fps[a]); fb=fps[b]; ox,oy,orr=pose(fb); at=kid(fb,'at'); at[1:]=[fm(x+DX),fm(y+DY)]+([fm(r)] if r else [])
    d=r-orr
    if d:
        for p in kids(fb,'pad'):
            pa=kid(p,'at'); pr=f(pa[3]) if len(pa)>3 else 0.0; nr=(pr+d)%360; pa[1:]=[pa[1],pa[2]]+([fm(nr)] if nr else [])
        for p in kids(fb,'property')+kids(fb,'fp_text'):
            pa=kid(p,'at')
            if pa is not None: pr=f(pa[3]) if len(pa)>3 else 0.0; pa[1:]=[pa[1],pa[2],fm((pr+d)%360)]
    # reference / value text offsets follow the source footprint
    for pa_,pb_ in zip(kids(fps[a],'property'),kids(fb,'property')):
        if pa_[1]==pb_[1] and kid(pa_,'at') and kid(pb_,'at'): kid(pb_,'at')[1:]=list(kid(pa_,'at')[1:])
    if (ox,oy,orr)!=(x+DX,y+DY,r): print('  moved',b,(ox,oy,orr),'->',(round(x+DX,3),round(y+DY,3),r))
import collections; c=collections.Counter()
for x in src:
    n=copy.deepcopy(x)
    for z in n:
        if isinstance(z,list) and z and z[0]=='uuid': z[1]=q(str(uuid.uuid4()))
    kid(n,'net')[1]=q(nmap(nm(x)))
    if x[0]=='via': a=kid(n,'at'); a[1],a[2]=fm(f(a[1])+DX),fm(f(a[2])+DY)
    elif x[0] in('segment','arc'):
        for k in('start','mid','end'):
            a=kid(n,k)
            if a: a[1],a[2]=fm(f(a[1])+DX),fm(f(a[2])+DY)
    else:
        for p in kids(kid(kid(n,'polygon'),'pts'),'xy'): p[1],p[2]=fm(f(p[1])+DX),fm(f(p[2])+DY)
        for k in kids(n,'filled_polygon'): n.remove(k)
        nmz=kid(n,'name')
        if nmz: nmz[1]=q(str(nmz[1]).replace('U15','U16'))
    T.append(n); c[(x[0],nm(x).replace(PRE,''))]+=1
print('removed at U16',rm,'copied',sum(c.values()),dict(c))
save(sys.argv[2],T,tail)
