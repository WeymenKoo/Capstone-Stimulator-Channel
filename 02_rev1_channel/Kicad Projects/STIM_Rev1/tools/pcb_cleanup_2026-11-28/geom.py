"""Dump board geometry (footprint courtyards, pads, tracks, zones) as JSON for planning and plots."""
import sys,os,math,json,collections
from pcbio import *
def fl(v): return float(v)
def xf(f):
    a=kid(f,'at'); x,y=fl(a[1]),fl(a[2]); r=math.radians(fl(a[3]) if len(a)>3 else 0); c,s=math.cos(r),math.sin(r)
    return lambda px,py:(x+px*c+py*s,y-px*s+py*c)
def crt(f):
    g=xf(f); pts=[]
    for k in('fp_line','fp_rect','fp_poly','fp_circle','fp_arc'):
        for e in kids(f,k):
            if 'CrtYd' not in str(kid(e,'layer')): continue
            if k=='fp_circle':
                c=kid(e,'center'); en=kid(e,'end'); rr=math.hypot(fl(en[1])-fl(c[1]),fl(en[2])-fl(c[2])); pts+=[g(fl(c[1])+dx,fl(c[2])+dy) for dx in(-rr,rr) for dy in(-rr,rr)]
            elif k=='fp_poly': pts+=[g(fl(p[1]),fl(p[2])) for p in kids(kid(e,'pts'),'xy')]
            elif k=='fp_rect':
                s,en=kid(e,'start'),kid(e,'end'); pts+=[g(fl(s[1]),fl(s[2])),g(fl(en[1]),fl(en[2])),g(fl(s[1]),fl(en[2])),g(fl(en[1]),fl(s[2]))]
            else:
                for n in('start','end','mid'):
                    p=kid(e,n)
                    if p: pts.append(g(fl(p[1]),fl(p[2])))
    if not pts:
        for p in kids(f,'pad'):
            a=kid(p,'at'); sz=kid(p,'size'); h=max(fl(sz[1]),fl(sz[2]))/2; pts+=[g(fl(a[1])+dx,fl(a[2])+dy) for dx in(-h,h) for dy in(-h,h)]
    if not pts: pts=[g(0,0)]
    return [min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
def dump(T):
    out=dict(fp=[],seg=[],via=[],zone=[],edge=[])
    for f in kids(T,'footprint'):
        g=xf(f); a=kid(f,'at'); sn=kid(f,'sheetname')
        pads=[]
        for p in kids(f,'pad'):
            pa=kid(p,'at'); n=kid(p,'net'); sz=kid(p,'size'); pads.append([str(p[1]).strip('"'),*[round(v,4) for v in g(fl(pa[1]),fl(pa[2]))],str(n[1]).strip('"') if n else '',fl(sz[1]),fl(sz[2]),str(p[2])])
        out['fp'].append(dict(ref=fp_prop(f,'Reference'),val=fp_prop(f,'Value'),lib=str(f[1]).strip('"'),sheet=str(sn[1]).strip('"') if sn else '/',x=fl(a[1]),y=fl(a[2]),rot=fl(a[3]) if len(a)>3 else 0,layer=str(kid(f,'layer')[1]).strip('"'),bb=[round(v,3) for v in crt(f)],pads=pads,locked=kid(f,'locked') is not None))
    for s in kids(T,'segment'): out['seg'].append([fl(kid(s,'start')[1]),fl(kid(s,'start')[2]),fl(kid(s,'end')[1]),fl(kid(s,'end')[2]),fl(kid(s,'width')[1]),str(kid(s,'layer')[1]).strip('"'),str(kid(s,'net')[1]).strip('"')])
    for v in kids(T,'via'): out['via'].append([fl(kid(v,'at')[1]),fl(kid(v,'at')[2]),str(kid(v,'net')[1]).strip('"')])
    for z in kids(T,'zone'):
        nm=kid(z,'name'); pts=[(fl(p[1]),fl(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]; ly=kid(z,'layers') or kid(z,'layer')
        out['zone'].append(dict(name=str(nm[1]).strip('"') if nm else '',net=str(kid(z,'net')[1]).strip('"') if kid(z,'net') else '',layers=[str(v).strip('"') for v in ly[1:]],keepout=kid(z,'keepout') is not None,pts=pts if len(pts)<40 else [],bb=[min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]))
    for k in('gr_line','gr_arc','gr_rect','gr_poly','gr_text'):
        for g_ in kids(T,k):
            ly=str(kid(g_,'layer')[1]).strip('"') if kid(g_,'layer') else ''
            if k=='gr_text': out['edge'].append(['text',ly,str(g_[1])[:60],*[fl(v) for v in kid(g_,'at')[1:3]]])
            else: out['edge'].append([k,ly]+[[c[0]]+[fl(v) for v in c[1:3]] for c in g_[1:] if isinstance(c,list) and c[0] in('start','end','mid')])
    return out
if __name__=='__main__':
    T,_=load(sys.argv[1]); json.dump(dump(T),open(sys.argv[2],'w'))
