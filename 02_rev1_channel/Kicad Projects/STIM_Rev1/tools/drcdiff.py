"""drcdiff.py new.json base.json : compact DRC diff (violations other than lib/silk; unconnected count)."""
import json,sys,collections
def L(fn):
    b=json.load(open(fn)); w=collections.Counter()
    for v in b['violations']:
        if v['type'] in('lib_footprint_issues','lib_footprint_mismatch'): continue
        w[v['type']+': '+v['description'][:70]+' :: '+' | '.join(i['description'][:60]+' @(%.2f,%.2f)'%(i['pos']['x'],i['pos']['y']) for i in v['items'])]+=1
    u=collections.Counter(' | '.join(sorted(i['description'][:50] for i in v['items'])) for v in b['unconnected_items'])
    return w,u
w1,u1=L(sys.argv[1]); w0,u0=L(sys.argv[2])
print('unconnected',sum(u0.values()),'->',sum(u1.values()))
print('NEW violations',sum((w1-w0).values())); [print('  ',k) for k in list(w1-w0)[:40]]
print('GONE violations',sum((w0-w1).values())); [print('  ',k) for k in list(w0-w1)[:10]]
