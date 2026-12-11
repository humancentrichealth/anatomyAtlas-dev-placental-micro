# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Shared basal and chorionic seams for the native cotyledon loft."""

from math import atan2, cos, exp, pi, sin

from sculpt import mm

RING_COUNT = 88
BASE_Y = -21.8
ROOF_Y = 25.3
BASE_X = -.9
ROOF_X = -2.0

def angular_distance(a,b):
    return atan2(sin(a-b),cos(a-b))

def station_angles():
    return [i*2*pi/RING_COUNT for i in range(RING_COUNT)]

def villus_radius(a,y):
    elevations = (
        (-14.5, 206, 6.5, 3.15, 19),(-12.7, 168, 4.9, 2.40, 13),
        (-12.0, 285, 8.4, 3.4, 14),(-10.1, 308, 5.4, 2.12, 11),
        (-7.7, 120, 7.1, 3.12, 16),(-5.0, 150, 6.0, 2.06, 12),
        (-4.0, 203, 9.5, 3.14, 19),(-2.30, 250, 6.1, 2.50, 13),
        (1.75, 51, 8.4, 3.5, 16),(2.8, 85, 5.3, 2.27, 13),
        (6.35, 6, 10.6, 4.85, 41),(9.3, 17, 2.8, 2.8, 31),(6.9, 333, 4.25, 2.3, 13),
        (7.45, 132, 7.8, 3.2, 16),(10.1, 159, 8.3, 3.4, 14),
        (12.30, 66, 9.25, 3.2, 14),(14.9, 36, 6.7, 2.8, 14),
        (15.2, 236, 7.1, 3.45, 27),(15.8, 265, 5.9, 2.5, 12),
        (19.5, 118, 5.1, 2.46, 17),
    )
    if y in (BASE_Y,ROOF_Y):
        return 3.8
    ribs=0
    for at,heading,height,length,width in elevations:
        theta=angular_distance(a,heading*pi/180)
        ribs+=height*exp(-((y-at)/length)**2-.5*(theta/(width*pi/180))**2)
    return 3.7 + .85*exp(-((y+2)/9)**2) + ribs

def stem_axis(y):
    if y==BASE_Y:
        return BASE_X,0
    if y==ROOF_Y:
        return ROOF_X,0
    return -.8-1.0*exp(-((y-19)/9)**2)+.7*exp(-((y-1)/5)**2), .45*sin(y/10)

def anchored_villus():
    stations=[BASE_Y,-21,-19.5,-18.5,-17,-15.5,-14,-12.5,-11,-9.5,-8,-6.5,-5,-3.5,-2,-.5,
              1,2.5,4,5.5,6.5,7.75,9,10.25,11.5,13,14.5,16,17.5,19,20.5,22,23.5,24.6,ROOF_Y]
    rings=[]
    for y in stations:
        x,z=stem_axis(y)
        r=[villus_radius(a,y) for a in station_angles()]
        rings.append([mm(x+rad*cos(a),y,z+rad*sin(a)) for a,rad in zip(station_angles(),r)])
    return rings

def maternal_bowl():
    rings=[anchored_villus()[0]]
    # Radial floor extends outwards from the basal anchoring ring. A curved localized
    # inward spiral-artery lumen recess is part of the same oriented maternal surface.
    for y,rx,rz,cx,dip in [
        (-22.3,5.5,5.5,-1.1,0),(-22.15,8,8,-1.2,0),(-21.95,11,10.3,-1.2,0),
        (-21.9,14.3,11.7,-1.0,1.2),(-21.8,17.6,13.2,-1.2,4.8),
        (-21.7,20.0,14.1,-1.55,10.8),(-21.5,22.0,15,-1.8,12.0),
        (-20.9,24.3,15.6,-1.8,6.4),(-20.4,25.9,16.1,-1.6,1.0),
        (-19.1,27.0,16.95,-1.8,0),
    ]:
        points=[]
        for a in station_angles():
            inflow_axis=pi-(dip/12)*.16
            depression=dip*exp(-.5*(angular_distance(a,inflow_axis)/.31)**2)
            points.append(mm(cx+rx*cos(a),y-depression,rz*sin(a)))
        rings.append(points)
    # From the rounded floor corner through the peripheral wall and inwards across the roof.
    for y,rx,rz,x in [
        (-17,27.5,18,-1.1),(-13,28.8,19.5,-.4),(-6,29.25,20,0),(2,29.3,20.4,0),
        (10,29.4,20.25,0),(18,28.4,19.65,-.2),(22,27.1,18.5,-.3),
        (24.2,24.8,17.2,-.4),(25.45,21.5,15.3,-.5),(25.65,17.6,13.6,-.58),
        (25.65,13.6,11.3,-.77),(25.65,9.5,8.9,-1.10),(25.43,6.4,6.2,-1.42),
        (25.29,4.8,4.8,-1.8),
    ]:
        rings.append([mm(x+rx*cos(a),y,rz*sin(a)) for a in station_angles()])
    rings.append(anchored_villus()[-1])
    return rings
