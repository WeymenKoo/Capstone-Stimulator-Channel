"""adsplan.py geom.pkl out.json : plan the ISO SPI routes to the two ADS8688 from a geometry pickle; print min gaps. No board write."""
import sys,math,pickle,json,itertools
P,S,V=pickle.load(open(sys.argv[1],'rb'))
PIN={(p[0],p[1]):(p[3],p[4]) for p in P}; PN={(p[0],p[1]):p[2] for p in P}
def dps(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L)); return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def dss(a,b,c,d):
    def ccw(p,q,r): return (r[1]-p[1])*(q[0]-p[0])-(q[1]-p[1])*(r[0]-p[0])
    if ccw(a,b,c)*ccw(a,b,d)<0 and ccw(c,d,a)*ccw(c,d,b)<0: return 0.0
    return min(dps(a,c,d),dps(b,c,d),dps(c,a,b),dps(d,a,b))
def dpad(q,p):
    dx,dy=q[0]-p[3],q[1]-p[4]
    if p[9]=='circle': return math.hypot(dx,dy)-p[5]/2
    t=math.radians(p[7]); u=dx*math.cos(t)-dy*math.sin(t); v=dx*math.sin(t)+dy*math.cos(t); return math.hypot(max(abs(u)-p[5]/2,0),max(abs(v)-p[6]/2,0))
def onlay(p,L):
    th='thru' in p[8]; return th or (L in p[10]) or ('*.Cu' in p[10] and L.endswith('.Cu'))
def gseg(net,L,a,b,w,extra=()):
    g=(9,'')
    for l,n,x1,y1,x2,y2,w2 in list(S)+list(extra):
        if n==net or l!=L: continue
        if max(x1,x2)<min(a[0],b[0])-2 or min(x1,x2)>max(a[0],b[0])+2 or max(y1,y2)<min(a[1],b[1])-2 or min(y1,y2)>max(a[1],b[1])+2: continue
        q=dss(a,b,(x1,y1),(x2,y2))-(w+w2)/2
        if q<g[0]: g=(q,'track %s (%.2f,%.2f)-(%.2f,%.2f)'%(n.split('/')[-1],x1,y1,x2,y2))
    for n,x,y,d in V:
        if n==net: continue
        q=dps((x,y),a,b)-d/2-w/2
        if q<g[0]: g=(q,'via %s (%.2f,%.2f)'%(n.split('/')[-1],x,y))
    k=max(1,int(math.dist(a,b)/0.05))
    for p in P:
        if p[2]==net or not onlay(p,L): continue
        if p[3]<min(a[0],b[0])-3 or p[3]>max(a[0],b[0])+3 or p[4]<min(a[1],b[1])-3 or p[4]>max(a[1],b[1])+3: continue
        q=min(dpad((a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k),p) for i in range(k+1))-w/2
        if q<g[0]: g=(q,'pad %s.%s %s'%(p[0],p[1],p[2].split('/')[-1] or 'nc'))
    return g
LAYS=('F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu')
def gvia(net,p,extra=()):
    g=(9,'')
    for L in LAYS:
        q=gseg(net,L,p,p,0.6,extra)
        if q[0]<g[0]: g=(q[0],q[1]+' @'+L)
    return g
N=lambda s:'/'+s
def pin(r,n,net=None):
    if net: assert PN[(r,n)]==N(net),(r,n,PN[(r,n)])
    return PIN[(r,n)]
