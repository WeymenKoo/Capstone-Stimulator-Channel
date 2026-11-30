"""After rep2: (1) +12V In2 branch y 99.875+27k -> meets the replicated via at y 101+27k with a 45 deg jog;
(2) ISO_GND via at (208.5, 75.575+27k) sits on the +HV B.Cu bus (x 208.3): delete it, run its F.Cu stub to the ISO_GND via at (210.25, 75.75+27k)."""
import sys,copy; sys.path.insert(0,'.')
from pcbio import *
from ksx import q
b,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else None)
def P(x,k): a=kid(x,k); return f(a[1]),f(a[2])
def setp(x,k,p): a=kid(x,k); a[1]=f'{p[0]:.4f}'.rstrip('0').rstrip('.'); a[2]=f'{p[1]:.4f}'.rstrip('0').rstrip('.')
near=lambda a,c:abs(a[0]-c[0])<1e-3 and abs(a[1]-c[1])<1e-3
out=[];n12=0;nv=0
for x in b:
    if isinstance(x,list) and x and x[0]=='segment' and nm(x)=='+12V' and 'In2' in str(kid(x,'layer')[1]):
        s,e=P(x,'start'),P(x,'end')
        hit=[k for k in (1,2,3) if {s,e}=={(211.84,99.875+27*(k-1)),(228.8,99.875+27*(k-1))} or (near(s,(211.84,99.875+27*(k-1))) and near(e,(228.8,99.875+27*(k-1)))) or (near(e,(211.84,99.875+27*(k-1))) and near(s,(228.8,99.875+27*(k-1))))]
        if hit:
            Y=99.875+27*(hit[0]-1); a=copy.deepcopy(x); c=copy.deepcopy(x)
            setp(a,'start',(211.84,Y+1.125)); setp(a,'end',(227.675,Y+1.125))
            setp(c,'start',(227.675,Y+1.125)); setp(c,'end',(228.8,Y))
            for z in (a,c):
                u=kid(z,'uuid'); 
                if u: import uuid; u[1]=q(str(uuid.uuid4()))
            out+= [a,c]; n12+=1; continue
    if isinstance(x,list) and x and x[0]=='via' and nm(x)=='ISO_GND':
        p=P(x,'at')
        if any(near(p,(208.5,75.575+27*k)) for k in range(4)): nv+=1; continue
    if isinstance(x,list) and x and x[0]=='segment' and nm(x)=='ISO_GND' and str(kid(x,'layer')[1]).strip('"')=='F.Cu':
        s,e=P(x,'start'),P(x,'end'); k=[k for k in range(4) if {tuple(round(v,3) for v in s),tuple(round(v,3) for v in e)}=={(208.5,round(76.5+27*k,3)),(208.5,round(75.575+27*k,3))}]
        if k:
            k=k[0]; a=copy.deepcopy(x); c=copy.deepcopy(x)
            setp(a,'start',(208.5,76.5+27*k)); setp(a,'end',(209.25,75.75+27*k))
            setp(c,'start',(209.25,75.75+27*k)); setp(c,'end',(210.25,75.75+27*k))
            import uuid
            for z in (a,c):
                u=kid(z,'uuid')
                if u: u[1]=q(str(uuid.uuid4()))
            out+=[a,c]; continue
    out.append(x)
b[:]=out; save(sys.argv[2],b,tail); print('12V branches',n12,'vias removed',nv)
