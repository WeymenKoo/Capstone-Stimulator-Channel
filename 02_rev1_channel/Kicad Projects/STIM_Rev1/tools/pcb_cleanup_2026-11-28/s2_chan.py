"""Routing stage S2: local critical analog. ADC REF/REFCAP/REG caps, DAC REF/REFCMP/VCC/VSS/RESET_N, and the U115
current-sense inputs (PUMP_OUT, PUMP_REF) in channel 1, copied to channels 2-4.
usage: s2_local.py in.kicad_pcb out.kicad_pcb project.kicad_pro"""
import sys,copy,uuid,math
from router import Board
from pcbio import *
from kb import fm
from shapely.geometry import Point
from shapely.ops import nearest_points
SRC,DST,PRO=sys.argv[1:4]
B=Board(SRC,PRO)
def connect(net,w,prefer='F',margin=6.0,layers=('F','B')):
    n=0
    for it in range(12):
        G=B.groups(net)
        if len(G)<2: break
        best=None
        for a in range(len(G)):
            for b in range(a+1,len(G)):
                d=min(G[a][x].distance(G[b][y]) for x in 'FB' for y in 'FB' if G[a][x] is not None and G[b][y] is not None)
                if best is None or d<best[0]: best=(d,a,b)
        _,a,b=best
        r=B.route(net,G[a],G[b],w,prefer=prefer,margin=margin,layers=layers)
        if r is None: print('  FAILED',net,'gap %.2f mm'%best[0]); return False
        paths,vias=r; n+=B.add(net,paths,vias,w)
        print('  %-48s %s  %d seg %d via'%(net[-48:],'+'.join(L for L,p in paths),sum(len(p)-1 for L,p in paths),len(vias)))
    return True
P22='/[22] Interface - ADC (2 x AD7606B)/'; P3='/[3] Interface - DAC (DAC81408)/'
if 0:
  for n in('DAC_REF','DAC_REFCMP','DAC_VSS','DAC_VCC','DAC_RESET_N'): connect(P3+n,0.2)
if 0:
 for a in 'AB':
    for n in('REFCAP','REF','REG1','REG2'): connect(P22+'ADC%s_%s'%(a,n),0.2)
# channel 1 sense inputs, then copy to channels 2-4 at their pitch
# route the template on CH2 against the union of every channel's surroundings (CH1 sees the +HV bus, CH4 the board edge)
from shapely import affinity
import re
B.reload(); y2=float(kid(B.FP['U210'],'at')[2]); B.ghost=[]
for c in '134':
    d=y2-float(kid(B.FP['U%s10'%c],'at')[2]); k=int(c)-2
    ren=lambda n:re.sub(r'^/CH(\d)/',lambda m:'/CH%d/'%(int(m.group(1))-k),n) if n else n
    B.ghost+=[(affinity.translate(g,0,d),L,ren(n),kk) for g,L,n,kk in B.items]
before={id(x) for x in B.T}
# routed in channel 2 (it has neighbours above and below), then copied to 1, 3, 4
connect('/CH2/Howland Current Pump/PUMP_OUT',0.3,margin=4.0)
connect('/CH2/Howland Current Pump/PUMP_REF',0.3,margin=5.0)
new=[x for x in B.T if id(x) not in before and isinstance(x,list) and x and x[0] in('segment','via')]
a1=float(kid(B.FP['U210'],'at')[2])
for c in '134':
    dy=float(kid(B.FP['U%s10'%c],'at')[2])-a1
    for x in new:
        n=copy.deepcopy(x)
        for k in('start','end','at'):
            e=kid(n,k)
            if e: e[2]=fm(float(e[2])+dy)
        kid(n,'net')[1]=q(str(kid(x,'net')[1]).strip('"').replace('/CH2/','/CH%s/'%c)); kid(n,'uuid')[1]=q(str(uuid.uuid4()))
        B.T.append(n)
print('channel copy: %d items x 3'%len(new))
save(DST,B.T,B.tail)
