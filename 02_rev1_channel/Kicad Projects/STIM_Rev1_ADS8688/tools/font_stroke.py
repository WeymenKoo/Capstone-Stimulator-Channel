import sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon
from shapely.ops import unary_union
class P(BasePen):
    def __init__(s,gs): super().__init__(gs); s.c=[]; s.cur=[]
    def _moveTo(s,p): s.cur=[p]
    def _lineTo(s,p): s.cur.append(p)
    def _curveToOne(s,a,b,c):
        p0=s.cur[-1]
        for i in range(1,9):
            t=i/8; s.cur.append(tuple((1-t)**3*p0[k]+3*(1-t)**2*t*a[k]+3*(1-t)*t*t*b[k]+t**3*c[k] for k in (0,1)))
    def _qCurveToOne(s,a,b):
        p0=s.cur[-1]
        for i in range(1,9):
            t=i/8; s.cur.append(tuple((1-t)**2*p0[k]+2*(1-t)*t*a[k]+t*t*b[k] for k in (0,1)))
    def _closePath(s):
        if len(s.cur)>2: s.c.append(s.cur)
        s.cur=[]
f=TTFont(sys.argv[1]); gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm
size=float(sys.argv[2]); em=size*1.4; k=em/upm; MIN=0.15
res=[]
for ch in sys.argv[3]:
    g=gs[cmap[ord(ch)]]; p=P(gs); g.draw(p)
    polys=[Polygon([(x*k,y*k) for x,y in c]).buffer(0) for c in p.c]
    u=unary_union(polys)
    d=u.buffer(-MIN/2,join_style=2)
    n0=len(getattr(u,'geoms',[u])); n1=len(getattr(d,'geoms',[d])) if not d.is_empty else 0
    # thinnest stroke: largest r with no change
    lo,hi=0.0,0.5
    for _ in range(25):
        m=(lo+hi)/2; dd=u.buffer(-m,join_style=2); nn=len(getattr(dd,'geoms',[dd])) if not dd.is_empty else 0
        lo,hi=(m,hi) if nn==n0 else (lo,m)
    res.append((ch,len(p.c),n0,round(2*lo,3)))
print(sys.argv[1].split('/')[-1],size,'mm: (char, contours, merged parts, thinnest stroke mm)'); print(res)
