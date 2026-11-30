"""td_curved.py in out : every via gets a teardrop block (KiCad only draws teardrops on vias that carry one), and all pad / via teardrops use curved edges."""
import sys,copy; sys.path.insert(0,'.')
from pcbio import *
T,tail=load(sys.argv[1])
tmpl=None; nv=0; nc=0
for x in T:
    if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops'): tmpl=kid(x,'teardrops'); break
def curve(td):
    global nc
    c=kid(td,'curved_edges')
    if c and str(c[1])!='yes': c[1]='yes'; nc+=1
for x in T:
    if not isinstance(x,list) or not x: continue
    if x[0]=='via':
        if not kid(x,'teardrops'):
            i=[k for k,z in enumerate(x) if isinstance(z,list) and z[0]=='net'][0]; x.insert(i,copy.deepcopy(tmpl)); nv+=1
        curve(kid(x,'teardrops'))
    if x[0]=='footprint':
        for p in kids(x,'pad'):
            if kid(p,'teardrops'): curve(kid(p,'teardrops'))
save(sys.argv[2],T,tail); print('vias given a teardrop block',nv,'blocks switched to curved',nc)
