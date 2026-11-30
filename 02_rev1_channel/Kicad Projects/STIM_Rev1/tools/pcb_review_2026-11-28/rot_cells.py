"""rot_cells.py in out : rotate each LDO cell 180 deg about its own centre (footprints + their F/B copper, vias, F/B zones, teardrops).
Inner-layer +-12V feeds that ran into a cell are cut at the cell edge (user re-routes them). The +12V In2 strip shared by U5/U4 is split per cell."""
import sys,math,copy,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q
T,tail=load(sys.argv[1]); f=float
CELLS={'U5':['U5','C15','C11','C13','R9','R10'],'U4':['U4','C14','C10','C12','R7','R8'],
       'U2':['U2','C8','C4','C6','R3','R4'],'U3':['U3','C9','C5','C7','R5','R6']}
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
lay=lambda x:' '.join(str(v).strip('"') for v in (kid(x,'layer') or kid(x,'layers') or ['',''])[1:])
fps={fp_prop(x,'Reference'):x for x in kids(T,'footprint')}
def padinfo(fp):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); r=math.radians(f(a[3]) if len(a)>3 else 0); out=[]
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); px,py=f(pa[1]),f(pa[2]); s=kid(p,'size')
        out.append((x0+px*math.cos(r)+py*math.sin(r),y0-px*math.sin(r)+py*math.cos(r),max(f(s[1]),f(s[2]))/2,nm(p)))
    return out
def ptsof(x):
    if x[0]=='via': a=kid(x,'at'); return [(f(a[1]),f(a[2]))]
    if x[0]=='segment': return [(f(kid(x,k)[1]),f(kid(x,k)[2])) for k in('start','end')]
    if x[0]=='zone': return [(f(p[1]),f(p[2])) for p in kids(kid(kid(x,'polygon'),'pts'),'xy')]
    return []
otherpads=[p for r,fp in fps.items() if not any(r in v for v in CELLS.values()) for p in padinfo(fp)]
items=[x for x in T if isinstance(x,list) and x and x[0] in('segment','via','zone')]
# --- split the shared +12V In2 strip (113..114 x 150.5..162.75)
for z in [x for x in items if x[0]=='zone' and nm(x)=='+12V' and lay(x)=='In2.Cu']:
    P=ptsof(z)
    if min(p[0] for p in P)==113 and max(p[0] for p in P)==114 and min(p[1] for p in P)==150.5 and max(p[1] for p in P)==162.75:
        for y0,y1 in((150.5,153.75),(159.5,162.75)):
            n=copy.deepcopy(z); xy=kids(kid(kid(n,'polygon'),'pts'),'xy')
            for p in xy: p[2]=fm(y0 if f(p[2])==150.5 else y1)
            for k in kids(n,'filled_polygon'): n.remove(k)
            kid(n,'uuid')[1]=q(str(uuid.uuid4())); T.insert(T.index(z),n)
        T.remove(z); print('split +12V In2 strip')
