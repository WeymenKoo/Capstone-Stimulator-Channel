"""place.py geo.pkl moves.json : re-place conflicting reference designators in the user's style.
Style (learned from the user's DAC U8 / ADC1 U15 arrangement):
  - a twin cluster that the user already arranged (same parts at the same offset) gets the same label offsets (U16 <- U15);
  - labels sit outside the part on the axis through its centre; vertical (90) for parts whose pads stack vertically, else 0;
  - neighbouring labels share a baseline (rows of vertical labels, right/left aligned columns);
  - never on a pad / mask opening, another silk graphic or label, or over another part's courtyard (soft, only if nothing else fits);
  - repeated channels: one solution, legal in all four channels (27 mm pitch)."""
import pickle,sys,json,math,re,collections
from shapely.geometry import box
from shapely.strtree import STRtree
from shapely import affinity
sys.path.insert(0,'.')
from silkgeo_box import tbox
G=pickle.load(open(sys.argv[1],'rb')); FP=G['FP']
MINH=float(sys.argv[3]) if len(sys.argv)>3 else 0.0
for t in G['TX']:
    if t['h']<MINH: t['h']=MINH
    t['box']=tbox(t['x'],t['y'],t['ang'],t['text'],t['h'],t['just'],t['mirror'])
CLR=0.10; EDGE_IN=G['EDGE'].buffer(-0.5); PITCH=27.0
TX=[t for t in G['TX'] if not t['hidden'] and t['side']=='F']
key=lambda t:(t['owner'],t['kind'])
byk={key(t):t for t in TX}
mk=G['MK']['F']; sg=G['SG']['F']
TM=STRtree([g for _,g in mk]); TS=STRtree([g for _,g in sg])
CR=[(r,d['crt']) for r,d in FP.items() if d['crt'] is not None]; TC=STRtree([c for _,c in CR])
def hard(b,owner,others):
    bb=b.buffer(CLR)
    if not EDGE_IN.contains(b): return True
    for j in TM.query(bb):
        if mk[j][1].intersects(bb): return True
    for j in TS.query(bb):
        if sg[j][1].intersects(bb): return True
    for o in others:
        if o.intersects(bb): return True
    return False
def soft(b,owner):
    n=0
    for j in TC.query(b):
        if CR[j][0]!=owner and CR[j][1].intersection(b).area>0.02*b.area: n+=1
    return n
# ---- what to move
sys.path.insert(0,'.'); import conflicts as C
R=C.check(G,[t for t in G['TX'] if not t['hidden']])
bad={(k[0],k[1]) for k,v in R.items() if (v[0] or v[1]) and k[1] in('Reference',) }
SOFTONLY={(k[0],k[1]) for k,v in R.items() if (not v[0]) and v[1]}
bad|={(k[0],k[1]) for k,v in R.items() if v[0] and k[1].startswith('fp_text')}
# channel siblings: refs with 3 digits, first digit = channel, parts at the same offset
def sib(ref):
    m=re.match(r'^([A-Z]+[A-Z0-9]*?)([1-4])(\d\d)$',ref)
    if not m: return None
    out={}
    for c in '1234':
        r2=m.group(1)+c+m.group(3)
        if r2 in FP and abs(FP[r2]['x']-FP[ref]['x'])<1e-3 and abs(FP[r2]['y']-FP[ref]['y']-(int(c)-int(m.group(2)))*PITCH)<1e-3: out[int(c)]=r2
    return out if len(out)==4 else None
def two_pad(r):
    d=FP[r]; return d['pads'] is not None and re.match(r'^(R|C|RB|RF|RS|D)\d',r) and len(getattr(d['pads'],'geoms',[d['pads']]))<=3
def stacks():
    out=[];used=set()
    for r in sorted(FP):
        if r in used or not two_pad(r): continue
        for mode in ('col','row'):
            chain=[r]; cur=r
            while True:
                nxt=None
                for r2 in FP:
                    if r2 in chain or not two_pad(r2): continue
                    a,b=FP[cur],FP[r2]
                    if mode=='col' and abs(a['x']-b['x'])<0.05 and 0<b['y']-a['y']<=2.6: nxt=r2
                    if mode=='row' and abs(a['y']-b['y'])<0.3 and 0<b['x']-a['x']<=2.6: nxt=r2
                    if nxt: break
                if not nxt: break
                chain.append(nxt); cur=nxt
            if len(chain)>=2:
                out.append((mode,chain)); used|=set(chain); break
    return out
STK=stacks(); inst={}
for m,c in STK:
    for r in c: inst[r]=(m,c)
