"""Shared top view of the tower stair (Blender units, Z up)."""
from math import cos,sin,radians,sqrt
def station(degrees,r):
    a=radians(degrees)
    return (-16+r*cos(a),56+r*sin(a))
def spans(y):
    d=abs(y-56)
    w=min(74,(74-d*.5)/cos(radians(30)),(74-d*cos(radians(30)))*2)
    return -16-w,-16+w
# First six treads fit under the deck. The opening wraps the east wall.
edge=[station(a,41) for a in range(-30,61,10)]
opening=[station(-30,90),*edge,station(60,90)]
def limits(y):
    l,r=spans(y)
    for (x0,y0),(x1,y1) in zip(opening,opening[1:]):
        if y0<=y<=y1:
            return l,min(r,x0+(x1-x0)*(y-y0)/(y1-y0))
    return l,r
