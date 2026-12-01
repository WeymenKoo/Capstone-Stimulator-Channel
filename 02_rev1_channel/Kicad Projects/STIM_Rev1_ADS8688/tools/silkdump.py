"""silkdump.py board out.pkl : every text on a silkscreen layer (footprint Reference/Value/user fields and fp_text, board gr_text):
owner, kind, text, abs pos, rot, layer, font face/size/thickness/bold, justify, hidden; plus footprint pose and side."""
import sys,math,pickle; sys.path.insert(0,'.')
from pcbio import *; from ksx import dump
T,tail=load(sys.argv[1]); f=float; S=lambda v:str(v).strip('"')
def font(n):
    e=kid(n,'effects'); fo=kid(e,'font') if e else None
    if not fo: return (None,None,None,False)
    fa=kid(fo,'face'); sz=kid(fo,'size'); th=kid(fo,'thickness'); b=kid(fo,'bold')
    return (S(fa[1]) if fa else None,(f(sz[1]),f(sz[2])) if sz else None,f(th[1]) if th else None,bool(b and S(b[1])=='yes'))
def just(n):
    e=kid(n,'effects'); j=kid(e,'justify') if e else None; return ' '.join(S(x) for x in j[1:]) if j else ''
def hidden(n):
    h=kid(n,'hide'); 
    if h: return S(h[1])=='yes' if len(h)>1 else True
    e=kid(n,'effects'); return bool(e and (kid(e,'hide') or 'hide' in [S(x) for x in e[1:] if not isinstance(x,list)]))
R=[];FP=[]
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); ang=f(a[3]) if len(a)>3 else 0; ref=fp_prop(fp,'Reference'); side=S(kid(fp,'layer')[1])
    FP.append((ref,S(fp[1]),x0,y0,ang,side))
    for p in kids(fp,'property')+kids(fp,'fp_text'):
        ly=kid(p,'layer'); 
        if not ly or 'Silk' not in S(ly[1]): continue
        pa=kid(p,'at'); 
        kind=S(p[1]) if p[0]=='property' else 'fp_text:'+S(p[1]); txt=S(p[2])
        R.append((ref,kind,txt,f(pa[1]),f(pa[2]),f(pa[3]) if len(pa)>3 else 0,S(ly[1]),font(p),just(p),hidden(p),(x0,y0,ang,side)))
for g in kids(T,'gr_text'):
    ly=kid(g,'layer'); 
    if not ly or 'Silk' not in S(ly[1]): continue
    pa=kid(g,'at'); R.append(('BOARD','gr_text',S(g[1]),f(pa[1]),f(pa[2]),f(pa[3]) if len(pa)>3 else 0,S(ly[1]),font(g),just(g),False,None))
pickle.dump((R,FP),open(sys.argv[2],'wb'))
import collections
vis=[r for r in R if not r[9]]
print('silk texts',len(R),'visible',len(vis))
print('fonts (visible):',collections.Counter((r[7][0],r[7][1],r[7][2],r[7][3]) for r in vis).most_common(12))
print('kinds:',collections.Counter(r[1] if not r[1].startswith('fp_text') else 'fp_text' for r in vis).most_common())
for r in vis:
    if r[0] in('U8','U15','U16') or (r[10] and 112<r[10][0]<132 and 64<r[10][1]<112): print(r[0],r[1],repr(r[2][:30]),'(%.3f,%.3f) r%g'%(r[3],r[4],r[5]),r[6],r[7],r[8],'| fp',r[10])
