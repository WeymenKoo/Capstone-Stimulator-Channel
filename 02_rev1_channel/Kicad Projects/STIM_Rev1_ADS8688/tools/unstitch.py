"""unstitch.py in out stitch.json : remove the ground vias a previous stitch run placed (by position and net)."""
import sys,json,math; sys.path.insert(0,'.')
from pcbio import *
T,tail=load(sys.argv[1]); J=json.load(open(sys.argv[3])); f=float
P=set((round(i['x'],3),round(i['y'],3)) for k in('transfer','stitch') for i in J[k])
nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
n=0
for i in range(len(T)-1,-1,-1):
    x=T[i]
    if isinstance(x,list) and x and x[0]=='via' and nm(x) in('GND','ISO_GND') and (round(f(kid(x,'at')[1]),3),round(f(kid(x,'at')[2]),3)) in P: del T[i]; n+=1
save(sys.argv[2],T,tail); print('removed',n,'of',len(P))
