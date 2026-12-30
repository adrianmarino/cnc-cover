"""Generar modelo experimental: /usr/bin/python cabinet.py."""
import sys, json
from pathlib import Path
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as App, Part
import pathlib
root=pathlib.Path(__file__).resolve().parent
doc=App.newDocument('ArmarioExperimental')
p=doc.addObject('Spreadsheet::Sheet','Parametros'); p.Label='Parámetros R14 experimental'
for row,(name,value) in enumerate([('Ancho',800),('Fondo',768),('Alto',640),('Espesor',18),('Comprimido',4),('Banda',12),('VentanaAncho',400),('VentanaAlto',300),('Solape',20),('VisorEspesor',5),('Retiro',100),('MargenManija',90),('LargoLed',600),('RadioTubo',20)],1):
 p.set('A%d'%row,name); p.set('B%d'%row,str(value)+' mm'); p.setAlias('B%d'%row,name)
def box(name,label,dimensions,position):
 o=doc.addObject('Part::Box',name); o.Label=label
 for prop,expr in zip(('Length','Width','Height'),dimensions): o.setExpression(prop,expr)
 for axis,expr in zip(('x','y','z'),position): o.setExpression('Placement.Base.'+axis,expr)
 return o
P='Parametros.'
l=box('LateralIzquierdoBruto','Lateral izquierdo',('Parametros.Espesor','Parametros.Fondo','Parametros.Alto'),('0 mm','0 mm','0 mm'))
r=box('LateralDerechoBruto','Lateral derecho',('Parametros.Espesor','Parametros.Fondo','Parametros.Alto'),('Parametros.Ancho-Parametros.Espesor','0 mm','0 mm'))
b=box('BaseBruto','Base',('Parametros.Ancho-2*Parametros.Espesor','Parametros.Fondo','Parametros.Espesor'),('Parametros.Espesor','0 mm','0 mm'))
t=box('TableroSuperior','Techo bruto',('Parametros.Ancho-2*Parametros.Espesor','Parametros.Fondo','Parametros.Espesor'),('Parametros.Espesor','0 mm','Parametros.Alto-Parametros.Espesor'))
def cylinder(name,radius,height,x,y,z):
 obj=doc.addObject('Part::Cylinder',name)
 for prop,value in zip(('Radius','Height','Placement.Base.x','Placement.Base.y','Placement.Base.z'),(radius,height,x,y,z)):
  obj.setExpression(prop,value)
 return obj

def subtract(name,base,tool):
 obj=doc.addObject('Part::Cut',name)
 obj.Base=base
 obj.Tool=tool
 base.Visibility=tool.Visibility=False
 return obj

cx='Parametros.Ancho/2'
cy='(Parametros.Fondo-Parametros.Espesor)/2'
hx=cx+'+65 mm'
hy=cy+'-65 mm'
roof='Parametros.Alto-Parametros.Espesor'
passage=cylinder('PasoAire','27 mm','Parametros.Espesor','Parametros.Ancho-70 mm','Parametros.Fondo','100 mm')
passage.Placement=App.Placement(App.Vector(),App.Rotation(App.Vector(1,0,0),90))
wire=cylinder('PasoCable','5 mm','Parametros.Espesor','90 mm','Parametros.Fondo-38 mm',roof)
t=subtract('TechoBruto',t,wire)
t.Label='Techo con pasos de servicio'
back=box('PanelPosterior','Trasera',('Parametros.Ancho-2*Parametros.Espesor','Parametros.Espesor','Parametros.Alto-2*Parametros.Espesor'),('Parametros.Espesor','Parametros.Fondo-Parametros.Espesor','Parametros.Espesor'))
back=subtract('TraseraBruto',back,passage)
V=App.Vector
front='0 mm-Parametros.Espesor-Parametros.Comprimido'
door=box('TableroPuerta','Puerta sin perforar',('Parametros.Ancho','Parametros.Espesor','Parametros.Alto'),('0 mm',front,'0 mm'))
hole=box('CorteVentana','Herramienta abertura',('Parametros.VentanaAncho','Parametros.Espesor+2 mm','Parametros.VentanaAlto'),('(Parametros.Ancho-Parametros.VentanaAncho)/2',front+'-1 mm','(Parametros.Alto-Parametros.VentanaAlto)/2'))
cut=doc.addObject('Part::Cut','FrenteBruto'); cut.Label='Puerta con abertura'; cut.Base=door; cut.Tool=hole
visor=box('Visor','Visor provisional policarbonato',('Parametros.VentanaAncho+2*Parametros.Solape','Parametros.VisorEspesor','Parametros.VentanaAlto+2*Parametros.Solape'),('(Parametros.Ancho-Parametros.VentanaAncho)/2-Parametros.Solape','0 mm-Parametros.Comprimido','(Parametros.Alto-Parametros.VentanaAlto)/2-Parametros.Solape'))
def ring_blank(name,sign):
 margin=f'(Parametros.Espesor{sign}Parametros.Banda)/2'
 return box(name,name,('Parametros.Ancho-2*'+margin,'Parametros.Comprimido','Parametros.Alto-2*'+margin),(margin,'0 mm-Parametros.Comprimido',margin))
