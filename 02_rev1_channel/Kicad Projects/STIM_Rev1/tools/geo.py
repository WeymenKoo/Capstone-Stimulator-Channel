"""geo.py : board -> geo.pkl (tracks, vias, pads, zone fills, keepouts, courtyards) for the stitching-via search."""
import sys,math,pickle,json,fnmatch,time
from pcbio import *
t0=time.time(); T,_=load('STIM_Rev1.kicad_pcb'); print('parsed',round(time.time()-t0,1),'s'); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
S=lambda v:str(v).strip('"')
G={'seg':[],'via':[],'pad':[],'fill':[],'keep':[],'crt':[],'tp':{},'fpkeep':[]}
for x in kids(T,'segment'): G['seg'].append((nm(x),S(kid(x,'layer')[1]),f(kid(x,'start')[1]),f(kid(x,'start')[2]),f(kid(x,'end')[1]),f(kid(x,'end')[2]),f(kid(x,'width')[1])))
for v in kids(T,'via'): G['via'].append((nm(v),f(kid(v,'at')[1]),f(kid(v,'at')[2]),f(kid(v,'size')[1]),f(kid(v,'drill')[1])))
def tr(x0,y0,t,px,py): return (x0+px*math.cos(t)+py*math.sin(t),y0-px*math.sin(t)+py*math.cos(t))
for fp in kids(T,'footprint'):
    a=kid(fp,'at'); x0,y0=f(a[1]),f(a[2]); ang=f(a[3]) if len(a)>3 else 0.0; t=math.radians(ang); ref=fp_prop(fp,'Reference'); side=S(kid(fp,'layer')[1])
    for p in kids(fp,'pad'):
        pa=kid(p,'at'); X,Y=tr(x0,y0,t,f(pa[1]),f(pa[2])); pang=f(pa[3]) if len(pa)>3 else 0.0; sz=kid(p,'size'); dr=kid(p,'drill')
        drill=0.0
        if dr:
            nums=[f(v) for v in dr[1:] if isinstance(v,str) and v.replace('.','',1).replace('-','',1).isdigit()]; drill=max(nums) if nums else 0.0
        lay=[S(v) for v in kid(p,'layers')[1:]]
        G['pad'].append((ref,S(p[1]),nm(p),S(p[2]),S(p[3]),X,Y,f(sz[1]),f(sz[2]),pang,drill,lay))
    # courtyard bbox (local) -> rotated polygon
    xs=[];ys=[]
    for k in ('fp_rect','fp_line','fp_poly','fp_circle','fp_arc'):
        for g in kids(fp,k):
            ly=kid(g,'layer')
            if not ly or 'CrtYd' not in S(ly[1]): continue
            for key in ('start','end','center','mid'):
                q=kid(g,key)
                if q: xs.append(f(q[1])); ys.append(f(q[2]))
            pts=kid(g,'pts')
            if pts:
                for q in kids(pts,'xy'): xs.append(f(q[1])); ys.append(f(q[2]))
            if k=='fp_circle':
                c=kid(g,'center'); e=kid(g,'end'); r=math.hypot(f(e[1])-f(c[1]),f(e[2])-f(c[2])); xs+= [f(c[1])-r,f(c[1])+r]; ys+=[f(c[2])-r,f(c[2])+r]
    if xs: G['crt'].append((ref,side,[tr(x0,y0,t,px,py) for px,py in ((min(xs),min(ys)),(max(xs),min(ys)),(max(xs),max(ys)),(min(xs),max(ys)))]))
    sn=kid(fp,'sheetname')
    if ref.startswith('TP'): G['tp'][ref]=(x0,y0,nm(kids(fp,'pad')[0]),S(sn[1]) if sn else '',S(kids(fp,'pad')[0][2]))
    for z in kids(fp,'zone'):
        if kid(z,'keepout'):
            for pg in kids(z,'polygon'): G['fpkeep'].append((ref,[(f(q[1]),f(q[2])) for q in kids(kid(pg,'pts'),'xy')]))
for z in kids(T,'zone'):
    name=S(kid(z,'name')[1]) if kid(z,'name') else ''
    if kid(z,'keepout'):
        ko={S(k[0]):S(k[1]) for k in kid(z,'keepout')[1:]}; lay=[S(v) for v in (kid(z,'layers') or kid(z,'layer'))[1:]]
        for pg in kids(z,'polygon'): G['keep'].append((name,lay,ko,[(f(q[1]),f(q[2])) for q in kids(kid(pg,'pts'),'xy')]))
        continue
    td=kid(z,'attr') is not None
    for fpoly in kids(z,'filled_polygon'):
        G['fill'].append((nm(z),name,S(kid(fpoly,'layer')[1]),td,[(f(q[1]),f(q[2])) for q in kids(kid(fpoly,'pts'),'xy')]))
pro=json.load(open('STIM_Rev1.kicad_pro')); ns=pro['net_settings']; pats=ns.get('netclass_patterns') or []; asg=ns.get('netclass_assignments') or {}
nets={g[0] for k in ('seg','via') for g in G[k]}|{p[2] for p in G['pad']}|{z[0] for z in G['fill']}
G['cls']={n:sorted({p['netclass'] for p in pats if fnmatch.fnmatchcase(n,p['pattern'])}|set(asg.get(n,[]))) for n in nets if n}
pickle.dump(G,open('geo.pkl','wb')); print({k:len(v) for k,v in G.items()},'fills by layer',{l:sum(1 for z in G['fill'] if z[2]==l) for l in ('F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu')},round(time.time()-t0,1),'s')
print('fp keepouts',[(r,[round(v,1) for v in (min(x for x,_ in p),min(y for _,y in p),max(x for x,_ in p),max(y for _,y in p))]) for r,p in G['fpkeep']])
print('keepouts',[(n,ko) for n,l,ko,p in G['keep']][:2])
