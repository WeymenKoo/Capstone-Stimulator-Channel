"""spine231.py in out : +-12V inner routing = CH1 shape in every channel, one spine per rail at x 231.25 (+12V In2, -12V In3), joined to the trunk at y 165.5 with a 45 deg. Old channel-area +-12V inner segments (x > 185, not the trunk) are removed."""
import sys,copy,uuid; sys.path.insert(0,'.')
from pcbio import *
from kb import fm
from ksx import q
T,tail=load(sys.argv[1]); f=float
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
lay=lambda x:str(kid(x,'layer')[1]).strip('"') if kid(x,'layer') else ''
P=lambda x,k:(f(kid(x,k)[1]),f(kid(x,k)[2]))
tmpl={}; rm=0
for x in [x for x in T if isinstance(x,list) and x and x[0]=='segment' and nm(x) in('+12V','-12V') and lay(x) in('In2.Cu','In3.Cu')]:
    s,e=P(x,'start'),P(x,'end')
    if min(s[0],e[0])>185 and not(s[1]==e[1]==165.5):
        tmpl.setdefault(nm(x),x); T.remove(x); rm+=1
def seg(net,a,b):
    n=copy.deepcopy(tmpl[net]); kid(n,'start')[1:3]=[fm(a[0]),fm(a[1])]; kid(n,'end')[1:3]=[fm(b[0]),fm(b[1])]
    kid(n,'width')[1]='0.6'; kid(n,'uuid')[1]=q(str(uuid.uuid4())); T.append(n)
X=231.25; n=0
for k in range(4):
    d=27*k
    for a,b in [((201.4,58.6),(204.55,61.75)),((204.55,61.75),(223.5,61.75)),((223.5,61.75),(X,69.5)),((211.84,74),(X,74))]:
        seg('+12V',(a[0],a[1]+d),(b[0],b[1]+d)); n+=1
    for a,b in [((193.525,62.975),(200.775,62.975)),((200.775,62.975),(202.25,61.5)),((202.25,61.5),(223.25,61.5)),((223.25,61.5),(X,69.5))]:
        seg('-12V',(a[0],a[1]+d),(b[0],b[1]+d)); n+=1
sp=[69.5+27*k+o for k in range(4) for o in (0,4.5)]+[160.0]
for a,b in zip(sp,sp[1:]): seg('+12V',(X,a),(X,b)); n+=1
seg('+12V',(X,160.0),(225.75,165.5)); n+=1
sn=[69.5+27*k for k in range(4)]+[160.25]
for a,b in zip(sn,sn[1:]): seg('-12V',(X,a),(X,b)); n+=1
seg('-12V',(X,160.25),(226.0,165.5)); n+=1
save(sys.argv[2],T,tail); print('removed',rm,'added',n)
