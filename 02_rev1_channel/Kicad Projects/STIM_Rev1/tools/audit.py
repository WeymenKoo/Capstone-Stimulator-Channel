"""audit.py board.kicad_pcb board.kicad_pro : mixed-signal / HV layout audit numbers (read-only)."""
import sys,math,collections,json,re,fnmatch; sys.path.insert(0,'.')
from pcbio import *
from ksx import dump
from pchk import dss,dps
T,_=load(sys.argv[1]); pro=json.load(open(sys.argv[2])); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
pats=pro['net_settings'].get('netclass_patterns') or []
def classes(n): return {p['netclass'] for p in pats if fnmatch.fnmatchcase(n,p['pattern'])}
HVC={'HV_POS','HV_NEG','HV_OUT','HV_FLT_P','HV_FLT_N','HV_ELEC'}
isHV=lambda n:bool(classes(n)&HVC)
sh=lambda n:re.sub(r'(I_MON|V_ELEC|DAC_CMD)\d','\\1n',re.sub(r'/CH\d/[^/]*/','CHx/',n)).split('/')[-1] if '/CH' not in n else 'CHx/'+n.split('/')[-1]
# --- stackup
print('== STACKUP'); su=kid(kid(T,'setup'),'stackup')
for l in kids(su,'layer'):
    t=kid(l,'thickness'); ty=kid(l,'type'); 
    if t and ('Cu' in str(l[1]) or 'dielectric' in str(l[1])): print('  ',str(l[1]).strip('"'),str(ty[1]).strip('"') if ty else '',t[1],(kid(l,'material') or ['',''])[1])
names={str(l[1]).strip('"'):(str(l[3]).strip('"') if len(l)>3 else '') for l in kid(T,'layers')[1:] if isinstance(l,list) and 'Cu' in str(l[1])}
print('   layer user names',names)
# --- zones
print('== ZONES (non-teardrop)'); VOID=[]; BAR=None
for z in kids(T,'zone'):
    if kid(z,'attr') and 'teardrop' in dump(kid(z,'attr')): continue
    p=[(f(a[1]),f(a[2])) for a in kids(kid(kid(z,'polygon'),'pts'),'xy')]; xs=[q[0] for q in p]; ys=[q[1] for q in p]; bb=(min(xs),min(ys),max(xs),max(ys))
    name=str(kid(z,'name')[1]).strip('"') if kid(z,'name') else ''; lay=dump(kid(z,'layers') or kid(z,'layer')).replace('"','')
    if kid(z,'keepout'):
        if 'PUMP_VOID' in name: VOID.append(bb)
        if 'ISOLATION' in name: BAR=bb
        if 'PUMP_VOID' not in name: print('   keepout',name,lay[:60],[round(v,1) for v in bb])
    elif (bb[2]-bb[0])*(bb[3]-bb[1])>150: print('   zone',nm(z) or '-',name,lay[:40],[round(v,1) for v in bb],'clr',(kid(kid(z,'connect_pads') or [],'clearance') or ['', '?'])[1])
print('   pump voids',len(VOID),[round(v,1) for v in sorted(VOID)[0]] if VOID else '', 'barrier',BAR)
# --- vias
V=collections.Counter(nm(v) for v in kids(T,'via')); tot=sum(V.values())
print('== VIAS total',tot,'ISO_GND',V['ISO_GND'],'GND',V['GND'],'ground share %.0f%%'%(100*(V['ISO_GND']+V['GND'])/tot),'top others',[(sh(k),c) for k,c in V.most_common(8) if k not in('ISO_GND','GND')])
# --- segments
S=[(nm(x),str(kid(x,'layer')[1]).strip('"'),tuple(map(f,kid(x,'start')[1:3])),tuple(map(f,kid(x,'end')[1:3])),f(kid(x,'width')[1])) for x in kids(T,'segment')]
def inrect(p,r): return r[0]<=p[0]<=r[2] and r[1]<=p[1]<=r[3]
def len_in(a,b,rects):
    L=math.dist(a,b); k=max(1,int(L/0.2)); c=0
    for i in range(k+1):
        p=(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k)
        if any(inrect(p,r) for r in rects): c+=1
    return L*c/(k+1)
print('== COPPER OVER PUMP VOIDS (no L2/L5 plane there), mm by net and layer, non-pump nets only')
R=collections.Counter()
for n,l,a,b,w in S:
    if 'PUMP_FLOAT' in classes(n) or classes(n)&{'HV_FLT_P','HV_FLT_N'}: continue
    d=len_in(a,b,VOID)
    if d>0.3: R[(sh(n),l)]+=d
