"""silkapply.py in out moves.json : every text on F/B.SilkS (footprint fields incl. hidden, fp_text, gr_text) -> JetBrains Mono, bold;
sizes kept. Then the reference positions in moves.json (absolute x, y, angle) are written back in footprint-local coordinates."""
import sys,json,math; sys.path.insert(0,'.')
from pcbio import *; from ksx import q; from kb import fm
T,tail=load(sys.argv[1]); M=json.load(open(sys.argv[3])); FACE=sys.argv[4] if len(sys.argv)>4 else "JetBrains Mono"; BOLD=(sys.argv[5]!="0") if len(sys.argv)>5 else True; MINH=float(sys.argv[6]) if len(sys.argv)>6 else 0.0; f=float; S=lambda v:str(v).strip('"')
def setfont(n):
    e=kid(n,'effects')
    if not e: e=['effects']; n.append(e)
    fo=kid(e,'font')
    if not fo: fo=['font',['size','1','1'],['thickness','0.15']]; e.insert(1,fo)
    for k in ('face','bold'):
        x=kid(fo,k)
        if x: fo.remove(x)
    fo.insert(1,['face',q(FACE)])
    if BOLD: fo.append(['bold','yes'])
    sz=kid(fo,'size')
    if sz and float(sz[2])<MINH: sz[1:3]=[str(MINH),str(MINH)]
def silk(n): ly=kid(n,'layer'); return bool(ly and 'SilkS' in S(ly[1]))
nf=0; nm=0
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); A=f(a[3]) if len(a)>3 else 0.0; ref=fp_prop(fp,'Reference')
    for p in kids(fp,'property')+kids(fp,'fp_text'):
        if not silk(p): continue
        setfont(p); nf+=1
        kind=S(p[1]) if p[0]=='property' else 'fp_text:'+S(p[1])
        m=M.get('%s|%s'%(ref,kind))
        if m:
            dx,dy=m['x']-x0,m['y']-y0; t=math.radians(-A)
            lx=dx*math.cos(t)+dy*math.sin(t); ly=-dx*math.sin(t)+dy*math.cos(t)
            pa=kid(p,'at'); pa[1:]=[fm(round(lx,4)),fm(round(ly,4)),fm(m['ang'])]; nm+=1
            e=kid(p,'effects'); j=kid(e,'justify')
            if j: e.remove(j)
            if m.get('just'): e.append(['justify']+m['just'].split())
for g in kids(T,'gr_text'):
    if silk(g): setfont(g); nf+=1
save(sys.argv[2],T,tail); print('fonts set',nf,'moved',nm,'of',len(M))
