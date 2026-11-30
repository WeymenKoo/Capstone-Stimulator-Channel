"""nudge parts by dx,dy and carry their own ground stub+via. usage: nudge.py in out REF:dx:dy ..."""
import sys
from pcbio import *
from kb import fm
from gconn import padgeo
SRC,DST=sys.argv[1:3]; T,tail=load(SRC); fl=float
FP={fp_prop(f,'Reference'):f for f in kids(T,'footprint')}
for a in sys.argv[3:]:
    r,dx,dy=a.split(':'); dx,dy=fl(dx),fl(dy); f=FP[r]
    gp=[p for p in padgeo(f) if p['net']=='ISO_GND']
    at=kid(f,'at'); at[1]=fm(fl(at[1])+dx); at[2]=fm(fl(at[2])+dy)
    moved=0
    for p in gp:
        x0,x1,y0,y1=p['x']-0.6,p['x']+0.6,p['y']-1.6,p['y']+0.6
        for s in kids(T,'segment')+kids(T,'via'):
            if str(kid(s,'net')[1]).strip('"')!='ISO_GND': continue
            pts=[kid(s,k) for k in('start','end','at') if kid(s,k)]
            if all(x0<=fl(e[1])<=x1 and y0<=fl(e[2])<=y1 for e in pts):
                for e in pts: e[1]=fm(fl(e[1])+dx); e[2]=fm(fl(e[2])+dy)
                moved+=1
    print(r,'moved',dx,dy,'+',moved,'ground items')
save(DST,T,tail)