items=[x for x in T if isinstance(x,list) and x and x[0] in('segment','via','zone')]
report=[]
for U,refs in CELLS.items():
    pads=[p for r in refs for p in padinfo(fps[r])]; nets={p[3] for p in pads}
    bx=(min(p[0]-p[2] for p in pads)-1.2,min(p[1]-p[2] for p in pads)-1.2,max(p[0]+p[2] for p in pads)+1.2,max(p[1]+p[2] for p in pads)+1.2)
    inb=lambda P:all(bx[0]<=a<=bx[2] and bx[1]<=b<=bx[3] for a,b in P)
    cand=[x for x in items if nm(x) in nets and inb(ptsof(x)) and not(x[0]=='segment' and lay(x) not in('F.Cu','B.Cu'))
          and not(x[0]=='zone' and kid(x,'keepout'))]
    # drop anything touching a non-cell pad, then anything sharing a point with dropped copper
    bad=set()
    for x in cand:
        if any(math.hypot(a-p[0],b-p[1])<=p[2] for a,b in ptsof(x)[:2 if x[0]!='zone' else 99] for p in otherpads if p[3]==nm(x)): bad.add(id(x))
    ch=True
    while ch:
        ch=False; bp=[(pt,nm(x)) for x in cand if id(x) in bad for pt in ptsof(x)]
        for x in cand:
            if id(x) in bad: continue
            if any(n==nm(x) and math.hypot(a-pt[0],b-pt[1])<0.8 for a,b in ptsof(x) for pt,n in bp): bad.add(id(x)); ch=True
    cell=[x for x in cand if id(x) not in bad]
    allp=[(p[0]-p[2],p[1]-p[2]) for p in pads]+[(p[0]+p[2],p[1]+p[2]) for p in pads]+[pt for x in cell if x[0]!='zone' for pt in ptsof(x)]
    cx=round((min(a for a,b in allp)+max(a for a,b in allp))/2*8)/8; cy=round((min(b for a,b in allp)+max(b for a,b in allp))/2*8)/8
    R=lambda a,b:(2*cx-a,2*cy-b)
    for r in refs:
        fp=fps[r]; a=kid(fp,'at'); old=f(a[3]) if len(a)>3 else 0.0; new=old+180
        while new>180: new-=360
        nx,ny=R(f(a[1]),f(a[2])); a[1:]=[fm(nx),fm(ny)]+([fm(new)] if new else [])
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); pr=f(pa[3]) if len(pa)>3 else 0.0; nr=(pr+180)%360; pa[1:]=[pa[1],pa[2]]+([fm(nr)] if nr else [])
        for p in kids(fp,'property')+kids(fp,'fp_text'):
            pa=kid(p,'at')
            if pa is not None: pr=f(pa[3]) if len(pa)>3 else 0.0; pa[1:]=[pa[1],pa[2],fm((pr+180)%360)]
    for x in cell:
        if x[0]=='via': a=kid(x,'at'); a[1],a[2]=map(fm,R(f(a[1]),f(a[2])))
        elif x[0]=='segment':
            for k in('start','end'): a=kid(x,k); a[1],a[2]=map(fm,R(f(a[1]),f(a[2])))
        else:
            for p in kids(kid(kid(x,'polygon'),'pts'),'xy'): p[1],p[2]=map(fm,R(f(p[1]),f(p[2])))
            for k in kids(x,'filled_polygon'): x.remove(k)
    # inner +-12V feeds: fully inside -> delete; one end inside -> cut at the box edge
    tb=(min(a for a,b in allp)-0.3,min(b for a,b in allp)-0.3,max(a for a,b in allp)+0.3,max(b for a,b in allp)+0.3)
    ins=lambda p:tb[0]<=p[0]<=tb[2] and tb[1]<=p[1]<=tb[3]
    for x in [x for x in T if isinstance(x,list) and x and x[0]=='segment' and nm(x) in('+12V','-12V') and lay(x) in('In2.Cu','In3.Cu')]:
        s,e=ptsof(x)
        if ins(s) and ins(e): T.remove(x); report.append(f'{U}: deleted {nm(x)} {lay(x)} {s}-{e}')
        elif ins(s) or ins(e):
            i,o=(s,e) if ins(s) else (e,s); t=0.0; lo,hi=0.0,1.0
            for _ in range(40):
                m=(lo+hi)/2; pm=(o[0]+(i[0]-o[0])*m,o[1]+(i[1]-o[1])*m)
                lo,hi=(m,hi) if not ins(pm) else (lo,m)
            pm=(round((o[0]+(i[0]-o[0])*lo)*4)/4,round((o[1]+(i[1]-o[1])*lo)*4)/4)
            k='start' if i==s else 'end'; a=kid(x,k); a[1],a[2]=fm(pm[0]),fm(pm[1]); report.append(f'{U}: cut {nm(x)} {lay(x)} {o}-{i} at {pm}')
    ip=[ (round(R(*p[:2])[0],2),round(R(*p[:2])[1],2)) for p in pads if p[3] in('+12V','-12V')]
    print(U,'centre',(cx,cy),'moved',len(refs),'fps',len(cell),'copper; kept out',len(bad))
print('\n'.join(report))
save(sys.argv[2],T,tail)
