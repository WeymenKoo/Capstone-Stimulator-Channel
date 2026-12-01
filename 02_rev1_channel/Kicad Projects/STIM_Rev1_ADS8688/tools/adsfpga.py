"""adsfpga.py geom.pkl [in out] : FPGA-side ADC_RST to U19 pin 5. The old GND via at (89.25,128.5) (left from when pin 5 was GND) becomes an ADC_RST via;
B.Cu run to a new via on the existing ADC_RST track at x 83.25."""
import sys,math,uuid; sys.path.insert(0,'.'); a=sys.argv; sys.argv=[a[0],a[1]]
import adsplan as A
NET='/[2] Interface - FPGA J3 & SPI Isolator/ADC_RST'; v1=(89.25,128.5); v2=(83.25,130.25)
A.V=[v for v in A.V if not(math.dist((v[1],v[2]),v1)<0.01)]
sg=[('B.Cu',v1,(85.0,128.5)),('B.Cu',(85.0,128.5),v2)]
for L,p,q in sg: print(L,p,q,A.gseg(NET,L,p,q,0.2))
for v in (v1,v2): print('via',v,A.gvia(NET,v))
if len(a)>3:
    from pcbio import *; from kb import fm; from ksx import parse,dump
    T,tail=load(a[2]); f=float
    tdv=[dump(kid(x,'teardrops')) for x in T if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops')][0]
    rm=0
    for i in range(len(T)-1,-1,-1):
        x=T[i]
        if isinstance(x,list) and x and x[0]=='via' and math.dist((f(kid(x,'at')[1]),f(kid(x,'at')[2])),v1)<0.01: print('removing',dump(kid(x,'net'))); del T[i]; rm+=1
    out=[parse(f'(segment (start {fm(p[0])} {fm(p[1])}) (end {fm(q[0])} {fm(q[1])}) (width 0.2) (layer "{L}") (net "{NET}") (uuid "{uuid.uuid4()}"))') for L,p,q in sg]
    out+=[parse(f'(via (at {fm(q[0])} {fm(q[1])}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") {tdv} (net "{NET}") (uuid "{uuid.uuid4()}"))') for q in (v1,v2)]
    i=max(k for k,x in enumerate(T) if isinstance(x,list) and x and x[0]=='segment')
    T[i+1:i+1]=out; save(a[3],T,tail); print('removed',rm,'added',len(out))
