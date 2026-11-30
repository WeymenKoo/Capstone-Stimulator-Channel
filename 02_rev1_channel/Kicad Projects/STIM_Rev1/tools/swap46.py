"""swap46.py in out : layer-swap trial (user idea 2026-11-29). PROTOTYPE.
B.Cu -> In3.Cu: monitor / sense lines (I_MONn, V_ELECn_MON, I_RET_SENSE, V_RAILP/N_MON) and ISO_ENABLE.
In3.Cu -> B.Cu: power tracks (-12V, -HV). SPI at the isolators stays on B.Cu. Zones untouched."""
import sys,re,collections; sys.path.insert(0,'.')
from pcbio import *
from ksx import q
T,tail=load(sys.argv[1]); nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
DOWN=re.compile(r'^/(I_MON\d|V_ELEC\d_MON|I_RET_SENSE|V_RAIL[PN]_MON|ISO_ENABLE)$'); UP=set(sys.argv[3:]) or {'-12V','-HV'}
c=collections.Counter()
for x in kids(T,'segment'):
    l=kid(x,'layer'); L=str(l[1]).strip('"'); n=nm(x)
    if L=='B.Cu' and DOWN.match(n): l[1]=q('In3.Cu'); c['L6>L4 '+n.strip('/')[:6]]+=1
    elif L=='In3.Cu' and n in UP: l[1]=q('B.Cu'); c['L4>L6 '+n]+=1
import os
NX=os.environ.get('HVNUDGE')
if NX:                                   # -HV trunk x 141.0 -> NX (45 deg ends kept)
    NX=float(NX); d=141.0-NX; k=0
    for x in kids(T,'segment'):
        if nm(x)!='-HV' or 'B.Cu' not in str(kid(x,'layer')[1]): continue
        P=[kid(x,'start'),kid(x,'end')]; xs=[float(p[1]) for p in P]
        if abs(xs[0]-141.0)>1e-6 and abs(xs[1]-141.0)>1e-6: continue
        diag=abs(abs(float(P[0][1])-float(P[1][1]))-abs(float(P[0][2])-float(P[1][2])))<1e-3 and abs(xs[0]-xs[1])>1e-6
        for p,o in ((P[0],P[1]),(P[1],P[0])):
            if abs(float(p[1])-141.0)<1e-6:
                y=float(p[2])
                # is this point a diagonal endpoint somewhere? shift y so the diagonal stays 45 deg
                p[1]=str(NX); k+=1
    # fix y of the two trunk ends that meet diagonals
    for x in kids(T,'segment'):
        if nm(x)!='-HV' or 'B.Cu' not in str(kid(x,'layer')[1]): continue
        for p in (kid(x,'start'),kid(x,'end')):
            if abs(float(p[1])-NX)<1e-6 and abs(float(p[2])-96.5)<1e-6: p[2]=str(96.5+d)
            if abs(float(p[1])-NX)<1e-6 and abs(float(p[2])-157.5)<1e-6: p[2]=str(157.5-d)
    print('-HV trunk moved to x',NX)
save(sys.argv[2],T,tail); print(dict(c))
