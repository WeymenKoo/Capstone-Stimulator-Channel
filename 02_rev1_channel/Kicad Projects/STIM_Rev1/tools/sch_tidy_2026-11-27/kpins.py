from ksx import *
def libpins(tree):
    """{lib_id: {unit: {num: (x,y,angle,name)}}}  (unit 0 = common)"""
    out={}
    for s in kids(kid(tree,'lib_symbols'),'symbol'):
        d={}
        base=s[1].split(':')[-1]
        for u in kids(s,'symbol'):
            parts=u[1][len(base)+1:].split('_'); unit=int(parts[0])
            for p in kids(u,'pin'):
                at=kid(p,'at'); num=kid(p,'number')[1]; name=kid(p,'name')[1]
                d.setdefault(unit,{})[str(num)]=(float(at[1]),float(at[2]),int(float(at[3])) if len(at)>3 else 0,str(name))
        out[s[1]]=d
    return out
def xf(x,y,rot,mir):
    # lib (Y up) -> sheet offset
    if mir=='x': y=-y
    if mir=='y': x=-x
    rot=int(rot)%360
    if rot==0:   return (x,-y)
    if rot==90:  return (-y,-x)
    if rot==180: return (-x,y)
    if rot==270: return (y,x)
def outdir(angle,rot,mir):
    # unit vector pointing away from the body at the pin end (sheet coords)
    import math
    a=math.radians(angle); dx,dy=-math.cos(a),-math.sin(a)   # lib, Y up
    X,Y=xf(dx,dy,rot,mir); return (round(X),round(Y))
