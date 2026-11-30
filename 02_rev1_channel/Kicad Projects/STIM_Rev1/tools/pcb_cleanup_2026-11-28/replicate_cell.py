"""Copy the routing of one placed cell (anchor IC + its passives) onto other cells with the same relative placement.
Parts are matched by footprint and offset from the anchor; nets by pad correspondence. Copies segments, arcs, vias and zones
(pours and teardrops) whose points all lie inside the source cell region.
usage: replicate_cell.py in.kicad_pcb out.kicad_pcb SRC_IC margin TARGET_IC [TARGET_IC ...]"""
import sys,math,copy,uuid,collections
from pcbio import *
from kb import fm
from geom import crt
SRC,DST,ANCH,MARGIN=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]); TGT=sys.argv[5:]
T,tail=load(SRC); fl=float
FP={fp_prop(f,'Reference'):f for f in kids(T,'footprint')}
def at(f): a=kid(f,'at'); return fl(a[1]),fl(a[2]),(fl(a[3]) if len(a)>3 else 0.0)
def lib(f): return str(f[1]).strip('"')
def netof(x): n=kid(x,'net'); return str(n[1]).strip('"') if n else ''
# cell membership = the CELL_<anchor> group if present, else parts whose courtyard lies within 8 mm of the anchor
grp={}
for g in kids(T,'group'):
    grp[str(g[1]).strip('"')]=[str(m).strip('"') for m in kid(g,'members')[1:]]
UUID={str(kid(f,'uuid')[1]).strip('"'):fp_prop(f,'Reference') for f in kids(T,'footprint')}
def cell(ic): return [UUID[u] for u in grp.get('CELL_LDO_'+ic,grp.get('CELL_'+ic,[])) if u in UUID] or [ic]
src=cell(ANCH); ax,ay,ar=at(FP[ANCH])
off={r:(round(at(FP[r])[0]-ax,3),round(at(FP[r])[1]-ay,3),at(FP[r])[2]) for r in src}
B=[crt(FP[r]) for r in src]; reg=(min(b[0] for b in B)-MARGIN,min(b[1] for b in B)-MARGIN,max(b[2] for b in B)+MARGIN,max(b[3] for b in B)+MARGIN)
def pts(x):
    if x[0]=='via': return [(fl(kid(x,'at')[1]),fl(kid(x,'at')[2]))]
    if x[0]=='zone': return [(fl(p[1]),fl(p[2])) for p in kids(kid(kid(x,'polygon'),'pts'),'xy')]
    return [(fl(kid(x,k)[1]),fl(kid(x,k)[2])) for k in('start','mid','end') if kid(x,k)]
def inreg(x,r): return all(r[0]<=p[0]<=r[2] and r[1]<=p[1]<=r[3] for p in pts(x))
srcnets={netof(p) for r in src for p in kids(FP[r],'pad') if netof(p)}
items=[x for k in('segment','arc','via','zone') for x in kids(T,k) if netof(x) in srcnets and inreg(x,reg)]
print('source',ANCH,'parts',src,'region',[round(v,2) for v in reg],'items',collections.Counter(x[0] for x in items))
def shift(node,d):
    for x in node:
        if isinstance(x,list):
            if x and x[0] in('xy','start','end','at','mid','center') and len(x)>=3:
                try: x[1]=fm(fl(x[1])+d[0]); x[2]=fm(fl(x[2])+d[1])
                except ValueError: pass
            else: shift(x,d)
new=[]
for t in TGT:
    tx,ty,tr=at(FP[t]); assert abs(tr-ar)<0.01,(t,tr,ar)
    d=(tx-ax,ty-ay); tc=cell(t)
    # part match
    M={}
    for r,(ox,oy,orot) in off.items():
        c=[q for q in tc if lib(FP[q])==lib(FP[r]) and abs(at(FP[q])[0]-tx-ox)<0.02 and abs(at(FP[q])[1]-ty-oy)<0.02 and abs(at(FP[q])[2]-orot)<0.01]
        assert len(c)==1,(t,r,c); M[r]=c[0]
    NM={}
    for r,qq in M.items():
        for a,b in zip(kids(FP[r],"pad"),kids(FP[qq],"pad")):
            assert str(a[1])==str(b[1])
            if netof(a): assert NM.setdefault(netof(a),netof(b))==netof(b),(netof(a),netof(b))
    treg=(reg[0]+d[0],reg[1]+d[1],reg[2]+d[0],reg[3]+d[1])
    tnets=set(NM.values())
    old=[x for k in('segment','arc','via','zone') for x in kids(T,k) if netof(x) in tnets and inreg(x,treg) and not(kid(x,'name'))]
    for x in old: T.remove(x)
    for x in items:
        n=copy.deepcopy(x)     # fills shifted too (identical surroundings); KiCad refills on B
        shift([n],d); kid(n,'net')[1]=q(NM[netof(x)])
        for c in n:
            if isinstance(c,list) and c and c[0]=='uuid': c[1]=q(str(uuid.uuid4()))
        new.append(n)
    print(t,'shift',tuple(round(v,3) for v in d),'parts',M,'nets',NM,'removed',len(old))
T.extend(new)
save(DST,T,tail); print('copied',len(new))