for k,v in sorted(R.items(),key=lambda kv:-kv[1])[:30]: print('   ',k,round(v,1))
# --- barrier
if BAR:
    print('== ISOLATION BARRIER x %.1f-%.1f: copper inside'%(BAR[0],BAR[2]))
    c=collections.Counter()
    for n,l,a,b,w in S:
        if len_in(a,b,[BAR])>0.05: c[('track',sh(n),l)]+=1
    for v in kids(T,'via'):
        if inrect((f(kid(v,'at')[1]),f(kid(v,'at')[2])),BAR): c[('via',sh(nm(v)),'')]+=1
    refs=collections.Counter()
    for fp in kids(T,'footprint'):
        a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); t=math.radians(f(a[3]) if len(a)>3 else 0); xs=[]
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); X=x0+f(pa[1])*math.cos(t)+f(pa[2])*math.sin(t); Y=y0-f(pa[1])*math.sin(t)+f(pa[2])*math.cos(t); xs.append(X)
            if inrect((X,Y),BAR): c[('pad',fp_prop(fp,'Reference'),sh(nm(p)))]+=1
        if xs and min(xs)<BAR[0] and max(xs)>BAR[2]: refs[fp_prop(fp,'Reference')+' '+fp_prop(fp,'Value')[:18]]=round(max(xs)-min(xs),2)
    print('   inside:',dict(c)); print('   parts straddling (pad span mm):',dict(refs))
# --- coupling: sensitive nets vs aggressors
SENS=re.compile(r'(I_MON\d|V_ELEC\d_MON|DAC_CMD\d|I_RET_SENSE|V_RAIL[PN]_MON|V_ISO5_MON|DAC_BUF|REF)')
def agg(n):
    c=classes(n)
    if c&{'SPI_ISO','FPGA_ISO'} and 'ENABLE' not in n and 'EN2' not in n and 'FAULT' not in n and 'CLR' not in n and 'RST' not in n: return 'SPI'
    if c&{'HV_OUT','HV_ELEC','HV_FLT_P','HV_FLT_N'}: return 'HVswing'
    if c&{'HV_POS','HV_NEG'}: return 'HVrail'
    return None
ORD=['F.Cu','In2.Cu','In3.Cu','B.Cu']       # routing layers; planes In1 between F/In2, In4 between In3/B
sens=[s for s in S if SENS.search(s[0]) and not agg(s[0])]; ag=[s for s in S if agg(s[0])]
C=collections.Counter()
for n,l,a,b,w in sens:
    L=math.dist(a,b); k=max(1,int(L/0.25))
    cand=[t for t in ag if (t[1]==l or {t[1],l}=={'In2.Cu','In3.Cu'}) and not(max(t[2][0],t[3][0])+2<min(a[0],b[0]) or min(t[2][0],t[3][0])-2>max(a[0],b[0]) or max(t[2][1],t[3][1])+2<min(a[1],b[1]) or min(t[2][1],t[3][1])-2>max(a[1],b[1]))]
    if not cand: continue
    for i in range(k+1):
        p=(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k); best=None
        for n2,l2,c,d,w2 in cand:
            g=dps(p,c,d)-(w+w2)/2; lim=0.6 if l2==l else 0.3
            if g<lim and (best is None or g<best[0]): best=(g,n2,l2)
        if best: C[(sh(n),l,agg(best[1]),sh(best[1]),best[2])]+=L/(k+1)
print('== COUPLING: sensitive net length (mm) within 0.6 mm edge gap same layer, or within 0.3 mm on the L3/L4 pair')
for k,v in sorted(C.items(),key=lambda kv:-kv[1])[:25]:
    if v>=2: print('   ',k,round(v,1))
# --- monitor line stats
print('== MONITOR / COMMAND LINES length, layers, vias')
LL=collections.defaultdict(lambda:collections.Counter())
for n,l,a,b,w in S:
    if re.search(r'(I_MON\d|V_ELEC\d_MON|DAC_CMD\d)$',n): LL[n.strip('/')][l]+=math.dist(a,b)
for n in sorted(LL): print('   ',n,{k:round(v) for k,v in LL[n].items()},'total',round(sum(LL[n].values())),'vias',V['/'+n])
# --- HV on which layers
H=collections.defaultdict(lambda:collections.Counter())
for n,l,a,b,w in S:
    if isHV(n): H[sh(n)][l]+=math.dist(a,b)
print('== HV-class track length by layer'); [print('   ',k,{l:round(v) for l,v in c.items()}) for k,c in sorted(H.items())]
# --- nets with HV-looking names not in an HV class
allnets={nm(x) for x in kids(T,'segment')}|{nm(v) for v in kids(T,'via')}
for fp in kids(T,'footprint'):
    for p in kids(fp,'pad'): allnets.add(nm(p))
sus=[n for n in allnets if n and not isHV(n) and re.search(r'HV|PUMP|ELEC|LIM_|BIAS|Q\d_|VDIV|STIM|I_SENSE',n) and not re.search(r'_MON$',n)]
print('== nets with HV-like names outside the HV classes:',sorted(sh(n) for n in sus)[:30])
