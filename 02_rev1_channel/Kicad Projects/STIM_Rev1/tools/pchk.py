"""pchk.py : clearance helper for inner-layer LV power planning. clear(layerSegs, obstacles, a, b, w, net) -> (min gap, culprit)."""
import json,math
def dps(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def dss(a,b,c,d):
    def ccw(p,q,r): return (r[1]-p[1])*(q[0]-p[0])-(q[1]-p[1])*(r[0]-p[0])
    if ccw(a,b,c)*ccw(a,b,d)<0 and ccw(c,d,a)*ccw(c,d,b)<0: return 0.0
    return min(dps(a,c,d),dps(b,c,d),dps(c,a,b),dps(d,a,b))
def gap(D,layer,a,b,w,net):
    best=(9,None)
    for x,y,r,n in D['ob']:
        if n==net: continue
        g=dps((x,y),a,b)-r-w/2
        if g<best[0]: best=(g,('via/pad',n.split('/')[-1],round(x,2),round(y,2)))
    for n,c,d,w2 in D[layer]:
        if n==net: continue
        g=dss(a,b,c,d)-(w+w2)/2
        if g<best[0]: best=(g,('track',n.split('/')[-1],c,d))
    return best
