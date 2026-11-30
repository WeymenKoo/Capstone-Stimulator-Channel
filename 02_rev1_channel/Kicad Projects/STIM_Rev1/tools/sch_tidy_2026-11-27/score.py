"""Style score for a .kicad_sch sheet (optionally only inside a region given in grid units)."""
import sys, collections, math
from kb import *
CW=0.84   # measured: JetBrains Mono at 1.27 mm is ~1.06 mm per character = 0.84 gu
def score(path,region=None):
    S=Sheet(path); t=S.t
    def inr(x,y): return region is None or (region[0]<=x<=region[2] and region[1]<=y<=region[3])
    ws=[]
    for w in kids(t,'wire'):
        p=[(float(a[1])/G,float(a[2])/G) for a in kids(kid(w,'pts'),'xy')]
        if inr(*p[0]) and inr(*p[1]): ws.append(p)
    diag=sum(1 for a,b in ws if abs(a[0]-b[0])>1e-6 and abs(a[1]-b[1])>1e-6)
    ends=collections.Counter()
    for a,b in ws: ends[(round(a[0],3),round(a[1],3))]+=1; ends[(round(b[0],3),round(b[1],3))]+=1
    js=[(round(float(kid(j,'at')[1])/G,3),round(float(kid(j,'at')[2])/G,3)) for j in kids(t,'junction')]
    js=[j for j in js if inr(*j)]
    four=sum(1 for j in js if ends[j]>=4)
    pts=[p for w in ws for p in w]+js
    labs=[]
    for k in ('label','hierarchical_label','global_label'):
        for l in kids(t,k):
            a=kid(l,'at'); x,y=float(a[1])/G,float(a[2])/G
            if inr(x,y): labs.append((round(x,3),round(y,3),k,str(l[1]),a[3])); pts.append((x,y))
    parts=[]
    for r,n in S.syms.items():
        a=kid(n,'at'); x,y=float(a[1])/G,float(a[2])/G
        if inr(x,y):
            pts.append((x,y))
            if not r.startswith('#'): parts.append(r)
    off=sum(1 for x,y in pts if abs(x-round(x))>1e-3 or abs(y-round(y))>1e-3)
    cx=collections.Counter(l[0] for l in labs); col=sum(1 for l in labs if cx[l[0]]>=3)
    longest=max([abs(a[0]-b[0])+abs(a[1]-b[1]) for a,b in ws] or [0])
    # estimated text boxes: labels and visible ref/value text
    boxes=[]
    for x,y,k,name,ang in labs:
        w=len(name)*CW+(2.2 if k!='label' else 0); h=1.2
        if k=='label': y0,y1=y-h-0.15,y-0.15
        else: y0,y1=y-h/2,y+h/2
        boxes.append((x-w,y0,x,y1,name) if ang=='180' else (x,y0,x+w,y1,name))
    for r,n in S.syms.items():
        a=kid(n,'at')
        if not inr(float(a[1])/G,float(a[2])/G): continue
        for p in kids(n,'property'):
            hd=kid(p,'hide')
            if (hd and hd[1]=='yes') or not str(p[2]): continue
            if r.startswith('#') and p[1]=='Reference': continue
            pa=kid(p,'at'); x,y=float(pa[1])/G,float(pa[2])/G; w=len(str(p[2]))*CW; j=kid(kid(p,'effects'),'justify'); j=j[1:] if j else []
            if len(pa)>3 and pa[3] in('90','270'): continue
            if kid(n,'at')[3]=='180': j=['right' if z=='left' else 'left' if z=='right' else z for z in j]      # KiCad mirrors field justification on 180-degree parts
            x0=x if 'left' in j else x-w if 'right' in j else x-w/2
            boxes.append((x0,y-0.6,x0+w,y+0.6,r+':'+str(p[2])))
    def ov(a,b): return a[0]<b[2]-0.05 and b[0]<a[2]-0.05 and a[1]<b[3]-0.05 and b[1]<a[3]-0.05
    tov=[(a[4],b[4]) for i,a in enumerate(boxes) for b in boxes[i+1:] if ov(a,b)]
    wov=[]
    for b in boxes:
        for p,r in ws:
            x0,x1=sorted((p[0],r[0])); y0,y1=sorted((p[1],r[1]))
            if x0<b[2]-0.3 and x1>b[0]+0.3 and y0<b[3]-0.1 and y1>b[1]+0.1: wov.append(b[4]); break
    return dict(parts=len(parts),wires=len(ws),wires_per_part=round(len(ws)/max(1,len(parts)),2),diagonal=diag,four_way=four,off_grid=off,
                labels=len(labs),label_cols_pct=round(100*col/max(1,len(labs))),longest_wire_mm=round(longest*G,1),text_overlaps=len(tov),text_on_wire=len(wov),_tov=tov[:8],_wov=wov[:8])
if __name__=='__main__':
    reg=tuple(float(v) for v in sys.argv[2].split(',')) if len(sys.argv)>2 else None
    r=score(sys.argv[1],reg); print({k:v for k,v in r.items()})
