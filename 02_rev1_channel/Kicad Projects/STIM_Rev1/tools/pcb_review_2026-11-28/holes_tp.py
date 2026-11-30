"""Mounting holes: keep-out re-centred on the hole (the rule area inside the footprint is in board coordinates and was left
behind when the holes were moved); mask opening = keep-out diameter, so the ring is bare FR4 (no copper, no mask).
ISO_GND test points: parked off the board in a row, their stubs / teardrops removed. usage: holes_tp.py in out"""
import sys,math
from pcbio import *
from kb import fm
from gconn import padgeo
SRC,DST=sys.argv[1:3]; T,tail=load(SRC); fl=float
for f in kids(T,'footprint'):
    r=fp_prop(f,'Reference')
    if not(r.startswith('H') and fp_prop(f,'Value').startswith('M3')): continue
    cx,cy=fl(kid(f,'at')[1]),fl(kid(f,'at')[2]); rad=0
    for z in kids(f,'zone'):
        P=kids(kid(kid(z,'polygon'),'pts'),'xy'); mx=sum(fl(p[1]) for p in P)/len(P); my=sum(fl(p[2]) for p in P)/len(P)
        rad=max(math.hypot(fl(p[1])-mx,fl(p[2])-my) for p in P)
        for p in P: p[1]=fm(fl(p[1])-mx+cx); p[2]=fm(fl(p[2])-my+cy)
        for fp_ in kids(z,'filled_polygon'): z.remove(fp_)
        if abs(mx-cx)+abs(my-cy)>0.01: print(r,'keep-out moved %.2f, %.2f mm onto the hole'%(cx-mx,cy-my))
    for p in kids(f,'pad'):
        d=fl(kid(p,'size')[1]); m=round(rad-d/2,3)
        for old in kids(p,'solder_mask_margin'): p.remove(old)
        p.append(['solder_mask_margin',fm(m)])
    print(r,'at',(cx,cy),'keep-out r %.2f, mask opening dia %.2f'%(rad,2*rad))
park=[f for f in kids(T,'footprint') if fp_prop(f,'Reference').startswith('TP') and fp_prop(f,'Value')=='ISO_GND']
boxes=[]
for f in park:
    for p in padgeo(f): boxes.append((p['x']-p['w']/2-0.05,p['y']-p['h']/2-0.05,p['x']+p['w']/2+0.05,p['y']+p['h']/2+0.05))
inb=lambda x,y:any(b[0]<=x<=b[2] and b[1]<=y<=b[3] for b in boxes)
n0=len(T)
def touching(x):
    if not(isinstance(x,list) and x) or not kid(x,'net') or str(kid(x,'net')[1]).strip('"')!='ISO_GND': return False
    if x[0]=='segment': return inb(fl(kid(x,'start')[1]),fl(kid(x,'start')[2])) or inb(fl(kid(x,'end')[1]),fl(kid(x,'end')[2]))
    if x[0]=='zone' and kid(x,'attr') is not None and 'teardrop' in str(kid(x,'attr')): return any(inb(fl(p[1]),fl(p[2])) for p in kids(kid(kid(x,'polygon'),'pts'),'xy'))
    return False
T[:]=[x for x in T if not touching(x)]
small=sorted([f for f in park if len(kids(f,'pad'))==1],key=lambda f:fp_prop(f,'Reference')); big=[f for f in park if len(kids(f,'pad'))>1]
for i,f in enumerate(small): kid(f,'at')[1:3]=[fm(100+6*i),fm(197)]
for i,f in enumerate(big): kid(f,'at')[1:3]=[fm(110+20*i),fm(207)]
print('parked',[fp_prop(f,'Reference') for f in small+big],'| removed stubs/teardrops:',n0-len(T))
save(DST,T,tail)
