"""Compare two KiCad netlists by membership, after applying the intended edits to the baseline."""
import sys
from kb import *
def nets(path):
    d=parse(open(path).read()); out={}
    for n in kids(kid(d,'nets'),'net'):
        out[str(kid(n,'name')[1])]={(str(kid(x,'ref')[1]),str(kid(x,'pin')[1])) for x in kids(n,'node')}
    comps={str(kid(c,'ref')[1]):(str(kid(c,'value')[1]),str(kid(c,'footprint')[1]) if kid(c,'footprint') else '') for c in kids(kid(d,'components'),'comp')}
    return out,comps
B,BC=nets(sys.argv[1]); N,NC=nets(sys.argv[2])
# ---- intended edits ----
E={k:set(v) for k,v in B.items()}
for k in E: E[k]={p for p in E[k] if p[0] not in('J7','JP1') and p not in(('J4','9'),('J4','10'))}
J4=['ISO_MISO','ISO_CS_DAC','ISO_LDAC','ISO_CS_ADC','ISO_FAULT_N','ISO_SCLK','ISO_MOSI','ISO_ENABLE','ISO_EN_CH2','ISO_EN_CH3','ISO_EN_CH4','ISO_CLR','ISO_CS_ADC_B','ISO_CONVST','ISO_ADC_RST','ISO_BUSY','ISO_EN2','ISO_GND']
def find(short):
    c=[k for k in E if k.split('/')[-1]==short and (k.count('/')<=1 or '[2] Interface' in k)]
    assert len(c)==1,(short,c); return c[0]
for i,n in enumerate(J4): E[find(n)].add(('J4',str(i+1)))
for ch in '1234':
    s=[k for k in E if k.startswith('/CH%s/'%ch) and k.endswith('/I_SENSE')][0]; r=[k for k in E if k.startswith('/CH%s/'%ch) and k.endswith('/PUMP_REF')][0]
    E[s].discard(('U%s15'%ch,'2')); E[r].add(('U%s15'%ch,'2'))
E={k:v for k,v in E.items() if v}
def canon(d): return {frozenset(v) for v in d.values()}
ce,cn=canon(E),canon(N)
print('nets: baseline',len(B),'expected',len(E),'new',len(N))
print('membership differences (expected vs new):',len(ce^cn))
for s in sorted(ce-cn,key=lambda s:sorted(s)): print('  missing in new:',sorted(s)[:12])
for s in sorted(cn-ce,key=lambda s:sorted(s)): print('  extra in new  :',sorted(s)[:12])
named={k:frozenset(v) for k,v in E.items() if not k.startswith(('Net-(','unconnected-('))}
bad=[k for k,v in named.items() if N.get(k) is None or frozenset(N[k])!=v]
print('named nets whose name or members changed:',bad)
print('components: removed',sorted(set(BC)-set(NC)),'added',sorted(set(NC)-set(BC)),'changed',{r:(BC[r],NC[r]) for r in BC if r in NC and BC[r]!=NC[r]})
uc=lambda d:{k for k in d if k.startswith('unconnected-(')}
print('unconnected pins: baseline',len(uc(B)),'new',len(uc(N)),'new-only',sorted(uc(N)-uc(B)),'gone',sorted(uc(B)-uc(N)))
