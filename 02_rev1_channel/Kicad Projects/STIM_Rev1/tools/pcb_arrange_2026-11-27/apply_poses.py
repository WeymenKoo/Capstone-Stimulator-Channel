"""Apply a pose file (ref -> x,y,rot) to a board. usage: apply_poses.py in.kicad_pcb poses.json out.kicad_pcb"""
import sys,json
from pcbio import *
from kb import fm
T,tail=load(sys.argv[1]); poses=json.load(open(sys.argv[2]))
def set_pose(f,X,Y,r):
    a=kid(f,'at'); old=float(a[3]) if len(a)>3 else 0.0; a[1:]=[fm(X),fm(Y)]+([fm(r)] if r else [])
    d=r-old
    if not d: return
    for p in kids(f,'pad'):
        pa=kid(p,'at'); pr=float(pa[3]) if len(pa)>3 else 0.0; nr=(pr+d)%360; pa[1:]=[pa[1],pa[2]]+([fm(nr)] if nr else [])
    for p in kids(f,'property')+kids(f,'fp_text'):
        pa=kid(p,'at')
        if pa is not None:
            pr=float(pa[3]) if len(pa)>3 else 0.0; nr=(pr+d)%360; pa[1:]=[pa[1],pa[2],fm(nr)]
n=0
for f in kids(T,'footprint'):
    r=fp_prop(f,'Reference')
    if r in poses: set_pose(f,*poses[r]); n+=1
assert n==len(poses); save(sys.argv[3],T,tail); print('posed',n)