seal=doc.addObject('Part::Cut','Burlete')
seal.Base=ring_blank('ExteriorJunta','-')
seal.Tool=ring_blank('InteriorJunta','+')
for obj in (door,hole,seal.Base,seal.Tool):
 obj.Visibility=False
doc.recompute()
names=['LateralIzquierdo','LateralDerecho','Base','Techo','Trasera','Puerta',visor.Name,seal.Name]
V=App.Vector
def block(x,y,z,a,b,c):
 return Part.makeBox(a,b,c,V(x,y,z))
def hardware(name,parts,x,y,z):
 o=doc.addObject('Part::Feature',name)
 o.Shape=parts[0].fuse(parts[1:]).removeSplitter() if len(parts)>1 else parts[0]
 for axis,value in zip('xyz',(x,y,z)):
  o.setExpression('Placement.Base.'+axis,value)
 names.append(name)

for i,z in enumerate(('Parametros.Retiro','Parametros.Alto/2','Parametros.Alto-Parametros.Retiro'),1):
 # Tres nudillos coaxiales. El pasador queda dentro de la reserva cilíndrica.
 fixed=[block(0,28,-20,6,50,40)]
 for suffix,bottom in [('A',-45),('B',20)]:
  fixed.extend([Part.makeCylinder(6,25,V(0,0,bottom)),block(0,0,bottom,6,78,25)])
 hardware(f'Soporte{i}',fixed,'-6 mm',front+'-6 mm',z)
 hardware(f'Bisagra{i}',[Part.makeCylinder(6,38,V()),block(0,0,0,56,6,38)],'-6 mm',front+'-6 mm',z+'-19 mm')
 if i==2: continue
 hardware(f'Cierre{i}',[block(0,0,-20,6,90,40),block(6,16,-11,10,62,22)],'Parametros.Ancho','10 mm',z)
 hardware(f'Gancho{i}',[block(-45,-6,-12,60,6,24),block(0,-14,-6,6,8,12),block(6,-14,-6,9,4,12)],'Parametros.Ancho',front,z)
 # Estribo en U en posición de tracción. Se desengancha antes del giro.
 hardware(f'Estribo{i}',[block(6,-10,-16,10,4,32)]+[block(6,-6,k,10,50,4) for k in (-16,12)]+[block(6,44,-16,10,4,32)],'Parametros.Ancho',front,z)
hardware('Manija',[block(-10,-60,-100,20,20,200)]+[block(-10,-40,k,20,40,20) for k in (-100,80)],'Parametros.Ancho-Parametros.MargenManija',front,'Parametros.Alto/2')
# Envolvente nominal sin rosca. La ranura queda libre dentro del avellanado.
tools=[[] for _ in range(6)]
def screw(name,point,axis,i,j):
 v=V(*axis)
 q=V(*point)
 head=Part.makeCone(5,2.5,2.5,q,v)
 blank=head.fuse(Part.makeCylinder(2.5,47.5,q+v*2.5,v))
 slot=block(-3,-.65,-.1,6,1.3,1.6)
 slot.Placement=App.Placement(q,App.Rotation(V(0,0,1),v)).multiply(slot.Placement)
 hardware('Tornillo'+name,[blank.cut(slot)],'0 mm','0 mm','0 mm')
 tools[i].append(blank)
 tools[j].append(blank)
for i,(side,x,dx) in enumerate([('Izq',0,1),('Der',800,-1)]):
 for k,y in enumerate([90,384,678]):
  for j,z in enumerate([9,631]):
   screw(side+str(k)+'Fila'+str(j),(x,y,z),(dx,0,0),i,2+j)
 for k,z in enumerate([150,320,490]):
  screw(side+'Fondo'+str(k),(x,759,z),(dx,0,0),i,4)
