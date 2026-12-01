"""adstext.py sheet.kicad_sch : move the Reference/Value text of C71 and C80 up 2.54 mm so the value no longer runs into the next cap's ISO_GND label. Text only."""
import sys,re
p=sys.argv[1]; s=open(p).read(); n=0
for ref,x in (('C71','137.795'),('C80','315.595')):
    i=s.index('(property "Reference" "%s"'%ref)
    for old,new in (('(at %s 121.92 0)'%x,'(at %s 119.38 0)'%x),('(at %s 124.46 0)'%x,'(at %s 121.92 0)'%x)):
        j=s.index(old,i); assert j-i<1500,(ref,old,j-i); s=s[:j]+new+s[j+len(old):]; n+=1
open(p,'w').write(s); print('moved',n)
