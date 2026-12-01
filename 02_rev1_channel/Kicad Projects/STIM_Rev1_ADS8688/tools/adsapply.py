"""adsapply.py geom.pkl [in.kicad_pcb out.kicad_pcb] : ISO SPI to the two ADS8688 + ISO_ADC_RST from U19 pin 12.
Without board args: check only. Removes the 4 stale ISO_ADC_RST segments that ran from U20 pin 12 (now unconnected) to J4 pin 12."""
import sys,math,uuid; sys.path.insert(0,'.'); a=sys.argv; sys.argv=[a[0],a[1]]
import adsplan as A
X=dict(C=113.0,R=113.75,M=114.5,S=115.5,I=116.75); YV=124.5
R=A.build(X,YV)
p=A.pin('U19','12','ISO_ADC_RST'); j=A.pin('J4','12','ISO_ADC_RST'); v=(102.25,126.0); d=j[1]-v[1]
sg,vs=R['ISO_ADC_RST']
sg+=[('F.Cu',p,(101.35,p[1])),('F.Cu',(101.35,p[1]),(101.6,p[1]-0.25)),('F.Cu',(101.6,p[1]-0.25),(101.6,126.65)),('F.Cu',(101.6,126.65),v),
     ('B.Cu',v,(j[0]-d,v[1])),('B.Cu',(j[0]-d,v[1]),j)]
vs.append(v)
STALE=[((100.15,143.135),(103.365,143.135)),((103.365,143.135),(105.5,141.0)),((105.5,141.0),(105.5,134.04)),((105.5,134.04),(108.5,131.04))]
near=lambda s,t: any(all(math.dist(u,w)<0.01 for u,w in zip(o,t)) for o in (((s[2],s[3]),(s[4],s[5])),((s[4],s[5]),(s[2],s[3]))))
A.S=[s for s in A.S if not(s[1]=='/ISO_ADC_RST' and any(near(s,t) for t in STALE))]
print('worst',A.check(R,True))
if len(a)>3:
    from pcbio import *; from kb import fm; from ksx import parse,dump
    T,tail=load(a[2]); f=float
    nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
    tdv=[dump(kid(x,'teardrops')) for x in T if isinstance(x,list) and x and x[0]=='via' and kid(x,'teardrops')][0]
    rm=0
    for i in range(len(T)-1,-1,-1):
        x=T[i]
        if isinstance(x,list) and x and x[0]=='segment' and nm(x)=='/ISO_ADC_RST':
            s=(0,0,f(kid(x,'start')[1]),f(kid(x,'start')[2]),f(kid(x,'end')[1]),f(kid(x,'end')[2]))
            if any(near(s,t) for t in STALE): del T[i]; rm+=1
    out=[]
    for net,(sg,vs) in R.items():
        for L,p1,p2 in sg: out.append(parse(f'(segment (start {fm(p1[0])} {fm(p1[1])}) (end {fm(p2[0])} {fm(p2[1])}) (width 0.2) (layer "{L}") (net "/{net}") (uuid "{uuid.uuid4()}"))'))
        for q in vs: out.append(parse(f'(via (at {fm(q[0])} {fm(q[1])}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") {tdv} (net "/{net}") (uuid "{uuid.uuid4()}"))'))
    i=max(k for k,x in enumerate(T) if isinstance(x,list) and x and x[0]=='segment')
    T[i+1:i+1]=out; save(a[3],T,tail); print('removed',rm,'added',len(out))
import json; json.dump({n:{'segs':sg,'vias':vs} for n,(sg,vs) in R.items()},open(a[1].replace('geom.pkl','plan.json'),'w'))
