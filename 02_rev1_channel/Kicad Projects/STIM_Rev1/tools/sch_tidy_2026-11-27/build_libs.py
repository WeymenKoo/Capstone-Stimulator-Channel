import sys,copy
from kb import *
DST=sys.argv[1]
# symbol library
f=DST+'/lib/lib_sym/STIM_Rev1.kicad_sym'; t=parse(open(f).read())
if not [x for x in kids(t,'symbol') if x[1]=='Conn_01x18']:
    src=[x for x in kids(t,'symbol') if x[1]=='Conn_01x10'][0]
    n=copy.deepcopy(src); n[1]=q('Conn_01x18')
    prop(n,'Value')[2]=q('Conn_01x18'); kid(prop(n,'Value'),'at')[1:3]=['0','-25.4']; kid(prop(n,'Reference'),'at')[1:3]=['0','22.86']
    prop(n,'Description')[2]=q(str(prop(n,'Description')[2]).replace('01x10','01x18'))
    u=kid(n,'symbol'); u[1]=q('Conn_01x18_1_1'); rs=kids(u,'rectangle'); ps=kids(u,'pin'); body,small,pt=rs[0],rs[1],ps[0]
    u[:]=[u[0],u[1]]
    b=copy.deepcopy(body); kid(b,'start')[1:]=['-1.27','21.59']; kid(b,'end')[1:]=['1.27','-24.13']; u.append(b)
    for i in range(18):
        y=20.32-2.54*i; r=copy.deepcopy(small); kid(r,'start')[1:]=['-1.27',fm(y+0.127)]; kid(r,'end')[1:]=['0',fm(y-0.127)]; u.append(r)
    for i in range(18):
        y=20.32-2.54*i; p=copy.deepcopy(pt); kid(p,'at')[1:]=['-5.08',fm(y),'0']; kid(p,'name')[1]=q('Pin_%d'%(i+1)); kid(p,'number')[1]=q(str(i+1)); u.append(p)
    i=[k for k,x in enumerate(t) if x is src][0]; t.insert(i+1,n)
    open(f,'w').write(dump(t)+'\n'); print('lib symbol added')
# footprint
import re
d=DST+'/lib/lib_fp/STIM_Rev1.pretty/'
s=open(d+'PinHeader_1x10_P2.54mm_Vertical.kicad_mod').read()
s=s.replace('1x10','1x18').replace(' 24.24)',' 44.56)').replace(' 24.63)',' 44.95)').replace(' 24.13)',' 44.45)').replace('(at 0 25.24 0)','(at 0 45.56 0)').replace('(at 0 11.43 90)','(at 0 21.59 90)')
m=re.search(r'\t\(pad "10".*?\n\t\)\n',s,flags=re.S); pad=m.group(0); extra=''
for i in range(11,19): extra+=pad.replace('"10"','"%d"'%i).replace('(at 0 22.86)','(at 0 %s)'%fm(2.54*(i-1)))
s=s[:m.end()]+extra+s[m.end():]
open(d+'PinHeader_1x18_P2.54mm_Vertical.kicad_mod','w').write(s); print('footprint pads',len(re.findall(r'\(pad "',s)))
