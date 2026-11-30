"""Arrangement B, revision 2: U8 / U15 / U16 centres on one vertical line; LDOs 2x2 below the isolators (3V3, 5V at the barrier; +9V, -9V right)."""
import json,os,sys
R=os.path.expanduser('~/mnt/STIM_Rev1/work/pcb2/')
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'plan.py')).read().split('# ---------------------------------------------------------------- common part')[0]
sys.argv=['x',R+'stretched.json',R+'groups.json',R]; exec(src)
T=P(); T.p={k:tuple(v) for k,v in json.load(open(R+'poses_B.json')).items()}
XC=121.75
for ic,g in(('U8','CELL_DAC_U8'),('U15','CELL_ADC_U15'),('U16','CELL_ADC_U16')):
    dx=XC-T.pose(ic)[0]
    for r in G[g]: x,y,rot=T.pose(r); T.put(r,x+dx,y,rot)
    b=T.bbox(G[g]); assert 110.5<=b[0] and b[2]<=138.4,(ic,b)
# LDO 2x2: IC columns at XL / XR, rows at Y1 / Y2
XL,XR,Y1,Y2=109.5,128.0,154.5,163.5
for ic,g,x,y in(('U5','CELL_LDO_U5',XL,Y1),('U4','CELL_LDO_U4',XL,Y2),('U2','CELL_LDO_U2',XR,Y1),('U3','CELL_LDO_U3',XR,Y2)):
    px,py,_=T.pose(ic)
    for r in G[g]: a,b,rot=T.pose(r); T.put(r,a+x-px,b+y-py,rot)
    print(g,[round(v,2) for v in T.bbox(G[g])])
ov=[o for o in overlaps(T) if not o[0].startswith(('TP','D')) or not o[1].startswith(('TP','D'))]; print('overlaps',ov, [o for o in overlaps(T)])
sig,pw,per=hpwl(T); print('signal HPWL %.0f power %.0f'%(sig,pw))
json.dump({r:T.pose(r) for r in T.p},open(R+'poses_B2.json','w'))
