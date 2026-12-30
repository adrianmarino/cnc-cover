"""Ultra 710 W. Geometría de referencia en mm, centrada en la mesa."""
import FreeCAD as App, Part
V=App.Vector
colors={'Frame':'a5b5bf','Plates':'25617c','Rails':'dee7ec','Motors':'28323c',
        'Spindle':'c5d3dc','Head':'174861','Screen':'75cbd5','Knobs':'e38234',
        'MesaCNC':'b9cbd7','ZonaMaxima':'16dc81','BarridoMesa':'ffa326'}
def build(doc):
    groups={k:[] for k in colors}
    def box(k,x,y,z,w,d,h):
        groups[k].append(Part.makeBox(w,d,h,V(x,y,z)))
    def shaft(k,x,y,z,r,length,axis=(0,0,1)):
        groups[k].append(Part.makeCylinder(r,length,V(x,y,z),V(*axis)))
    X,Y=(1,0,0),(0,1,0)
    for x in (-208.5,168.5):
        box('Frame',x,-216,0,40,432,50)
        box('Rails',x+13,-216,50,14,432,10)
        for y in (-110,70):
            box('Plates',x+2,y,60,36,40,18)
    for y in (-228,216):
        box('Plates',-208.5,y,0,417,12,50)
    shaft('Rails',0,-216,30,7,432,Y)
    box('Motors',-21,228,4,42,60,42)
    # Reserva de 17 mm entre el croquis de 516 y la ficha de 533.
    shaft('Motors',0,288,25,9,17,Y)
    for x in (-222.5,208.5):
        outline=[(18,0),(180,0),(180,52),(150,90),(150,315),
                 (65,315),(65,90),(18,52)]
        points=[V(x,y,z) for y,z in outline]
        groups['Plates'].append(Part.Face(Part.makePolygon(points+points[:1])).extrude(V(14,0,0)))
    box('Frame',-208.5,95,185,417,55,130)
    for z in (199,287):
        box('Rails',-208.5,83,z,417,12,14)
    shaft('Rails',-208.5,84,250,7,417,X)
    box('Motors',-277.5,85,229,55,42,42)
    groups['Head'].append(Part.makeBox(90,12,131,V(-45,71,184)).cut(Part.makeCylinder(8,90,V(-45,84,250),V(*X))))
    for x in (-36,24):
        box('Rails',x,59,185,12,12,130)
    shaft('Rails',0,65,185,6,130)
    box('Head',-45,40,180,90,19,150)
    box('Rails',-34,40,330,68,43,10)
    box('Motors',-21,40,340,42,42,53)
    shaft('Rails',0,61,393,9,8)
    # Abrazadera taladrada para el cuerpo cilíndrico.
    collar=Part.makeBox(90,80,220-185,V(-45,-40,185))
    groups['Head'].append(collar.cut(Part.makeCylinder(32.5,35,V(0,0,185))))
    shaft('Spindle',0,0,130,32.5,145)
    shaft('Motors',0,0,275,38,68)
    shaft('Spindle',0,0,117,13,13)
    shaft('Motors',0,0,107,10,10)
    shaft('Knobs',0,0,101,3,6)
    shaft('Motors',0,0,343,7,23)
    shaft("Motors",0,0,366,4,55)
    for i in range(12):
        box('Motors',-12+i*17,104,315,16,26,18)
    box('Plates',208.5,-205,20,14.5,18,15)
    panel=Part.makeBox(54.5,15,108,V(223,-210,15))
    display=Part.makeBox(42,2,63,V(229,-212,52))
    knob=Part.makeCylinder(11,6,V(250,-216,34),V(*Y))
    for key,shape in [('Motors',panel),('Screen',display),('Rails',knob)]:
        shape.rotate(V(223,-210,15),V(*X),-18)
        groups[key].append(shape)
    bed=Part.makeBox(404,318,22,V(-202,-159,78))
    holes=[Part.makeCylinder(3,10,V(x,y,90)) for x in range(-175,176,50) for y in range(-125,126,50)]
    groups['MesaCNC'].append(bed.cut(holes))
    box('ZonaMaxima',-156.75,-153.5,100,313.5,307,78.5)
    box('BarridoMesa',-202,-312.5,78,404,625,22)
    group=doc.addObject('App::DocumentObjectGroup','Ultra')
    group.Label='Ultra 710 W | referencia aproximada'
    for name,pieces in groups.items():
        obj=doc.addObject('Part::Feature',name)
        obj.Shape=Part.makeCompound(pieces)
        for axis,expr in zip('xyz',('Parametros.Ancho/2','(Parametros.Fondo-Parametros.Espesor)/2','Parametros.Espesor')):
            obj.setExpression('Placement.Base.'+axis,expr)
        group.addObject(obj)
        obj.Visibility=name not in ('ZonaMaxima','BarridoMesa')