for j,(z,dz) in enumerate([(0,1),(640,-1)]):
 for k,x in enumerate([90,400,710]):
  screw('Plano'+str(j)+'Fondo'+str(k),(x,759,z),(0,0,dz),2+j,4)
doc.recompute()
def mount(key,index,points,axis):
 plate=doc.getObject(key)
 pos=App.Placement(plate.Placement)
 shape=plate.Shape.copy()
 shape.Placement=App.Placement()
 v=V(*axis)
 for k,point in enumerate(points):
  q=V(*point)
  blank=Part.makeCone(4,2,2,q,v).fuse(Part.makeCylinder(2,18,q+v*2,v))
  slot=block(-2.4,-.5,-.1,4.8,1,1.3)
  slot.Placement=App.Placement(q,App.Rotation(V(0,0,1),v)).multiply(slot.Placement)
  hardware('Fijacion'+key+'N'+str(k),[blank.cut(slot)],'0 mm','0 mm','0 mm')
  tools[index].append(blank)
  local=blank.copy()
  local.translate(-pos.Base)
  shape=shape.cut(local)
 plate.Shape=shape
 plate.Placement=pos
for i,z in enumerate([100,320,540],1):
 mount('Soporte'+str(i),0,[( -6,30,z+a) for a in (-12,12)],(1,0,0))
 mount('Bisagra'+str(i),5,[(34,-28,z+a) for a in (-11,11)],(0,1,0))
 if i!=2:
  mount('Gancho'+str(i),5,[(x,-28,z) for x in (764,776)],(0,1,0))
  mount('Cierre'+str(i),1,[(806,y,z+a) for y in (19,93) for a in (-10,10)],(-1,0,0))
# M5 desde el interior. La arandela queda entre el MDF y la cabeza.
handle=doc.Manija
origin=App.Placement(handle.Placement)
body=handle.Shape.copy()
body.Placement=App.Placement()
for k,z in enumerate((-90,90)):
 q=origin.Base+V(0,18,z)
 def axial(radius,start,length):
  return Part.makeCylinder(radius,length,q+V(0,start,0),V(0,1,0))
 tools[5].append(axial(2.75,-18,18))
 body=body.cut(Part.makeCylinder(2.5,14,V(0,0,z),V(0,-1,0)))
 head=axial(4.5,1,4).cut(block(q.x-3,q.y+3.5,q.z-.6,6,2,1.2))
 washer=axial(7.5,0,1).cut(axial(2.75,0,1))
 hardware('AnclajeManija'+str(k),[axial(2.5,-29,30),head,washer],'0 mm','0 mm','0 mm')
handle.Shape=body
handle.Placement=origin
for i,panel in enumerate([l,r,b,t,back,cut]):
 tool=doc.addObject('Part::Feature','Alojamiento')
 tool.Shape=Part.makeCompound(tools[i])
 subtract(names[i],panel,tool)
doc.recompute()
for side,center in [('Izq','90 mm'),('Der','Parametros.Ancho-90 mm')]:
 for label,width,depth,drop in [('Perfil',24,8,8),('Led',20,4,12)]:
  name=label+side
  box(name,name,(f'{width} mm','Parametros.LargoLed',f'{depth} mm'),
      (center+f'-{width//2} mm','(Parametros.Fondo-Parametros.LargoLed)/2',roof+f'-{drop} mm'))
  names.append(name)
sys.path.insert(0,str(root))
import machine, extraction
path3d=extraction.build(doc,p)
names.extend(extraction.colors)
machine.build(doc)
doc.recompute()
path=str(root/'cabinet_R14.FCStd')
doc.saveAs(path)
App.closeDocument(doc.Name)
doc=App.openDocument(path)
doc.recompute()
import json
out={}
parts=[doc.getObject(n).Shape for n in names]
def check_pair(a,b,label):
 if not a.BoundBox.intersect(b.BoundBox): return
 for u in a.Solids:
  if not u.BoundBox.intersect(b.BoundBox): continue
  for v in b.Solids:
   if u.BoundBox.intersect(v.BoundBox):
    assert u.common(v).Volume<1e-5,(label,u.BoundBox,v.BoundBox)
for i,a in enumerate(parts):
 assert a.isValid() and len(a.Solids)>=1,names[i]
 for other in parts[:i]:
  if a.BoundBox.intersect(other.BoundBox) and not (names[i]=='Nervios' and other.isSame(parts[-2])):
   check_pair(a,other,names[i])