groups=[];seen=set()
SG2=[]
for k in sorted(bad):
    if k[0] in inst and k[1]=='Reference':
        m,c=inst[k[0]]
        if any((r,'Reference') in seen for r in c): continue
        mem=[]
        s0=sib(c[0])
        chans=(1,2,3,4) if s0 and all(sib(r) for r in c) else (None,)
        for ch in chans:
            mem.append([((sib(r)[ch] if ch else r),'Reference') for r in c])
        for g in mem:
            for x in g: seen.add(x)
        SG2.append((m,mem))
for k in sorted(bad):
    if k in seen: continue
    s=sib(k[0])
    if s: g=[(s[c],k[1]) for c in (1,2,3,4)]
    else: g=[k]
    for x in g: seen.add(x)
    groups.append(g)
print('stack groups',[(m,[r for r,_ in mem[0]]) for m,mem in SG2])
# twin clusters the user arranged (offset copy): U16 cluster <- U15 cluster
TWIN={}
dy=FP['U16']['y']-FP['U15']['y']
for r,d in FP.items():
    for r2,d2 in FP.items():
        if r2!=r and d2['lib']==d['lib'] and abs(d2['x']-d['x'])<1e-3 and abs(d2['y']-d['y']-dy)<1e-3 and abs((d2['a']-d['a'])%360)<1e-3 \
           and 115<d['x']<132 and 92<d['y']<116: TWIN[r2]=r
print('groups to place',len(groups),[g[0][0] for g in groups]); print('twins',TWIN)
fixed=[t['box'] for t in TX if key(t) not in seen]
moves={}
def axis(ref):
    p=FP[ref]['pads']
    if p is None: return 0
    x0,y0,x1,y1=p.bounds; return 90 if (y1-y0)>(x1-x0)*1.2 else 0
def cands(t,ref):
    """candidate (x,y,ang,score) for text t of footprint ref"""
    d=FP[ref]; cr=(d['crt'] or d['pads']).bounds; cx=(cr[0]+cr[2])/2; cy=(cr[1]+cr[3])/2
    if d['pads'] is not None: px=d['pads'].bounds; cx=(px[0]+px[2])/2; cy=(px[1]+px[3])/2
    pref=axis(ref); out=[]
    for ang in (pref,90-pref):
        w=G['CW']*t['h']*len(t['text']); h=G['CH']*t['h']; ex,ey=(w,h) if ang==0 else (h,w)
        for side in('t','b','l','r'):
            for dd in [i*0.25 for i in range(0,25)]:
                for s in [0,0.25,-0.25,0.5,-0.5,0.75,-0.75,1.0,-1.0,1.5,-1.5,2.0,-2.0]:
                    if side=='t': x,y=cx+s,cr[1]-0.15-ey/2-dd
                    if side=='b': x,y=cx+s,cr[3]+0.15+ey/2+dd
                    if side=='l': x,y=cr[0]-0.15-ex/2-dd,cy+s
                    if side=='r': x,y=cr[2]+0.15+ex/2+dd,cy+s
                    x=round(x*20)/20; y=round(y*20)/20
                    sc=dd+0.8*abs(s)+(0.6 if ang!=pref else 0)+(0.2 if side in('l','r') and ang==90 else 0)+(0.2 if side in('t','b') and ang==0 and pref==90 else 0)
                    out.append((sc,x,y,ang))
    out.sort(); return out
def align_bonus(x,y,ang,others_lab):
    b=0
    for (ox,oy,oa,oref) in others_lab:
        if oa!=ang: continue
        if math.hypot(ox-x,oy-y)>6: continue
        if ang==90 and abs(oy-y)<0.03: b=max(b,0.6)      # vertical labels in a row share a centre line
        if ang==0 and abs(oy-y)<0.03: b=max(b,0.4)
        if ang==0 and abs(ox-x)<0.03: b=max(b,0.5)       # horizontal labels stacked in a column
    return b
