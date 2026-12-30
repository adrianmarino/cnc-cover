"""Planos exploratorios a partir de medidas extraídas del FCStd reabierto."""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
p=Path(__file__).resolve().parent
m=json.loads((p/'cabinet_dimensions_R14.json').read_text())
w=m['Base']['x']+2*m['LateralIzquierdo']['x']; d=m['Base']['y']; h=m['LateralIzquierdo']['z']; t=m['Base']['z']; door=m['Puerta']; hole=m['CorteVentana']; visor=m['Visor']
from math import atan2,degrees,hypot
from reportlab.lib.colors import HexColor
pdf=canvas.Canvas(str(p/'cabinet_drawings_R14.pdf'),pagesize=(420*mm,297*mm))
ink,blue,shade,glass='#142D40','#006C76','#E1EAEE','#BEE5E4'
def fmt(v):
    return v if isinstance(v,str) else f'{v:.3f}'.rstrip('0').rstrip('.').replace('.',',')

def text(x,y,v,size=3.3,bold=False,color=ink,center=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    (pdf.drawCentredString if center else pdf.drawString)(x,y,fmt(v))

def line(x,y,X,Y,color=ink,width=.25,dash=False):
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(width)
    pdf.setDash([2,1] if dash else [])
    pdf.line(x,y,X,Y)

def poly(points,fill=None,width=.45):
    path=pdf.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.close()
    pdf.setDash([])
    pdf.setLineWidth(width)
    pdf.setStrokeColor(HexColor(ink))
    if fill:
        pdf.setFillColor(HexColor(fill))
    pdf.drawPath(path,fill=int(bool(fill)))

def rect(x,y,a,b,fill=None,width=.45):
    poly([(x,y),(x+a,y),(x+a,y+b),(x,y+b)],fill,width)

def dim(x,y,X,Y,delta,value):
    pdf.saveState()
    pdf.translate(x,y)
    pdf.rotate(degrees(atan2(Y-y,X-x)))
    length=hypot(X-x,Y-y)
    for a,sign in [(0,1),(length,-1)]:
        line(a,0,a,delta+(1 if delta>0 else -1),blue,.16)
        for dy in [-.48,.48]:
            line(a,delta,a+sign*2,delta+dy,blue,.2)
    line(0,delta,length,delta,blue,.18)
    text(length/2,delta+1.2,value,3.3,True,blue,True)
    pdf.restoreState()

def horizontal(x,y,length,delta,scale):
    dim(x,y,x+length/scale,y,delta,length)

def vertical(x,y,length,delta,scale):
    dim(x,y,x,y+length/scale,delta,length)

def sheet(n,title,scale):
    pdf.scale(mm,mm)
    rect(8,8,404,281,None,.35)
    line(8,34,412,34)
    for x in [100,303,365]:
        line(x,8,x,34)
    text(14,24,'3030-PROVer ULTRA',5,True)
    text(14,14,'CERRAMIENTO CNC   /   MDF '+fmt(t)+' mm',3.4)
    text(106,23,title,5.6,True)
    text(106,14,'PROVISIONAL   /   Verificar recorrido, apertura y herrajes antes del corte.',3.3,True,blue)
    text(309,24,'A3   /   mm   /   '+scale,3.6,True)
    text(309,14,'Imprimir al 100 %')
    text(371,23,f'0{n} / 08',6,True)
    text(371,14,'REV. 14',3.4,True,blue)

def heading(x,y,title):
    text(x,y,title,4,True,blue)

j=m['Burlete']
g=j['y']
band=m['InteriorJunta']['X']-j['X']
depth=d-door['Y']
assert (w,d,h,t,g,band,depth)==(800,768,640,18,4,12,790)
assert (hole['X'],hole['Z'],hole['x'],hole['z'])==(200,170,400,300)
assert (visor['X'],visor['Z'],visor['x'],visor['z'],visor['y'])==(180,150,440,340,5)
assert (m['Trasera']['x'],m['Trasera']['z'],door['x'],door['z'])==(764,604,w,h)
def panel(x,y,o,s,fill=None):
 rect(x+o['X']/s,y+o['Z']/s,o['x']/s,o['z']/s,fill,.24)
metal='#4B606C'
orange='#E08031'
items={n:o for n,o in m.items() if n.startswith(('Bisagra','Soporte','Gancho','Estribo','Cierre','Manija'))}
def hardware(x,y,s,plan=False):
 for n,o in items.items():
  color=orange if n.startswith('Cierre') else metal
  if plan:
   rect(x+o['X']/s,y+o['Y']/s,o['x']/s,o['y']/s,color,.14)
  else:
   panel(x,y,o,s,color)
for i,z in enumerate([100,320,540],1):
 for prefix in (['Bisagra','Soporte'] if i==2 else ['Bisagra','Soporte','Gancho','Cierre','Estribo']):
  o=m[prefix+str(i)]
  assert o['Z']+o['z']/2==z
assert [m['Manija'][k] for k in 'XYZxyz']==[700,-82,220,20,60,200]
sheet(1,'Armario  /  puerta superpuesta','1:10')
heading(32,274,'PLANTA   /   FRENTE ABAJO')
for key in ['LateralIzquierdo','Techo','LateralDerecho','Puerta','Burlete']:
 o=m[key]
 rect(32+o['X']/10,166+o['Y']/10,o['x']/10,o['y']/10,blue if key=='Burlete' else shade,.2)
def disk(x,y,r,color):
 pdf.setFillColor(HexColor(color))
 pdf.setStrokeColor(HexColor(ink))
 pdf.setLineWidth(.18)
 pdf.circle(x,y,r,fill=1)
for key in ('PasoCable',):
 o=m[key]
 disk(32+(o['X']+o['x']/2)/10,166+(o['Y']+o['y']/2)/10,o['x']/20,glass if key=='Manguera' else '#FFFFFF')
screws=[o for n,o in m.items() if n.startswith('Tornillo')]
assert len(screws)==24
top=[o for o in screws if o['z']==50 and o['Z']==590]
side=[o for o in screws if o['x']==50 and o['X']==750]
def centers(group,axes):
 return sorted(tuple(round(o[a]+o[a.lower()]/2,5) for a in axes) for o in group)
xy=centers(top,'XY')
yz=centers(side,'YZ')
assert xy==[(x,759) for x in (90,400,710)]
assert yz==[(y,z) for y in (90,384,678) for z in (9,631)]+[(759,z) for z in (150,320,490)]
assert xy==centers([o for o in screws if abs(o['Z'])<1e-6 and o['z']==50],'XY')
assert yz==centers([o for o in screws if abs(o['X'])<1e-6 and o['x']==50],'YZ')
for x,y in xy: disk(32+x/10,166+y/10,.5,metal)
hardware(32,166,10,True)
vertical(32,157.8,850,11,10)
vertical(112,166,d,-10,10)
horizontal(32,242.8,w,10,10)
line(32,157.8,102,157.8,blue,.14,True)
heading(32,136,'ALZADO   /   CERRADO')
panel(32,60,door,10,shade)
panel(32,60,hole,10,glass)

hardware(32,60,10)
horizontal(32,60,w,-10,10)
vertical(32,60,h,10,10)
heading(151,136,'CORTE CENTRAL   /   SOLO CARCASA')
for key in ['Base','Techo','Trasera','Visor']:
 o=m[key]
 rect(154+o['Y']/10,60+o['Z']/10,o['y']/10,o['z']/10,glass if key=='Visor' else shade,.18)
for z in (0,470):
 rect(151.8,60+z/10,1.8,17,shade,.18)
for z in (3,625):
 rect(153.6,60+z/10,.4,1.2,blue,.14)
horizontal(151.8,60,depth,-10,10)
heading(151,274,'AXONOMETRÍA   /   SIN ESCALA')
def face(pts,color):
 poly([(153+x*.072+y*.046,185+z*.082+y*.029) for x,y,z in pts],color,.28)
face([(0,0,h),(w,0,h),(w,d,h),(0,d,h)],shade)
from math import pi,cos,sin
def circle3(x,y,z,r):
 return [(x+r*cos(i*pi/18),y+r*sin(i*pi/18),z) for i in range(36)]
face(circle3(90,730,640,5),metal)
face([(w,0,0),(w,d,0),(w,d,h),(w,0,h)],'#AEC2CE')
for o,color in [(j,blue),(door,shade)]:
 a,b=o['X'],o['Y']
 u,v=w-a,b+o['y']
 face([(a,b,h-a),(u,b,h-a),(u,v,h-a),(a,v,h-a)],color)
 face([(u,b,a),(u,v,a),(u,v,h-a),(u,b,h-a)],color)
face([(0,-22,0),(w,-22,0),(w,-22,h),(0,-22,h)],'#F4F7F8')
face([(200,-22,170),(600,-22,170),(600,-22,470),(200,-22,470)],glass)
for n,o in items.items():
 a,b,c=o['X'],o['Y'],o['Z']
 u,v,e=a+o['x'],b+o['y'],c+o['z']
 color=orange if n.startswith('Cierre') else metal
 face([(a,b,c),(u,b,c),(u,b,e),(a,b,e)],color)
 face([(u,b,c),(u,v,c),(u,v,e),(u,b,e)],color)
 face([(a,b,e),(u,b,e),(u,v,e),(a,v,e)],color)
for x,y in xy: face(circle3(x,y,h,5),metal)
for y,z in yz: face([(w,y+5*cos(a*pi/18),z+5*sin(a*pi/18)) for a in range(36)],metal)
heading(270,274,'DESPIECE   /   mm')
for i,s in enumerate(['2    Laterales                  768 × 640 × 18','2    Base y techo            764 × 768 × 18','1    Trasera                     764 × 604 × 18','1    Puerta                      800 × 640 × 18','1    Visor PC                  440 × 340 × 5','1    Burlete continuo      12 × 4 cerrado']):
 text(270,260-i*10,s,3.8)
heading(270,188,'MONTAJE   /   CANTOS A 90°')
for i,s in enumerate(['Base y techo entre laterales. Trasera entre los cuatro','tableros. Sellar las juntas fijas en todo su recorrido.','24 tornillos avellanados Ø5 × 50. Ver hoja 07.','Validar anclajes y distancias al borde antes de taladrar.','','Carcasa de 800 × 768 × 640. Fondo total cerrado','de 790 sin herrajes y 850 con fijaciones y manija. Interior de','764 × 750 × 604 hasta el frente de la carcasa.','','Giro de ensayo hacia fuera, visto desde arriba en','sentido horario. Eje vertical 6 a la izquierda y 6 por','delante de la cara exterior de la puerta. Probar 110°.','Reservar espacio frontal y lateral para la maniobra.','','Herrajes en hoja 03. Servicios en hojas 05 y 06.']):
 text(270,175-i*8.5,s)
pdf.showPage()
sheet(2,'Frente, ventana y contacto de la junta','Varias')
heading(32,274,'PUERTA   /   EXTERIOR   /   1:5')
panel(32,109,door,5,shade)
panel(32,109,hole,5,glass)
for a,b in [(0,200),(200,400),(600,200)]:
 horizontal(32+a/5,109,b,-10,5)
for a,b in [(0,170),(170,300),(470,170)]:
 vertical(32,109+a/5,b,10,5)
horizontal(32,237,w,12,5)
vertical(192,109,h,-10,5)
heading(231,274,'CARCASA   /   SIN PUERTA   /   1:5')
for key,color in [('LateralIzquierdo',shade),('LateralDerecho',shade),('Base',shade),('Techo',shade),('Burlete',blue),('InteriorJunta',shade),('Trasera','#FFFFFF')]:
 panel(231,109,m[key],5,color)
disk(377,129,5.4,metal)
disk(377,129,4,shade)
horizontal(234.6,112.6,764,-14,5)
vertical(234.6,112.6,604,13,5)
text(311,178,'HUECO FRONTAL',4,True,ink,True)
text(311,167,'764 × 604',4,True,blue,True)
heading(32,85,'VISOR INTERIOR   /   CORTE HORIZONTAL   /   1:1')
rect(33,49,50,t,shade)
rect(63,67,76,5,glass)
horizontal(63,67,20,8,1)
text(91,59,'Abertura')
text(145,69,'PC de 5 mm')
text(145,60,'Solape de 20 por lado')
text(145,51,'Fijación por validar')
heading(231,85,'CANTO IZQUIERDO   /   PLANTA   /   1:1')
rect(234,45,65,t,shade)
rect(234,67,t,12,shade)
rect(237,63,band,g,blue)
horizontal(234,45,t,-7,1)
vertical(299,45,t,-7,1)
line(249,65,311,72,blue)
text(313,72,'Burlete de 12 × 4 comprimido')
text(313,63,'Centrado, margen de 3 por lado')
text(313,54,'Puerta abajo, interior arriba')
text(313,45,'Dos cierres regulables a la derecha')
pdf.showPage()

sheet(3,'Bisagras, manija y cierres','Varias')
heading(35,274,'ALZADO   /   POSICIONES DE MONTAJE   /   1:5')
panel(35,122,door,5,shade)
panel(35,122,hole,5,glass)
hardware(35,122,5)
fix={n:o for n,o in m.items() if n.startswith('Fijacion')}
assert len(fix)==24
for n,o in fix.items():
 if o['y']==20: disk(35+(o['X']+4)/5,122+(o['Z']+4)/5,.8,orange)
for z,a in [(0,100),(100,220),(320,220),(540,100)]:
 vertical(35,122+z/5,a,12,5)
for z in (100,320,540):
 line(32,122+z/5,199,122+z/5,blue,.15,True)
horizontal(35,250,710,10,5)
vertical(177,166,200,-8,5)
text(35,112,'Centros desde la base. Bisagras a la izquierda y cierres a la derecha.')
text(35,104,'Envolventes de referencia en vistas generales. No usar para perforar.')
heading(225,281,'CIERRE DERECHO   /   PLANTA   /   1:1')
# X=800 en 305, Y=0 en 174.
rect(287,174,18,91,shade)
rect(233,152,72,18,shade)
rect(290,170,12,4,blue)
rect(305,184,6,90,metal)
rect(311,200,10,62,orange)
rect(260,146,60,6,metal)
rect(305,138,15,4,metal)
rect(305,142,6,4,metal)
rect(311,142,10,58,'#B6C9CF')
line(316,217,333,228,blue)
text(335,228,'Palanca regulable')
text(335,219,'Base lateral de 90 × 40')
line(316,191,333,191,blue)
text(335,190,'Estribo en tensión')
line(319,140,333,145,blue)
text(335,145,'Gancho frontal')
text(335,136,'Tracción hacia el fondo')
vertical(305,174,10,-22,1)
horizontal(260,152,45,-23,1)
text(224,115,'Dos conjuntos a Z = 100 y 540. Liberar ambos antes de abrir.')
text(224,106,'Ajustar por igual hasta verificar el contacto en los cuatro cantos.')
heading(35,94,'BISAGRA DE ESQUINA   /   PLANTA   /   1:2')
rect(52,62,9,22,shade)
rect(52,51,33,9,shade)
rect(53.5,60,6,2,blue)
rect(49,48,3,39,metal)
rect(49,48,28,3,metal)
pdf.circle(49,48,3,stroke=1,fill=0)
text(94,76,'Nudillo Ø12 a 6 del lateral y 6 delante de la puerta.')
text(94,67,'3 soportes de 90 de alto. Hoja móvil de 38.')
text(94,58,'Alinear ejes y ajustar para junta cerrada de 4.')
text(94,49,'Probar el giro de 110° y la retención.')
heading(224,90,'MANIJA   /   CORTE POR LOS APOYOS   /   1:5')
rect(253,42,3.6,40,shade)
rect(241,42,4,40,metal)
for z in (42,78):
 rect(245,z,8,4,metal)
anchors=[m['AnclajeManija'+str(i)] for i in range(2)]
for o,level in zip(anchors,(230,410)):
 assert [round(o[k],4) for k in 'XYZxyz']==[702.5,-33,level-7.5,15,34,15]
 z=42+(o['Z']+o['z']/2-220)/5
 rect(250.8,z-.5,6,1,orange,.12)
 rect(256.6,z-1.5,.2,3,metal,.1)
 rect(256.8,z-.9,.8,1.8,orange,.1)
vertical(241,44,180,8,5)
horizontal(241,42,60,-6,5)
text(267,74,'Sección 20 × 20. Luz para dedos de 40 × 160.')
text(267,65,'Eje a 90 del canto derecho. Apoyos a Z = 230 y 410.')
text(267,56,'2 M5 × 30 desde dentro. Paso Ø5,5 y arandelas Ø15 × 1.')
text(267,47,'Entrada de 11 en cada apoyo. Confirmar rosca y profundidad útil.')
pdf.showPage()

fit=m['Fit']
assert [fit[k] for k in ('front','back','margin','travel','frameWidth','frameDepth','center')]==[147,70,62.5,625,417,456,375]
sheet(4,'Ultra 710 W   /   sin servicios','1:5')
heading(30,275,'PLANTA INTERIOR   /   FRENTE ABAJO')
heading(230,275,'ALZADO   /   SIN PUERTA')
def hull(pts):
 pts=sorted(set(pts))
 def chain(seq):
  result=[]
  for x,y in seq:
   while len(result)>1:
    a,b=result[-2]
    c,d=result[-1]
    if (c-a)*(y-b)>(d-b)*(x-a): break
    result.pop()
   result.append((x,y))
  return result[:-1]
 return chain(pts)+chain(reversed(pts))
palette={'Plates':'#7098AE','Head':'#568298','Motors':'#697884','Screen':glass,'MesaCNC':'#CEDAE1'}
solids=[(key,pts) for key,group in m['Ultra'].items() for pts in group]
for x0,y0,axis,deep in [(30,94,1,768),(230,110,2,640)]:
 rect(x0,y0,w/5,deep/5,shade)
 rect(x0+t/5,y0+(0 if axis==1 else t/5),764/5,(750 if axis==1 else 604)/5,'#FFFFFF')
 for key,pts in sorted(solids,key=lambda item:1000 if item[0]=='Screen' else max(v[2] if axis==1 else -v[1] for v in item[1])):
  poly(hull([(x0+v[0]/5,y0+v[axis]/5) for v in pts]),palette.get(key,shade),.17)
 for start,length in [(18,104.5),(122.5,555),(677.5,104.5)]:
  horizontal(x0+start/5,y0,length,-10,5)
for start,length in [(0,147),(147,533),(680,70)]:
 vertical(33.6,94+start/5,length,12,5)
for start,length in [(18,421),(439,183)]:
 vertical(233.6,110+start/5,length,13,5)
for yy in (62.5,687.5):
 line(69.6,94+yy/5,150.4,94+yy/5,orange,.45,True)
text(230,255,'Centro de mesa a 375 del frente de carcasa. Apoyo estimado a 100.')
horizontal(30+191.5/5,94+603/5,417,38,5)
vertical(30+191.5/5,94+147/5,456,16,5)
heading(30,69,'COTAS NOMINALES Y SUPUESTOS')
text(30,59,'Ultra de 555 × 533 × 421. Base 417 × 456. Croquis 516 de fondo más reserva de 17. Área útil del manual 300 × 300 × 78.')
text(30,49,'Naranja discontinuo en planta = barrido supuesto de 625. Quedan 62,5 delante y detrás. Validar con máquina y accesorios reales.')
pdf.showPage()

for key,expected in {
 'PerfilIzq':(78,84,614,24,600,8),'PerfilDer':(698,84,614,24,600,8),
 'LedIzq':(80,84,610,20,600,4),'LedDer':(700,84,610,20,600,4),
 'PasoAire':(703,750,73,54,18,54),'PasoCable':(85,725,622,10,10,18),

 'Manguito':(441,286,161,48,48,28),'GuiaTubo':(703,750,73,54,18,54)
}.items():
 assert all(abs(m[key][a]-b)<1e-5 for a,b in zip('XYZxyz',expected)),key
sheet(5,'Iluminación y aspiración   /   propuesta','Varias')
heading(32,275,'TECHO   /   PLANTA DESDE ARRIBA   /   1:5')
rect(32,86,764/5,153.6,shade)
for key in ('PerfilIzq','PerfilDer'):
 o=m[key]
 x=32+(o['X']-18)/5
 rect(x,102.8,4.8,120,'#FFE797',.2)
 line(x+2.4,86,x+2.4,239.6,blue,.18,True)
for x,y,r in [(72,730,5)]:
 disk(32+x/5,86+y/5,r/5,'#FFFFFF')
 line(32+x/5-8,86+y/5,32+x/5+8,86+y/5,blue,.16)
 line(32+x/5,86+y/5-8,32+x/5,86+y/5+8,blue,.16)
for a,b in [(0,72),(72,620),(692,72)]:
 horizontal(32+a/5,239.6,b,10,5)

vertical(32,86,730,10,5)

text(32,67,'Frente abajo. Origen en la esquina delantera izquierda del tablero.')
text(32,59,'Amarillo = 2 perfiles bajo techo, de 24 × 8 × 600, a 84 del frente.')
text(32,51,'Difusores de 20 × 4 × 600. Paso de cable Ø10 a X72, Y730.')
text(32,43,'Ver también las fijaciones de la hoja 07.')
heading(222,275,'TRASERA   /   CARA INTERIOR DESDE EL FRENTE   /   1:5')
for x,y in xy: disk(32+(x-18)/5,86+y/5,1,metal)
rect(226,115,764/5,604/5,shade)
disk(368.4,131.4,5.4,'#FFFFFF')
line(358,131.4,379,131.4,blue,.16)
line(368.4,122,368.4,141,blue,.16)
horizontal(226,115,712,-12,5)
vertical(378.8,115,82,-12,5)
line(365,135,332,165,blue)
text(299,166,'Ø54 pasante')
text(232,90,'Centro a 52 del borde derecho y 82 del inferior de la trasera.')
text(232,81,'En el conjunto queda a 70 de la derecha y a 100 de la base.')
text(232,72,'Mirando desde fuera por detrás, el paso queda a la izquierda.')
text(232,63,'Casquillo Ø54 / 40 × 18. Confirmar el acople de la aspiradora.')
text(232,54,'Sellar el encuentro fijo y prever conexión exterior desmontable.')
pdf.showPage()
sheet(6,'Manguera flexible y zapata desmontable','Varias')
heading(29,275,'PLANTA   /   SIN TECHO   /   1:5')
heading(229,275,'ALZADO   /   SIN PUERTA   /   1:5')
route=m['Recorrido']
for x,y,a in [(29,92,1),(229,112,2)]:
 rect(x,y,160,153.6 if a==1 else 128,shade)
 rect(x+3.6,y+(0 if a==1 else 3.6),152.8,150 if a==1 else 120.8,'#FFFFFF')
 if a==1:
  rect(x+39.6,y+43.2,80.8,63.6,shade)
  rect(x+140.6,y+150,10.8,3.6,metal)
  line(x+80,y+75.0,x+93,y+62.0,blue,17.2)
  for xx,yy in [(80,75.0),(93,62.0)]:disk(x+xx,y+yy,8.6,glass)
 else:
  rect(x+39.6,y+19.2,80.8,4.4,shade)
  for name in ('Campana','Cepillo','Aro','Brida','Manguito'):
   panel(x,y,m[name],5,metal if name=='Cepillo' else glass)
  disk(x+146,y+20,5.4,metal)
 pdf.setLineCap(1)
 for color,width in [(metal,8),(glass,6.7)]:
  for u,v in zip(route,route[1:]):
   line(x+u[0]/5,y+u[a]/5,x+v[0]/5,y+v[a]/5,color,width)
 pdf.setLineCap(0)
 if a==1:
  pdf.setFillColor(HexColor('#FFFFFF'))
  pdf.rect(169,245.7,10,4.2,fill=1,stroke=0)
 for i in range(1,len(route)-1,2):
  u,v=route[i-1],route[i+1]
  dx,dy=v[0]-u[0],v[a]-u[a]
  size=hypot(dx,dy)
  if size<1:continue
  xx=x+route[i][0]/5
  yy=y+route[i][a]/5
  line(xx-4*dy/size,yy+4*dx/size,xx+4*dy/size,yy-4*dx/size,metal,.3)
horizontal(29,92,465,-10,5)
vertical(29,92,310,10,5)
vertical(389,112,530,-10,5)
text(235,254,'Ø32 interior / Ø40 en crestas. Tres curvas R110 al eje.')
heading(28,67,'RECORRIDO CENTRAL   /   COTAS EN EL CONJUNTO')
text(28,57,'Toma X465, Y310, Z161. Eje superior a Z530. Bajada trasera X730, Y618.')
text(28,48,'Longitud al eje '+fmt(round(m['Longitud'],1))+' mm. Sin reserva de movimiento ni tramo exterior.')
heading(225,98,'ZAPATA   /   SECCIÓN POR AMBOS EJES   /   1:3')
# Ejes de la fresa y de la boca, separados 65 raíz de dos.
from math import sqrt
s=65*sqrt(2)
def section(x,z,w,h,col):
 rect(246+x/3,43+(z-118)/3,w/3,h/3,col,.17)
for x in [-43,s+38]:
 section(x,139,5,22,glass)
 section(x,135,5,4,metal)
 section(x,119,5,16,ink)
for x,w in [(-38,5.5),(32.5,s-48.5),(s+16,22)]:
 section(x,155,w,6,glass)
for x in [-39,32.5]:section(x,161,6.5,20,blue)
for x in [s-24,s+20]:section(x,161,4,28,metal)
horizontal(246,67,s,10,3)
text(300,85,'Brida partida Ø65. Boca Ø32.')
text(300,76,'Manguito Ø48 / 40 × 28.')
text(300,67,'Cámara de 22 y aro de 4.')
text(300,58,'Cepillo de 16 a 1 de mesa vacía.')
text(300,49,'Verificar altura, amarre y recorrido real.')
pdf.showPage()
sheet(7,'Uniones de la carcasa a 90°','Varias')
heading(30,274,'LATERAL DERECHO   /   EXTERIOR   /   1:5')
heading(226,274,'TECHO   /   DESDE ARRIBA   /   1:5')
rect(30,117,d/5,h/5,shade)
rect(226,103,764/5,d/5,shade)
for y,z in yz: disk(30+y/5,117+z/5,1,metal)
for x,y in xy: disk(226+(x-18)/5,103+y/5,1,metal)
horizontal(30,245,d,12,5)
vertical(30,117,h,10,5)
horizontal(226,256.6,764,9,5)
vertical(378.8,103,d,-10,5)
text(30,108,'Frente a la izquierda. Repetir en el lateral izquierdo desde el frente.')
text(30,99,'Y = 90 / 384 / 678 a Z = 9 y 631. Trasera en Y = 759 a Z = 150 / 320 / 490.')
text(226,94,'Frente abajo. Repetir en la base desde su cara inferior.')
text(226,85,'Desde el borde izquierdo del tablero según planta, 72 / 382 / 692.')
text(226,76,'Ejes a 9 del fondo. En la caja, X = 90 / 400 / 710 e Y = 759.')
heading(30,86,'CORTE POR EL EJE   /   2:1')
rect(30,43,36,36,shade)
rect(66,43,95,36,shade)
poly([(30,51),(35,56),(130,56),(130,66),(35,66),(30,71)],metal,.2)
horizontal(30,43,18,-7,0.5)
horizontal(66,43,32,-7,0.5)
text(138,61,'Ø5')
heading(226,64,'24 TORNILLOS   /   Ø5 × 50')
text(226,55,'Cabeza Ø10 al ras. 9 por lateral y 3 por tablero horizontal.')
text(226,47,'Rosca omitida. Alojamiento nominal. Validar guía y apriete en retal')
text(226,39,'de MDF antes de perforar. Sellar juntas y pasos.')
pdf.showPage()
sheet(8,'Ventana y fijaciones de los herrajes','Varias')
heading(32,274,'VENTANA DESDE EL FRENTE   /   1:3')
panel(-28,80,visor,3,glass)
panel(-28,80,hole,3,'#FFFFFF')
horizontal(32,80+490/3,visor['x'],12,3)
vertical(32,130,visor['z'],12,3)
horizontal(32+20/3,80+170/3,hole['x'],12,3)
vertical(172,80+170/3,hole['z'],12,3)
text(104,194,'ABERTURA',4,True,ink,True)
text(32,118,'PC de 5 detrás de la puerta. Solape de 20 en los cuatro bordes.')
text(32,109,'Esquina inferior izquierda del PC a X = 180 y Z = 150. Ver hoja 02.')
heading(32,90,'SECCIÓN DE FIJACIÓN   /   2:1')
rect(32,48,12,32,metal)
rect(44,48,36,32,shade)
poly([(32,56),(36,60),(72,60),(72,68),(36,68),(32,72)],orange,.2)
horizontal(32,48,6,-9,.5)
horizontal(44,48,14,-9,.5)
text(90,68,'24 tornillos Ø4 × 20 con cabeza Ø8 al ras.')
text(90,58,'Placa de 6 y MDF de 18. Quedan 4 sin atravesar.')
heading(216,274,'PLACAS   /   CARA EXTERIOR   /   1:1')
for prefix,x,z,a,b,origin,zc in [('Bisagra',220,218,56,38,-6,100),('Soporte',315,192,50,90,0,100),('Gancho',220,143,45,24,755,100),('Cierre',310,123,90,40,10,100)]:
 if prefix=='Soporte': z=177
 rect(x,z,a,b,shade)
 axis='X' if prefix in ('Bisagra','Gancho') else 'Y'
 for n,o in fix.items():
  if n.startswith('Fijacion'+prefix+'1'):
   disk(x+o[axis]+4-origin,z+b/2+o['Z']+4-zc,4,orange)
 text(x,z-7,prefix+'   /   '+str(a)+' × '+str(b))
heading(216,105,'CENTROS EN EL ARMARIO   /   mm')
for i,label in enumerate(['X desde la izquierda. Y desde el frente hacia el fondo. Z desde la base.',
 'Bisagras a Z = 100, 320 y 540. Cierres y ganchos a Z = 100 y 540.',
 'Hoja móvil en X = 34, a ±11 del centro en altura. Soporte en Y = 30, a ±12.',
 'Ganchos en X = 764 y 776 a la altura central. Cierres en Y = 19 y 93 a ±10.',
 'Se muestra la zona de montaje sin palanca ni nudillos. Roscas omitidas.',
 'Cotejar las placas reales y probar la retención en MDF antes de perforar.']):
 text(216,95-i*10,label)
pdf.showPage()
pdf.save()
