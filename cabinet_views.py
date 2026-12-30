"""Exportar líneas visibles y secciones del modelo guardado con FreeCAD."""
import sys
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as App,Part,TechDraw
import pathlib,sys,json
import machine
V=App.Vector
root=pathlib.Path(__file__).resolve().parent
doc=App.openDocument(str(root/'cabinet_R14.FCStd'))
doc.recompute()
data=json.loads((root/'cabinet_dimensions_R14.json').read_text())
parts={}
for name,d in data.items():
 if not isinstance(d,dict) or 'X' not in d: continue
 shape=doc.getObject(name).Shape
 box=shape.BoundBox
 assert shape.isValid() and shape.Solids and all(abs(d[k]-v)<1e-5 for k,v in zip('XYZxyz',(box.XMin,box.YMin,box.ZMin,box.XLength,box.YLength,box.ZLength))),name
 parts[name]=shape
case=['Base','Techo','Trasera','LateralIzquierdo','LateralDerecho']
front=case+['Puerta','Visor','Burlete']+[n for n in parts if n.startswith(('Bisagra','Gancho','Cierre','Estribo','Soporte','Manija','Tornillo','Anclaje','Fijacion'))]
cnc=[n for n in machine.colors if n not in ('ZonaMaxima','BarridoMesa')]
shoe=['Campana','Brida','Perno','Manguito','Aro','Cepillo']
def compound(keys):
 return Part.makeCompound([doc.getObject(k).Shape for k in keys])
def paths(edges):
 return [[[p.x,p.y] for p in e.discretize(Deflection=.06)] for e in edges if e.Length>.001]
views={}
def draw(key,names,angle=0,turn=0):
 obj=compound(names)
 if turn: obj.rotate(V(),V(0,0,1),turn)
 if angle: obj.rotate(V(),V(1,0,0),angle)
 visible,smooth,_,outline,*_=TechDraw.projectEx(obj,V(0,0,1))
 views[key]=paths(visible.Edges+smooth.Edges+outline.Edges)
for key,names in [('box',front),('machine',cnc),('shoe',shoe)]:
 draw(key+'Top',names)
 draw(key+'Front',names,-90)
draw('iso',front,-60,-35)
draw('latch',['Cierre1','Gancho1','Estribo1'])
draw('hinge',['Bisagra1','Soporte1'])
draw('left',['LateralIzquierdo'],-90,90)
draw('bottom',['Base'],180)
for n,expected in {'LateralIzquierdo':(18,768,640),'LateralDerecho':(18,768,640),
 'Base':(764,768,18),'Techo':(764,768,18),'Trasera':(764,18,604),
 'Puerta':(800,18,640),'Visor':(440,5,340)}.items():
 assert tuple(data[n][k] for k in 'xyz')==expected,n
def center(n): return parts[n].BoundBox.Center
for i,z in enumerate((100,320,540),1):
 for key,coords in [('Bisagra',[(34,z-11),(34,z+11)]),('Soporte',[(30,z-12),(30,z+12)]),
                    ('Gancho',[(764,z),(776,z)]),('Cierre',[(y,z+a) for y in (19,93) for a in (-10,10)])]:
  if i==2 and key in ('Gancho','Cierre'): continue
  for j,(a,b) in enumerate(coords):
   c=center(f'Fijacion{key}{i}N{j}')
   assert abs(c.z-b)<1e-6 and abs((c.x if key in ('Bisagra','Gancho') else c.y)-a)<1e-6
assert compound(cnc).BoundBox.YMin==147
assert compound(cnc).BoundBox.YMax==680
assert doc.BarridoMesa.Shape.BoundBox.YLength==625
cut=compound(case+['Puerta','Burlete','Visor'])
cut.rotate(V(),V(0,0,1),-90)
cut.rotate(V(),V(1,0,0),-90)
views['cross']=paths(cut.section(Part.makePlane(900,700,V(-100,-10,350))).Edges)
assert views['cross']
draw('rear',['Trasera'],-90)
draw('door',['Puerta'],-90)
draw('roof',['Techo'])
draw('right',['LateralDerecho'],-90,-90)
obj=compound(shoe)
obj.translate(V(-400,-375,0))
obj.rotate(V(),V(0,0,1),45)
obj.rotate(V(),V(1,0,0),-90)
views['section']=paths(obj.section(Part.makePlane(300,200,V(-100,50,0))).Edges)
pathlib.Path(sys.argv[1]).write_text(json.dumps(views))
