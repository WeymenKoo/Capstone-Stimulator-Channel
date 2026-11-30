import sys,collections
from ksx import *
f=sys.argv[1]; t=parse(open(f).read())
print('top kinds:',collections.Counter(x[0] for x in t if isinstance(x,list)))
ls=kid(t,'lib_symbols')
print('lib symbols:',[s[1] for s in kids(ls,'symbol')])
for s in kids(t,'symbol'):
    ref=prop(s,'Reference')[2]; val=prop(s,'Value')[2]
    at=kid(s,'at')[1:]; mir=kid(s,'mirror'); un=kid(s,'unit')[1]
    inst=kid(s,'instances'); n=len(kids(kid(inst,'project'),'path'))
    print(f"  {ref:9} {kid(s,'lib_id')[1]:28} at={at} mir={mir[1] if mir else '-'} unit={un} inst={n} val={val[:40]}")
for k in ('label','global_label','hierarchical_label'):
    print(k, sorted(collections.Counter(x[1] for x in kids(t,k)).items()))
for k in ('polyline','rectangle','text','text_box','no_connect','junction','sheet','image','arc','circle'):
    xs=kids(t,k)
    if xs: print(k,len(xs), [ (x[1][:60] if k in('text','text_box') else '') for x in xs][:12])
