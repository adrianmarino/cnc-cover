"""Zapata y manguera de referencia R11. Coordenadas respecto de la carcasa."""
from math import sqrt,pi,sin,cos
import FreeCAD as App, Part
V=App.Vector
Z,Y=V(0,0,1),V(0,1,0)
colors={'Campana':'28a7a1','Cepillo':'323b45','Aro':'145565','Brida':'16838a',
        'Perno':'d4dce3','Manguito':'226273','Manguera':'394856',
        'Nervios':'738599','GuiaTubo':'254955'}

def route(start,end):
    # Tres cuartos de circunferencia enlazados tangencialmente.
    r=110
    a=V(start.x,start.y,420)
    b=V(end.x,end.y-150,420)
    u=(b-a).normalize()
    c=V(b.x,b.y,end.z+r)
    def bend(p,v,w):
        center=p+r*w
        return Part.Arc(p,center+(v-w)*(r/sqrt(2)),center+r*v).toShape()
    return Part.Wire([Part.makeLine(start,a),bend(a,Z,u),
        Part.makeLine(a+r*(Z+u),b+r*(Z-u)),bend(b+r*(Z-u),u,-Z),
        Part.makeLine(b,c),bend(c,-Z,Y),Part.makeLine(c+r*(Y-Z),end)])

def tube(path,outer,inner):
    edge=path.Edges[0]
    def sweep(r):
        ring=Part.makeCircle(r,edge.valueAt(edge.FirstParameter),edge.tangentAt(edge.FirstParameter))
        return path.makePipeShell([Part.Wire([ring])],True,False)
    return sweep(outer).cut(sweep(inner))

def build(doc,p):
    doc.recompute()
    w,d,t=p.Ancho.Value,p.Fondo.Value,p.Espesor.Value
    radius=p.RadioTubo.Value
    center=V(w/2,(d-t)/2,t)
    length=65*sqrt(2)
    def add(name,shape,local=True):
        if local:
            shape.rotate(V(),Z,-45)
            shape.translate(center)
        obj=doc.addObject('Part::Feature',name)
        obj.Shape=shape
    def circle(x,r,z,h):
        return Part.makeCylinder(r,h,V(x,0,z))
    def capsule(r,z,h):
        return Part.makeBox(length,2*r,h,V(0,-r,z)).fuse(
            [circle(0,r,z,h),circle(length,r,z,h)]).removeSplitter()
    # Cámara con techo de 6, aro extraíble y cerdas agrupadas.
    body=capsule(43,121,22).cut(capsule(38,120,17))
    add('Campana',body.cut([circle(0,32.5,136,8),circle(length,16,136,8)]))
    add('Aro',capsule(43,117,4).cut(capsule(37,116,6)))
    brush=[]
    for sign in (-1,1):
        for i in range(15):
            brush.append(Part.makeBox(5,4,16,V((i+.5)*length/15-2.5,sign*40-2,101)))
        for i in range(21):
            angle=(i+.5)*180/21+(0 if sign==1 else 180)
            tuft=Part.makeBox(4,5,16,V(38,-2.5,101))
            tuft.rotate(V(),Z,angle+90)
            if sign==-1: tuft.translate(V(length,0,0))
            brush.append(tuft)
    add('Cepillo',Part.makeCompound(brush))
    clamp=circle(0,39,143,20).cut(circle(0,32.5,142,22))
    clamp=clamp.fuse(Part.makeBox(16,18,20,V(-51,-9,143))).removeSplitter()
    bolt=Part.makeCylinder(2.5,24,V(-45,-12,153),Y)
    add('Brida',clamp.cut(Part.makeBox(30,3,22,V(-60,-1.5,142))).cut(bolt))
    add('Perno',bolt.fuse(Part.makeCylinder(5,4,V(-45,-13,153),Y)))
    add('Manguito',circle(length,radius+4,143,28).cut(circle(length,radius,142,30)))
    end=V(w-70,d,100)
    path=route(center+V(65,-65,143),end)
    add('GuiaTubo',Part.makeCylinder(27,t,end,-Y).cut(Part.makeCylinder(radius,t,end,-Y)),False)
    add('Manguera',tube(path,radius-2,radius-4),False)
    ribs=[tube(Part.Wire([Part.makeLine(center+V(65,-65,143),center+V(65,-65,171))]),radius,radius-2),
          tube(Part.Wire([Part.makeLine(end-40*Y,end)]),radius,radius-2)]
    for i,e in enumerate(path.Edges):
        if i==6: continue
        offset=28 if i==0 else 0
        pitch=(e.Length-offset)/round((e.Length-offset)/10)
        for j in range(round((e.Length-offset)/10)):
            a,b=[e.getParameterByLength(offset+(j+k)*pitch) for k in (.2,.8)]
            segment=Part.Wire([e.Curve.toShape(a,b)])
            ribs.append(tube(segment,radius,radius-2))
    add('Nervios',Part.makeCompound(ribs),False)
    return path
