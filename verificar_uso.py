"""Comprobación de uso de la revisión 04. Ejecutar con python verificar_uso.py."""
import pathlib
from math import hypot
import sys
root=pathlib.Path(__file__).resolve().parent
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as App, Part
import cerramiento_parametrico as cp

doc=App.openDocument(str(root/'cerramiento_genmitsu_3030.FCStd'))
for o in doc.Objects:
    if o.TypeId=='Part::FeaturePython':
        o.Proxy=cp.Pieza.__new__(cp.Pieza)
        o.touch()
doc.recompute()
p=doc.Parametros
def v(key):
    return getattr(p,key).Value

t=v('BoardThickness')
run=v('ExteriorDepth')-doc.Techo.Shape.BoundBox.YLength
rise=v('ExteriorHeight')-doc.FrenteFijo.Shape.BoundBox.ZLength
axis=App.Vector(0,run-t,v('Height')+t+v('PivotLift'))
obstacles=Part.makeCompound([doc.getObject(k).Shape for k in
    ('Base','Techo','Trasera','FrenteFijo','CostadoIzquierdo','CostadoDerecho','Bisagras')])
moving=[doc.Tapa.Shape,doc.Policarbonato.Shape,doc.Manija.Shape]
for a,b in [(0,1),(0,2),(1,2)]:
    assert moving[a].common(moving[b]).Volume < 1e-5
mass=[obj.Volume*rho/1e9 for obj,rho in zip(moving,[700,1200])]
print('Masa estimada de tapa y visor sin herrajes (kg)', mass)
print("Masa estimada de MDF y visor (kg)",sum(doc.getObject(k).Shape.Volume*700/1e9 for k in ("Base","Techo","Trasera","FrenteFijo","CostadoIzquierdo","CostadoDerecho","Tapa"))+mass[1])
print('Panel y visor respecto de la carcasa original y ejes, sin los herrajes nuevos')
print('Giro (°), separación mínima (mm), salida frontal (mm), altura total (mm), par gravitatorio (Nm)')
results=[]
for angle in range(0,111,5):
    parts=[obj.copy() for obj in moving]
    for obj in parts:
        obj.rotate(axis,App.Vector(1,0,0),-angle)
    group=Part.makeCompound(parts)
    distance=group.distToShape(obstacles)[0]
    assert distance>0.01 and group.common(obstacles).Volume<1e-5, angle
    moment=sum(m*9.81*(axis.y-obj.Solids[0].CenterOfMass.y)/1000 for m,obj in zip(mass,parts))
    results.append((angle,distance,max(0,-group.BoundBox.YMin-t),max(group.BoundBox.ZMax+t,axis.z+t+4),moment))
    print(angle,*[round(a,2) for a in results[-1][1:]])

# Origen en el piso interior, Y=0 sobre la cara interior del frente.
eyes=[(-450,800),(-600,700),(-350,900),(-650,650)]
print('Avance, margen inferior sobre cara nominal, puntos visibles de 121 por postura, Y mínimo a Z=421 con PC')
for a in [250,run,300]:
    length=hypot(a,rise)
    offset=t*(length-rise)/a
    f=v('Height')+t-rise-offset
    inner=length-offset-t*(length-a)/rise
    for low in [(inner-v('WindowHeight'))/2,v('WindowBottom')+v('EndGap')-offset]:
        counts=[]
        for eye_y,eye_z in eyes:
            visible=0
            for i in range(11):
                for j in range(11):
                    x=(i-5)*31.35
                    y=v('Depth')/2+(j-5)*30.7
                    z=100
                    passes=True
                    for n in [0,t]:
                        u=(n*length+rise*eye_y-a*(eye_z-f))/(-rise*(y-eye_y)+a*(z-eye_z))
                        s=((eye_y+u*(y-eye_y))*a+(eye_z+u*(z-eye_z)-f)*rise)/length
                        passes &= 0<u<1 and low<=s<=low+v('WindowHeight') and abs(u*x)<=v('WindowWidth')/2
                    visible+=passes
            counts.append(visible)
        print(round(a),round(low,2),counts,round(((v('MachineHeight')-f)*a+v('GlassThickness')*length)/rise,2))

def shape(name):
    item=doc.getObject(name)
    assert 'Invalid' not in item.State and item.Shape.isValid(),name
    return item.Shape

def clear(a,b):
    first,second=shape(a),shape(b)
    if first.BoundBox.intersect(second.BoundBox):
        volume=first.common(second).Volume
        assert volume<1e-4,(angle,a,b,volume)

moving_names=['Tapa','Manija','Policarbonato','Ganchos','SoportesMoviles','Compases']
fixed_names=['BastidorCNC','BarridoMesa','ZonaMaxima','Marco','Burlete','Bisagras',
             'Base','Techo','Trasera','FrenteFijo','CostadoIzquierdo','CostadoDerecho','Cierres']
angle=0
for i,name in enumerate(fixed_names):
    for other in fixed_names[:i]:
        clear(name,other)
for name,dims in [('BastidorCNC',(555,533,421)),('ZonaMaxima',(313.5,307,78.5)),('BarridoMesa',(350,625,25))]:
    box=shape(name).BoundBox
    assert all(abs(x-y)<1e-6 for x,y in zip((box.XLength,box.YLength,box.ZLength),dims))
    print(name,box)
seal=shape('Burlete')
a=v('Width')-2*v('SealInset')
b=v('SlopeLength')-2*v('SealInset')
bw=v('SealWidth')
area=a*b-(a-2*bw)*(b-2*bw)
for name in ['Tapa','Marco']:
    shared=sum(f.common(g).Area for f in seal.Faces for g in shape(name).Faces
               if f.BoundBox.intersect(g.BoundBox) and f.Area>area*0.9 and g.Area>area*0.9)
    assert abs(shared-area)<1e-3,(name,area,shared)
    print('Área de contacto nominal de junta (mm²)',name,round(shared,2))
print('Longitud por eje medio de junta (mm)',round(2*(a+b-2*bw),2))
free=[]
print('Grados | compás entre centros | distancia al marco | separación de tapa y junta (mm)')
for angle in [*range(0,111,5),0]:
    p.set('B47',str(angle))
    doc.recompute()
    assert p.OpenDegrees==angle
    for i,name in enumerate(moving_names):
        for other in fixed_names+moving_names[:i]:
            clear(name,other)
    stick=shape('Compases')
    # Longitud del compás medida sobre el eje del vástago móvil.
    free.append(stick.distToShape(shape('BastidorCNC'))[0])
    rod=stick.Solids[1]
    length=355+max(e.Length for e in rod.Edges)
    print(angle,round(length,2),round(stick.distToShape(shape('Marco'))[0],2),round(shape('Tapa').distToShape(shape('Burlete'))[0],2),flush=True)
    if angle==0:
        assert shape('Burlete').distToShape(shape('Tapa'))[0]<1e-5
        assert shape('Tapa').BoundBox.ZMax<620
    if angle==110: assert shape('Tapa').BoundBox.ZMax>1070
print('Sin interferencia volumétrica en las posiciones ensayadas. Cierre recuperado.')

print('Separación mínima muestreada compases a bastidor aproximado (mm)',round(min(free),2))
