"""stitch_apply.py in.kicad_pcb out.kicad_pcb stitch.json [drop.json] : place the proposed ground vias and move the parked ground test points."""
import sys,json,uuid,copy; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q
T,tail=load(sys.argv[1]); J=json.load(open(sys.argv[3])); drop=set(map(tuple,json.load(open(sys.argv[4])))) if len(sys.argv)>4 else set()
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
tmpl={}
for v in kids(T,'via'):
    n=nm(v)
    if n in('ISO_GND','GND') and n not in tmpl and float(kid(v,'size')[1])==0.6: tmpl[n]=v
out=[]; n=0
for kind in('transfer','stitch'):
    for it in J[kind]:
        if (round(it['x'],3),round(it['y'],3)) in drop: continue
        v=copy.deepcopy(tmpl.get(it['side']) or tmpl['ISO_GND']); kid(v,'at')[1:3]=[fm(it['x']),fm(it['y'])]; kid(v,'net')[1]=q(it['side']); kid(v,'uuid')[1]=q(str(uuid.uuid4())); out.append(v); n+=1
i=max(k for k,x in enumerate(T) if isinstance(x,list) and x and x[0]=='via'); T[i+1:i+1]=out
m=0
for fp in kids(T,'footprint'):
    r=fp_prop(fp,'Reference')
    if r in J['tp'] and tuple(J['tp'][r]) not in drop:
        a=kid(fp,'at'); a[1:3]=[fm(J['tp'][r][0]),fm(J['tp'][r][1])]; m+=1
save(sys.argv[2],T,tail); print('vias added',n,'test points moved',m)