def build(x,yv=124.5,src=None):
    """x: dict lane x per net. returns {net:(segs,vias)} segs=(layer,a,b)"""
    R={}
    # CS_ADC
    j=pin('J4','5','ISO_CS_ADC'); p=pin('U15','38','ISO_CS_ADC'); c=x['C']
    R['ISO_CS_ADC']=([('F.Cu',j,(c,j[1])),('B.Cu',(c,j[1]),(c,p[1])),('F.Cu',(c,p[1]),p)],[(c,j[1]),(c,p[1])])
    # MOSI
    j=pin('J4','2','ISO_MOSI'); p=pin('U15','1','ISO_MOSI'); q=pin('U16','1','ISO_MOSI'); m=x['M']; d=p[1]-j[1]
    R['ISO_MOSI']=([('F.Cu',j,(p[0]-d,j[1])),('F.Cu',(p[0]-d,j[1]),p),('B.Cu',(m,j[1]),(m,q[1])),('F.Cu',(m,q[1]),q)],[(m,j[1]),(m,q[1])])
    # RST
    j=pin('J4','12','ISO_ADC_RST'); p=pin('U15','2','ISO_ADC_RST'); q=pin('U16','2','ISO_ADC_RST'); r=x['R']; y1=108.0; y2=y1+27.75
    sg=[('F.Cu',p,(p[0],y1-0.5)),('F.Cu',(p[0],y1-0.5),(p[0]-0.5,y1)),('F.Cu',(p[0]-0.5,y1),(r,y1)),('B.Cu',(r,y1),(r,y2)),('F.Cu',j,(r,j[1])),
        ('F.Cu',(r,y2),(q[0]-0.5,y2)),('F.Cu',(q[0]-0.5,y2),(q[0],y2-0.5)),('F.Cu',(q[0],y2-0.5),q)]
    R['ISO_ADC_RST']=(sg,[(r,y1),(r,j[1]),(r,y2)])
    # SCLK
    j=pin('J4','3','ISO_SCLK'); p=pin('U15','37','ISO_SCLK'); q=pin('U16','37','ISO_SCLK'); s=x['S']; yh=108.75; dj=yh-j[1]
    sg=[('F.Cu',j,(j[0]+dj,yh)),('F.Cu',(j[0]+dj,yh),(s,yh)),('B.Cu',(s,99.5),(s,126.25)),('B.Cu',(s,126.25),(s+0.5,126.75)),('B.Cu',(s+0.5,126.75),(118.0,126.75)),
        ('F.Cu',(s,99.5),(p[0]-0.5,99.5)),('F.Cu',(p[0]-0.5,99.5),(p[0],100.0)),('F.Cu',(p[0],100.0),p),
        ('F.Cu',q,(q[0],127.75)),('F.Cu',(q[0],127.75),(118.0,126.75))]
    R['ISO_SCLK']=(sg,[(s,yh),(s,99.5),(118.0,126.75)])
    # MISO
    j=pin('J4','8','ISO_MISO'); p=pin('U15','36','ISO_MISO'); q=pin('U16','36','ISO_MISO'); m=x['I']
    sg=[('F.Cu',j,(m,j[1])),('B.Cu',(m,98.75),(m,yv-0.5)),('B.Cu',(m,yv-0.5),(m+0.5,yv)),('B.Cu',(m+0.5,yv),(119.0,yv)),
        ('F.Cu',(m,98.75),(p[0]-0.75,98.75)),('F.Cu',(p[0]-0.75,98.75),(p[0],99.5)),('F.Cu',(p[0],99.5),p),
        ('F.Cu',q,(q[0],127.5)),('F.Cu',(q[0],127.5),(119.0,127.0)),('F.Cu',(119.0,127.0),(119.0,yv))]
    R['ISO_MISO']=(sg,[(m,j[1]),(m,98.75),(119.0,yv)])
    return R
def check(R,verbose=False):
    worst=(9,'','')
    for net,(sg,vs) in R.items():
        extra=[(L,N(n2),a[0],a[1],b[0],b[1],0.2) for n2,(s2,v2) in R.items() if n2!=net for L,a,b in s2]
        exv=[(N(n2),v[0],v[1],0.6) for n2,(s2,v2) in R.items() if n2!=net for v in v2]
        g=(9,'')
        for L,a,b in sg:
            q=gseg(N(net),L,a,b,0.2,extra)
            for n2,x_,y_,d in exv:
                qq=dps((x_,y_),a,b)-0.4
                if qq<q[0]: q=(qq,'newvia '+n2)
            if q[0]<g[0]: g=(q[0],q[1]+' | seg %s (%.2f,%.2f)-(%.2f,%.2f)'%(L,a[0],a[1],b[0],b[1]))
        for v in vs:
            q=gvia(N(net),v,extra)
            for n2,x_,y_,d in exv:
                qq=math.dist(v,(x_,y_))-0.6
                if qq<q[0]: q=(qq,'newvia '+n2)
            if q[0]<g[0]: g=(q[0],q[1]+' | via (%.2f,%.2f)'%v)
        if verbose: print('%-12s min gap %.3f  %s'%(net,g[0],g[1]))
        if g[0]<worst[0]: worst=(g[0],net,g[1])
    return worst
if __name__=='__main__':
    x=dict(zip('CRMSI',[float(v) for v in sys.argv[3].split(',')])); yv=float(sys.argv[4]) if len(sys.argv)>4 else 124.5
    R=build(x,yv); print(check(R,True))
    json.dump({n:{'segs':sg,'vias':vs} for n,(sg,vs) in R.items()},open(sys.argv[2],'w'))
