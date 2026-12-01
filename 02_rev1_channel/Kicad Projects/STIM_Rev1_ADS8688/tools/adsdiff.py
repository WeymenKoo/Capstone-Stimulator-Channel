"""adsdiff.py old new : segment/via/footprint-pose differences (what the user changed)."""
import sys; sys.path.insert(0,'.')
from pcbio import *
def G(p):
    T,_=load(p); f=float; nm=lambda x:(str(kid(x,'net')[1]).strip('"') if kid(x,'net') else '')
    S=set((nm(x).split('/')[-1],str(kid(x,'layer')[1]).strip('"'),)+tuple(sorted([(round(f(kid(x,'start')[1]),3),round(f(kid(x,'start')[2]),3)),(round(f(kid(x,'end')[1]),3),round(f(kid(x,'end')[2]),3))]))+(f(kid(x,'width')[1]),) for x in kids(T,'segment'))
    V=set((nm(v).split('/')[-1],round(f(kid(v,'at')[1]),3),round(f(kid(v,'at')[2]),3)) for v in kids(T,'via'))
    F={fp_prop(x,'Reference'):tuple(kid(x,'at')[1:]) for x in kids(T,'footprint')}
    return S,V,F
a,b=G(sys.argv[1]),G(sys.argv[2])
print('segs -%d +%d'%(len(a[0]-b[0]),len(b[0]-a[0]))); 
for s in sorted(a[0]-b[0]): print(' -',s)
for s in sorted(b[0]-a[0]): print(' +',s)
print('vias'); [print(' -',v) for v in sorted(a[1]-b[1])]; [print(' +',v) for v in sorted(b[1]-a[1])]
print('fps'); [print(' ',r,a[2].get(r),'->',b[2].get(r)) for r in sorted(set(a[2])|set(b[2])) if a[2].get(r)!=b[2].get(r)]
