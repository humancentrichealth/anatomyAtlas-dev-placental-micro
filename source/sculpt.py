# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Analytic teaching anatomy and native cut sources for the cotyledon."""

from math import atan2, cos, exp, pi, sin, sqrt

PLANES = (
    ("coronal-cotyledon-tree",(0,0,1,.006),0,"Coronal cotyledon chamber through floating villous tips"),
    ("axial-terminal-villi",(0,1,0,-.0062),1,"Axial terminal villus and sequestered fetal capillary"),
    ("sagittal-spiral-artery-inflow",(1,0,0,.022),0,"Sagittal maternal spiral-arterial mouth and intervillous chamber"),
)
REFERENCES = (("placenta","63934","Placenta","0001987","placenta"),
              ("chorionic-villus","322203","Chorionic villus","0007106","chorionic villus"),
              ("decidua-basalis","86477","Decidua basalis","0000453","decidua basalis"),)
SOURCES = (
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC12372862/",2025,"Micro-CT of a human cotyledon and flow MRI in a printed model, including maternal spiral-artery outlets."),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC5933279/",2018,"Immunolabeled human villous tissue and fetal capillary endothelium, with capillary diameters on the order of 10–20 micrometres."),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC6710665/",2019,"Registered placental exchange surface and several capillary routes within individual human terminal villi."),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC11740730/",2025,"Multiscale X-ray phase contrast tomography distinguishing intervillous space, internal villous vasculature and syncytial knots."),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC3673030/",2011,"Published morphology study classifies terminal villi by minimum diameter below 80 micrometres."),
)

def mm(x,y,z):
    return [.001*x,.001*y,.001*z]

def ring_y(y,x,z,rx,rz,n=72,scallop=0):
    vertices=[]
    for i in range(n):
        a=i*2*pi/n
        shape=1+scallop*(cos(3*a+.3)+.48*cos(7*a-.7))
        vertices.append(mm(x+rx*cos(a)*shape,y,z+rz*sin(a)*shape))
    return vertices

def exterior():
    return [ring_y(*r,scallop=.045) for r in [
        (-38,-17,1,14,11),(-37,-13,1,19,15),(-34,-8,0,25,20),
        (-30,-4,0,31,23),(-23,-1,0,34,24),(-14,0,0,35,24),(0,0,0,35,25),
        (11,0,0,35,25),(21,0,0,34,24),(29,0,0,32,22),(32,-1,0,29,19),
    ]]

def maternal_chamber():
    # Narrow maternal inlet widens towards the basal plate and is continuous with the same chamber.
    # The basal inlet cap belongs to the cropped teaching specimen.
    return [ring_y(*r,scallop=.022) for r in [
        (-33,-22,1,4.3,3.9),(-31,-22,2,4.3,4.4),(-28,-22,4.2,4.7,4.3),
        (-25,-22,4.9,5.7,5.8),(-22,-18.6,2,11,9.5),(-19,-8,0,21.5,15.1),
        (-16,-2,0,27,18.3),(-12,0,0,29,20),(0,0,0,29.5,20.2),
        (12,0,0,29.4,20),(20,0,0,28,19),(24,-.5,0,24.3,17),
        (25.5,-.6,0,22,15.2),
    ]]

# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
# Traverse up the left trunk, around the chorionic plate, then down the right trunk.
# Upper right and lower left intermediate branches each have freely ending terminal offshoots.
VILLOUS_OUTLINE = [
    (-10,-18),(-8,-16),(-4,-15),(-3,-9),(-6,-7),(-11,-10),
    (-13,-10),(-14,-8),(-13,-6),(-17,-4),(-17,-2),(-16,0),
    (-13,-1),(-10,-4),(-6,-3),(-5,0),(-9,1),(-14,2),
    (-15,5),(-14,7),(-11,7),(-10,5),(-7,4),(-4,5),(-4,9),
    (-6,12),(-11,13),(-14,12),(-16,14),(-15,16),(-12,17),
    (-9,16),(-7,16),(-7,20),(-9,21),(-8,22),(-5,23),
    (2,23),(7,22),(8,20),(4,19),(0,18),(-.5,14),(2,11),
    (6,12),(8,15),(10,16),(12,15),(12,13),(10,10),
    (12,10),(15,11),(17,10),(17,8),(15,6),(13,6),
    (16,5),(17,3),(16,0),(13,-1),(10,0),(8,2),(5,3),
    (3,3),(2,0),(4,-4),(8,-5),(10,-3),(13,-4),(14,-6),
    (13,-8),(10,-8),(8,-7),(6,-8),(10,-10),(11,-13),(9,-14),
    (6,-13),(4,-10),(1,-8),(-.5,-10),(-.8,-14),(2,-15),
    (7,-16),(9,-18),(7,-19),(0,-20),(-7,-19),
]

def soften_loop(points, passes=1):
    for _ in range(passes):
        points=[((1-k)*a[0]+k*b[0],(1-k)*a[1]+k*b[1])
                for a,b in zip(points,points[1:]+points[:1]) for k in (.25,.75)]
    return points

def villous_tree():
    # Cubic loft over smooth outline stations. Distal villi share genuine tissue
    # junctions with intermediate fronds. The low flange represents the modeled
    # contact patch with decidua and is continuous with its anchoring branch.
    outline=soften_loop(VILLOUS_OUTLINE)
    stations=[
        (-10,.19,.08,-.2,2100),(-9.7,.28,.16,-.2,950),(-9,.49,.31,-.2,530),
        (-8,.69,.55,-.1,240),(-6,.89,.87,0,50),(-3,.99,.99,.1,10),
        (0,1,1,.20,0),(3,.98,1,.30,10),(6,.89,.87,.40,50),
        (8,.69,.55,.5,240),(9,.49,.31,.6,530),(9.7,.28,.16,.7,950),(10,.19,.08,.8,2100),
    ]
    previous=0
    smoothed={0:outline}
    for target in sorted({row[-1] for row in stations}):
        pts=smoothed[previous]
        for _ in range(target-previous):
            pts=[((a[0]+2*b[0]+c[0])*.25,(a[1]+2*b[1]+c[1])*.25)
                 for a,b,c in zip(pts[-1:]+pts[:-1],pts,pts[1:]+pts[:1])]
        smoothed[target]=pts
        previous=target
    return [[mm(cx+x*g,y*h,z*1.2) for x,y in smoothed[rounds]]
            for z,g,h,cx,rounds in stations]


def fetal_capillary():
    # An enlarged continuous short segment, with one terminal sweep. Both ends are analytical crops.
    # This segment occupies the large right terminal frond at the axial section.
    return [ring_y(6.2+(y-5.2)*.65,x-.45,z,rx*.9,rz,n=44) for y,x,z,rx,rz in [
        (3.15,8.75,.90,.80,1.4),(3.6,8.75,.82,1.55,2.0),
        (4.3,8.8,.64,2.15,2.5),(5.2,8.85,.4,2.55,3.05),
        (6.2,8.9,.12,2.48,3.05),(7.2,8.95,-.14,1.85,2.4),(8.15,9,-.35,.85,1.45),
    ]]
