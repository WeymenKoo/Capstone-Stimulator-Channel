"""s3prep.py in out diff.json : undo mon6 (remove its tracks/vias, put the +HV rib runs + vias back) so the monitor lines can be regenerated on another layer."""
import sys,json,math,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import parse,dump
T,tail=load(sys.argv[1]); D=json.load(open(sys.argv[3])); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
tdv=[dump(kid(x,'teardrops')) for x in T if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops')][0]
K=lambda n,a,b:(n,frozenset(((round(a[0],3),round(a[1],3)),(round(b[0],3),round(b[1],3)))))
new={K(n,a,b) for n,l,a,b,w in D['new']}; nv={(n,round(p[0],3),round(p[1],3)) for n,p,s in D['vias']}
hit=0; out=[]
for x in T:
    if isinstance(x,list) and x and x[0]=='segment' and K(nm(x),tuple(map(f,kid(x,'start')[1:3])),tuple(map(f,kid(x,'end')[1:3]))) in new: hit+=1; continue
    if isinstance(x,list) and x and x[0]=='via' and (nm(x),round(f(kid(x,'at')[1]),3),round(f(kid(x,'at')[2]),3)) in nv: hit+=1; continue
    out.append(x)
print('mon6 items removed',hit,'of',len(new)+len(nv))
add=[]
for n,l,a,b,w in D['old']: add.append(parse(f'(segment (start {fm(a[0])} {fm(a[1])}) (end {fm(b[0])} {fm(b[1])}) (width {w}) (layer "{l}") (net "{n}") (uuid "{uuid.uuid4()}"))'))
for n,p,s in D['oldv']: add.append(parse(f'(via (at {fm(p[0])} {fm(p[1])}) (size {s}) (drill 0.3) (layers "F.Cu" "B.Cu") {tdv} (net "{n}") (uuid "{uuid.uuid4()}"))'))
i=max(k for k,x_ in enumerate(out) if isinstance(x_,list) and x_ and x_[0] in('segment','via'))
out[i+1:i+1]=add; save(sys.argv[2],out,tail); print('+HV rib items restored',len(add))
