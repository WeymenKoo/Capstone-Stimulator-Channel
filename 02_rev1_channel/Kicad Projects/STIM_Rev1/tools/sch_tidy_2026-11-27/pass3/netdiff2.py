"""Membership must be identical; names may change only as listed."""
import sys
from kb import *
def nets(path):
    d=parse(open(path).read())
    return {str(kid(n,'name')[1]):frozenset((str(kid(x,'ref')[1]),str(kid(x,'pin')[1])) for x in kids(n,'node')) for n in kids(kid(d,'nets'),'net')}
B=nets(sys.argv[1]); N=nets(sys.argv[2])
EXP={'/ISO_ENABLE':'/ISO_EN_CH1',**{'/I_SENSE%d'%i:'/I_MON%d'%i for i in range(1,5)},'/[2] Interface - FPGA J3 & SPI Isolator/ENABLE':'/[2] Interface - FPGA J3 & SPI Isolator/EN_CH1'}
sb,sn=set(B.values()),set(N.values())
print('nets',len(B),len(N),'| membership differences:',len(sb^sn))
for s in list(sb-sn)[:10]: print('   only in baseline:',sorted(s)[:10])
for s in list(sn-sb)[:10]: print('   only in new     :',sorted(s)[:10])
inv={v:k for k,v in N.items()}; ren={k:inv[v] for k,v in B.items() if v in inv and inv[v]!=k}
unexp={k:v for k,v in ren.items() if EXP.get(k)!=v}; missing={k:v for k,v in EXP.items() if ren.get(k)!=v}
print('renamed nets:',len(ren),'| unexpected:',unexp,'| expected but not seen:',missing)
