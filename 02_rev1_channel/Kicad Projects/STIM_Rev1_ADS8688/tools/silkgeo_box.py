import math
from shapely.geometry import box
from shapely import affinity
CW,CH=0.84,1.10
def tbox(x,y,ang,txt,h,just='',mirror=False):
    lines=txt.split('\\n'); w=CW*h*max(len(l) for l in lines); hh=CH*h+(len(lines)-1)*1.6*h
    j=just.split(); dx=0.0
    if 'left' in j: dx=w/2
    if 'right' in j: dx=-w/2
    if mirror: dx=-dx
    dy=0.0
    if 'top' in j: dy=hh/2
    if 'bottom' in j: dy=-hh/2
    b=box(-w/2+dx,-hh/2+dy,w/2+dx,hh/2+dy)
    b=affinity.rotate(b,-ang,origin=(0,0))      # shapely ccw in y-up; board is y-down -> negate
    return affinity.translate(b,x,y)
