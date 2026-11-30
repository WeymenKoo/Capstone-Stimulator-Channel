import sys
from kb import *
from intent import apply
def members(p2n):
    d={}
    for k,n in p2n.items(): d.setdefault(n,set()).add(k)
    return d
E=members(apply(load_nets(sys.argv[1]))); N=members(load_nets(sys.argv[2]))
se={frozenset(v) for v in E.values()}; sn={frozenset(v) for v in N.values()}
print('nets expected',len(E),'new',len(N),'| membership differences:',len(se^sn))
for s in list(se-sn)[:8]: print('   expected, missing:',sorted(s)[:10])
for s in list(sn-se)[:8]: print('   unexpected       :',sorted(s)[:10])
inv={frozenset(v):k for k,v in N.items()}
bad={k:inv[frozenset(v)] for k,v in E.items() if frozenset(v) in inv and inv[frozenset(v)]!=k and not k.startswith(('unconnected-','Net-('))}
print('named nets with a different name than intended:',bad)
