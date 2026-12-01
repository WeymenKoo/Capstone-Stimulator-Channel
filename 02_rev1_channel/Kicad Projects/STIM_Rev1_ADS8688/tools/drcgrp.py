"""drcgrp.py new.json base.json : new violations grouped by type + net pair, with locations."""
import json,sys,collections,re
def key(v):
    nets=sorted(set(re.findall(r'\[([^\]]+)\]',' '.join(i['description'] for i in v['items']))))
    nets=[re.sub(r'/CH\d/.*/','CHx/',n) for n in nets]; nets=[re.sub(r'(I_MON|V_ELEC)\d','\\1n',n) for n in nets]
    lay=sorted(set(re.findall(r' on ([\w.]+(?: - [\w.]+)?)',' '.join(i['description'] for i in v['items']))))
    return (v['type'],v['description'][:48],' ~ '.join(nets),' / '.join(lay))
def L(fn):
    b=json.load(open(fn)); w=collections.defaultdict(list); ident=collections.Counter()
    for v in b['violations']:
        if v['type'].startswith('lib_'): continue
        idk=v['type']+'|'+'|'.join(sorted(i['description'][:60]+'@%.2f,%.2f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
        ident[idk]+=1; w[idk]=(key(v),(round(v['items'][0]['pos']['x'],1),round(v['items'][0]['pos']['y'],1)))
    return ident,w,len(b['unconnected_items']),b
i1,w1,u1,b1=L(sys.argv[1]); i0,w0,u0,_=L(sys.argv[2])
print('unconnected',u0,'->',u1)
G=collections.defaultdict(list)
for k in i1-i0: G[w1[k][0]].append(w1[k][1])
for k,v in sorted(G.items(),key=lambda kv:-len(kv[1])): print(len(v),k,sorted(v)[:6])
print('gone',sum((i0-i1).values()))
if u1!=u0:
    c=collections.Counter()
    for v in b1['unconnected_items']: c[' '.join(sorted(set(re.findall(r'\[([^\]]+)\]',' '.join(i['description'] for i in v['items'])))))]+=1
    print('open by net',dict(c))
