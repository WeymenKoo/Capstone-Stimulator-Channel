import sys,re
from kb import *
DST=sys.argv[1]
f=DST+'/lib/lib_sym/STIM_Rev1.kicad_sym'; t=parse(open(f).read())
src=[x for x in kids(t,'symbol') if x[1]=='Conn_01x10'][0]
t[:]=[x for x in t if not(isinstance(x,list) and x[0]=='symbol' and x[1] in('Conn_01x18','Conn_01x15'))]
i=[k for k,x in enumerate(t) if x is src][0]; t.insert(i+1,make_conn(src,15,'Conn_01x15')); open(f,'w').write(dump(t)+'\n')
d=DST+'/lib/lib_fp/STIM_Rev1.pretty/'; s=open(d+'PinHeader_1x10_P2.54mm_Vertical.kicad_mod').read(); n=15; e=2.54*(n-1)
s=s.replace('1x10','1x%d'%n).replace(' 24.24)',' %s)'%fm(e+1.38)).replace(' 24.63)',' %s)'%fm(e+1.77)).replace(' 24.13)',' %s)'%fm(e+1.27)).replace('(at 0 25.24 0)','(at 0 %s 0)'%fm(e+2.38)).replace('(at 0 11.43 90)','(at 0 %s 90)'%fm(e/2))
m=re.search(r'\t\(pad "10".*?\n\t\)\n',s,flags=re.S); pad=m.group(0); extra=''
for k in range(11,n+1): extra+=pad.replace('"10"','"%d"'%k).replace('(at 0 22.86)','(at 0 %s)'%fm(2.54*(k-1)))
open(d+'PinHeader_1x%d_P2.54mm_Vertical.kicad_mod'%n,'w').write(s[:m.end()]+extra+s[m.end():]); print('libs ok')