labs=[(t['x'],t['y'],t['ang'],t['owner']) for t in TX if key(t) not in seen]
def place_stack(m,mem):
    best=None
    for side in (('r','l') if m=='col' else ('b','t')):
        for dd in [i*0.25 for i in range(0,13)]:
            boxes=[];ok=True;ssum=0;spec=[]
            for g in mem:
                pb=[FP[r]['crt'].bounds if FP[r]['crt'] is not None else FP[r]['pads'].bounds for r,_ in g]
                for (r,k),bb in zip(g,pb):
                    t=byk[(r,k)]; pc=FP[r]['pads'].bounds
                    if m=='col':
                        y=(pc[1]+pc[3])/2; ang=0
                        if side=='r': x=max(b[2] for b in pb)+0.15+dd; j='left'
                        else: x=min(b[0] for b in pb)-0.15-dd; j='right'
                    else:
                        x=(pc[0]+pc[2])/2; ang=90
                        if side=='b': y=max(b[3] for b in pb)+0.15+dd; j='right'
                        else: y=min(b[1] for b in pb)-0.15-dd; j='left'
                    x=round(x*20)/20; y=round(y*20)/20
                    b=tbox(x,y,ang,t['text'],t['h'],j)
                    if hard(b,r,fixed+boxes): ok=False; break
                    ssum+=soft(b,r); boxes.append(b); spec.append((r,k,x,y,ang,j,b))
                if not ok: break
            if not ok: continue
            sc=dd+3*ssum
            if best is None or sc<best[0]: best=(sc,spec,side)
            break
    return best
def twin_stack(mem):
    spec=[]
    for g in mem:
        for r,k in g:
            if r not in TWIN or (TWIN[r],'Reference') not in byk: return None
            tw=byk[(TWIN[r],'Reference')]; t=byk[(r,k)]
            x=FP[r]['x']+(tw['x']-FP[TWIN[r]]['x']); y=FP[r]['y']+(tw['y']-FP[TWIN[r]]['y'])
            b=tbox(x,y,tw['ang'],t['text'],t['h'],tw['just'])
            if hard(b,r,fixed+[s[6] for s in spec]) or soft(b,r): return None
            spec.append((r,k,x,y,tw['ang'],tw['just'],b))
    return (0,spec,'twin')
for m,mem in SG2:
    res=twin_stack(mem) or place_stack(m,mem)
    if res and res[0]>=1.6: res=None
    if res is None:
        print('stack: no common site',[r for r,_ in mem[0]],'-> singles'); 
        for g in mem:
            for x in g: groups.append([x])
        continue
    sc,spec,side=res
    for r,k,x,y,ang,j,b in spec:
        fixed.append(b); labs.append((x,y,ang,r)); t=byk[(r,k)]
        moves['%s|%s'%(r,k)]=dict(x=round(x,3),y=round(y,3),ang=ang,just=j,how='stack %s %s'%(m,side),old=(round(t['x'],3),round(t['y'],3),t['ang']))
    print('stack %-30s side %s score %.2f'%(','.join(r for r,_ in mem[0]),side,sc))
for g in groups:
    t0=byk[g[0]]; ref0=g[0][0]; chan=len(g)==4
    best=None
    # twin first
    if not chan and ref0 in TWIN:
        tw=byk.get((TWIN[ref0],'Reference'))
        if tw:
            x=t0['x']*0+FP[ref0]['x']+(tw['x']-FP[TWIN[ref0]]['x']); y=FP[ref0]['y']+(tw['y']-FP[TWIN[ref0]]['y'])
            b=tbox(x,y,tw['ang'],t0['text'],t0['h'])
            if not hard(b,ref0,fixed) and soft(b,ref0)==0: best=(-1,x,y,tw['ang'],'twin of '+TWIN[ref0])
    if best is None:
        for sc,x,y,ang in cands(t0,ref0):
            ok=True; ssum=0
            for i,(r,k) in enumerate(g):
                dyc=FP[r]['y']-FP[ref0]['y']; b=tbox(x,y+dyc,ang,byk[(r,k)]['text'],t0['h'])
                if hard(b,r,fixed): ok=False; break
                ssum+=soft(b,r)
            if not ok: continue
            sc2=sc+3*ssum-align_bonus(x,y,ang,labs)
            if best is None or sc2<best[0]: best=(sc2,x,y,ang,'search' + (' soft%d'%ssum if ssum else ''))
            if sc>(best[0]+3): break
    if best is None: print('NO SITE',g); continue
    if all(x in SOFTONLY for x in g) and 'soft' in best[4]: print('%-28s kept (no site clear of other courtyards)'%','.join(r for r,_ in g)); [fixed.append(byk[x]['box']) for x in g]; continue
    _,x,y,ang,how=best
    for (r,k) in g:
        dyc=FP[r]['y']-FP[ref0]['y']; t=byk[(r,k)]; b=tbox(x,y+dyc,ang,t['text'],t['h']); fixed.append(b); labs.append((x,y+dyc,ang,r))
        moves['%s|%s'%(r,k)]=dict(x=round(x,3),y=round(y+dyc,3),ang=ang,how=how,old=(round(t['x'],3),round(t['y'],3),t['ang']))
    print('%-28s -> (%.2f,%.2f) r%d  %s'%(','.join(r for r,_ in g),x,y,ang,how))
json.dump(moves,open(sys.argv[2],'w'),indent=0)