for name in names+['CorteVentana','InteriorJunta','PasoAire','PasoCable']:
 bb=doc.getObject(name).Shape.BoundBox
 out[name]=dict(x=bb.XLength,y=bb.YLength,z=bb.ZLength,X=bb.XMin,Y=bb.YMin,Z=bb.ZMin)
assert abs(parts[5].Volume-((800*640-400*300)*18-(10*14*4+2*18*2.75**2)*3.141592653589793))<1e-5
assert abs(parts[7].Volume-4*(794*634-770*610))<1e-5
assert Part.makeCompound(parts[:8]).BoundBox.YLength==790
assert all(abs(a-b)<1e-6 for a,b in zip((Part.makeCompound(parts).BoundBox.XLength,Part.makeCompound(parts).BoundBox.YLength),(828,850)))
released=[]
for n,a in zip(names,parts):
 if n.startswith('Estribo'):
  parked=a.copy()
  parked.rotate(V(816,24,0),V(0,0,1),180)
  assert all(parked.common(b).Volume<1e-6 for b in parts if parked.BoundBox.intersect(b.BoundBox))
  released.append(parked)
for angle in range(0,111,5):
 for name,part in zip(names,parts):
  if not name.startswith(("AnclajeManija","FijacionBisagra","FijacionGancho","Puerta","Visor","Bisagra","Gancho","Manija")): continue
  moving=part.copy()
  moving.rotate(App.Vector(-6,-28,0),App.Vector(0,0,1),-angle)
  for fixed in released+[a for n,a in zip(names,parts) if n.startswith(("Lateral","Techo","Base","Trasera","Burlete","Soporte","Cierre","Tornillo","FijacionSoporte","FijacionCierre"))]:
   if moving.BoundBox.intersect(fixed.BoundBox):
    assert moving.common(fixed).Volume<1e-5
physical=[]
geometry={}
for key in machine.colors:
 shape=doc.getObject(key).Shape
 assert shape.isValid() and shape.Volume>0,key
 if key in ('ZonaMaxima','BarridoMesa'):
  continue
 geometry[key]=[]
 for solid in shape.Solids:
  for other in parts+physical:
   if solid.BoundBox.intersect(other.BoundBox):
    check_pair(solid,other,key)
  physical.append(solid)
  geometry[key].append([list(v) for v in solid.tessellate(0.6)[0]])
bb=Part.makeCompound(physical).BoundBox
print(bb,len(physical))
assert all(abs(a-b)<1e-5 for a,b in zip((bb.XLength,bb.YLength,bb.ZLength),(555,533,421)))
from math import pi
for i,raw in enumerate([768*640,768*640,764*768,764*768-25*pi,764*604-729*pi]):
 through=[9,9,3,3,0][i]
 blind=[0,0,6,6,12][i]
 removed=[6,8,0,0,0][i]*14*4*pi+pi*(through*(2.5*(25+12.5+6.25)/3+15.5*6.25)+blind*32*6.25)
 assert abs(raw*18-parts[i].Volume-removed)<1e-4,i
assert abs(doc.Campana.Shape.BoundBox.ZMin-doc.MesaCNC.Shape.BoundBox.ZMax-21)<1e-4
assert abs(doc.Cepillo.Shape.BoundBox.ZMin-doc.MesaCNC.Shape.BoundBox.ZMax-1)<1e-4
out['Recorrido']=[list(v) for v in path3d.discretize(Number=180)]
out['Longitud']=path3d.Length
print(path3d.Length)
base=doc.Plates.Shape.Solids[4].BoundBox
frame=doc.Frame.Shape.Solids[0].BoundBox
assert base.XLength==417 and frame.YLength+2*base.YLength==456
sweep=doc.BarridoMesa.Shape.BoundBox
assert (bb.YMin,bb.YMax,sweep.YMin,sweep.YMax)==(147,680,62.5,687.5)
for delta in (-153.5,0,153.5):
 table=doc.MesaCNC.Shape.copy()
 table.translate(V(0,delta,0))
 for obstacle in parts+physical[:-1]:
  check_pair(table,obstacle,'Mesa en Y')
out['Fit']=dict(width=bb.XLength,height=bb.ZLength,depth=bb.YLength,
 front=bb.YMin,back=doc.Trasera.Shape.BoundBox.YMin-bb.YMax,
 travel=sweep.YLength,margin=sweep.YMin,center=sweep.Center.y,
 frameWidth=base.XLength,frameDepth=frame.YLength+2*base.YLength)
out['Ultra']=geometry
(root/'cabinet_dimensions_R14.json').write_text(json.dumps(out,indent=2))
print(len(parts), "componentes válidos")
