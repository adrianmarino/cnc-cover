from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import json
from pathlib import Path
root=Path(__file__).resolve().parent
m=json.loads((root/'cabinet_dimensions_R14.json').read_text())
parts=['Base','LateralIzquierdo','Techo','LateralDerecho','Puerta','Trasera']
import re, zipfile
import xml.etree.ElementTree as ET
from itertools import product
blanks=['BaseBruto','LateralIzquierdoBruto','TableroSuperior','LateralDerechoBruto','TableroPuerta','PanelPosterior']
dims=[]
with zipfile.ZipFile(root/'cabinet_R14.FCStd') as z:
 doc=ET.fromstring(z.read('Document.xml'))
 for name,blank,axes in zip(parts,blanks,['xy','zy','xy','zy','xz','xz']):
  shape=z.read(blank+'.Shape.brp').decode()
  vertices=[tuple(map(float,t.split())) for t in re.findall(r'^Ve\n.*\n(.*)',shape,re.M)]
  d=m[name]
  assert set(vertices)==set(product(*[(0,d[k]) for k in 'xyz']))
  pos=doc.find(f".//ObjectData/Object[@name='{blank}']/Properties/Property[@name='Placement']/PropertyPlacement")
  assert float(pos.get('A'))==0 and all(float(pos.get('P'+k))==d[k.upper()] for k in 'xyz')
  assert d[({'x','y','z'}-set(axes)).pop()]==18
  dims.append(tuple(int(d[k]) for k in axes))
assert dims==[(764,768),(640,768),(764,768),(640,768),(800,640),(764,604)]
assert 18+764+18==800 and 18+604+18==640 and 768-18==750

def run(full,kerf):
 # Each operation separates a net rectangle from the remaining stock.
 cuts=[]
 def split(stock,axis,length):
  a,b=list(stock),list(stock)
  a[axis]=length
  b[axis]-=length+kerf
  assert min(b)>0
  cuts.append(kerf*stock[1-axis])
  return tuple(a),tuple(b)
 stock=(2600,1830)
 out=[]; off=[]
 for i,w in enumerate([768,768,640] if full else [860,860,None]):
  if w: strip,stock=split(stock,0,w)
  else: strip,stock=stock,None
  if full:
   for k in (2*i,2*i+1):
    a,b=dims[k]
    piece,strip=split(strip,1,a)
    if k==5:
     piece,trim=split(piece,0,b)
     off.append(trim)
    assert piece==(b,a)
    out.append(piece)
   off.append(strip)
  else:
   out.extend(split(strip,1,910))
 if stock: off.append(stock)
 assert len(cuts)==(10 if full else 5)
 assert abs(sum(x*y for x,y in out+off)+sum(cuts)-2600*1830)<1e-6
 if not full: assert all(min(x,y)>=800 for x,y in out)
 return out,off
for kerf in [2,3,3.2,4,5]:
 for mode in [False,True]: print(kerf,mode,run(mode,kerf))
c=Canvas(str(root/'Cortes_R14.pdf'),pagesize=(595,842))
ink='#15334A'; teal='#006C67'; red='#B53B18'
def txt(x,y,s,n=13,color=ink,b=True,center=False):
 c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if b else 'Helvetica',n)
 (c.drawCentredString if center else c.drawString)(x,842-y,s)
def box(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def cut(x,y,u,v):
 c.setStrokeColor(HexColor(red));c.setLineWidth(1.6);c.line(x,842-y,u,842-v)
for full in [False,True]:
 txt(35,38,'CNC   /   R14 / C2          MDF ENCHAPADO   /   18 mm',12,teal)
 txt(518,38,'02 / 03' if full else '01 / 03',11)
 txt(35,78,'B   /   Solo con diseño validado' if full else 'A   /   Solo para transporte',28)
 txt(35,105,'Placa entera de 2600 × 1830 mm sin veta. Elegir solo una opción.',15)
 txt(35,128,'Medidas netas en mm. Descontar el disco del sobrante. Croquis sin escala.',12,ink,False)
 txt(35,157,'2600   /   lado largo',12,teal)
 txt(396,157,'Rojo = línea de corte',12,red)
 box(35,168,520,366,'#EAEDEF')
 x=35
 for i,w in enumerate([768,768,640] if full else [860,860,872]):
  y=168
  for j in range(2):
   k=i*2+j
   a,b=dims[k] if full else run(False,4)[0][k][::-1]
   h=.2*a; d=.2*b
   box(x,y,d,h,['#D2EEEA','#DAE7F7'][j])
   mid=x+d/2
   txt(mid,y+h/2-6,['Base','Lateral izq.','Techo','Lateral der.','Puerta','Trasera'][k] if full else 'Bloque '+str(k+1),14,ink,True,True)
   txt(mid,y+h/2+16,f'{b} × {a}'+('' if full or (i<2 and not j) else '*'),16,teal,True,True)
   if b<w:cut(x+d,y,x+d,y+h)
   if full or not j:cut(x,y+h,x+w*.2,y+h)
   y+=h+.8
  if full or i<2:cut(x+w*.2,168,x+w*.2,534)
  x+=w*.2+.8
 if full:
  txt(530,355,'R',13,ink,True,True)
  txt(35,564,'10 cortes sin escuadrado   /   Gris = sobrantes',17,teal)
  lines=['1   Sobre el largo, sacar franjas de 768, 768 y 640 por 1830.',
  '2   De cada franja de 768, sacar un tramo de 764 y otro de 640.',
  '3   De la de 640, sacar 800 para la puerta y 764 para la trasera.',
  '4   Rebajar solo la trasera de 640 a 604. Conservar los 764.',
  'Confirmar que pueden quitar 36 mm en total, incluido el disco.',
  'R = retal largo. Ver el montaje y comprobar las medidas en la hoja 3.']
 else:
  txt(35,564,'5 cortes rectos   /   Conservar los seis bloques',17,teal)
  lines=['1   Medir 860 sobre el lado de 2600. Separar una franja de 860 × 1830.',
  '2   Repetir desde el nuevo canto. Conservar también la tercera franja.',
  '3   En cada franja, medir 910 sobre el lado de 1830 y cortar una vez.',
  '*   Con disco de 4 mm. Los restos quedan como salen, sin recortarlos.',
  'FIN del pedido. No aplicar los cortes de B a estos bloques.',
  'En casa, un panel por bloque. Usar solo las cotas finales de B.']
 for i,l in enumerate(lines):txt(35,593+i*26,l,12.6,ink,i<4)
 box(35,744,520,68,'#FCEDDF')
 txt(47,765,'Confirmar MDF de 18 mm terminado, formato y cantos sanos.',13,red)
 txt(47,785,'Sin tapacantos, perforaciones ni ventana. Puerta rectangular completa.',12,ink,False)
 txt(47,801,'Si hay veta o cambia el formato, revisar la distribución antes de cortar.',12,ink,False)
 c.showPage()
# R14 / M1. Check the mating faces before drawing the assembly.
def bounds(name):
 d=m[name]
 return tuple((d[k.upper()],d[k.upper()]+d[k]) for k in 'xyz')
base,left,top,right,door,back=map(bounds,parts)
assert left[1:]==right[1:]==((0,768),(0,640))
assert base[0]==top[0]==back[0]==(left[0][1],right[0][0])==(18,782)
assert base[1]==top[1]==left[1] and back[1]==(750,768)
assert back[2]==(base[2][1],top[2][0])==(18,622)
assert base[2][0]==0 and top[2][1]==640
assert door==((0,800),(-22,-4),(0,640)) and bounds('Burlete')[1]==(-4,0)
assert (left[0][0],right[0][1])==door[0]
txt(35,38,'CNC   /   R14 / C2          MDF ENCHAPADO   /   18 mm',12,teal)
txt(518,38,'03 / 03',11)
txt(35,78,'Cómo encajan los seis tableros',27)
txt(35,102,'Uniones a tope a 90° sin ranuras. Esquemas sin escala. Medidas en mm.',13,ink,False)
txt(35,126,'Vista desarmada',14,teal)
colors=['#64C7B8','#8AB5ED','#64C7B8','#8AB5ED','#F5B574','#CCD5E1']
def poly(pts,fill):
 path=c.beginPath()
 for i,(x,y) in enumerate(pts):
  (path.lineTo if i else path.moveTo)(x,842-y)
 path.close()
 c.setLineWidth(.65);c.setStrokeColor(HexColor(ink));c.setFillColor(HexColor(fill))
 c.drawPath(path,stroke=1,fill=1)
def panel(i,dx,dy,dz):
 (x,X),(y,Y),(z,Z)=bounds(parts[i])
 def project(a,b,h):
  return (135+.167*(a+dx)+.092*(b+dy),337+.044*(a+dx)-.067*(b+dy)-.162*(h+dz))
 for face in [[(X,y,z),(X,Y,z),(X,Y,Z),(X,y,Z)],
              [(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],
              [(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]]:
  poly([project(*v) for v in face],colors[i])
for args in [(5,0,330,0),(1,-350,0,0),(0,0,0,-230),(3,350,0,0),(2,0,0,300),(4,-85,-650,0)]:
 panel(*args)
for x,y,n in [(252,364,1),(110,246,2),(229,176,1),(363,319,2),(124,350,4),(272,240,3)]:
 c.setFillColor(HexColor(ink));c.circle(x,842-y,10,fill=1,stroke=0)
 txt(x,y+4,str(n),11,'#FFFFFF',True,True)
for j,(ix,title,lines) in enumerate([
 (0,'Base y techo',['Entre los laterales.','764 de ancho','768 de fondo.']),
 (1,'Laterales',['De abajo arriba.','768 de fondo','640 de alto.']),
 (5,'Trasera',['Dentro del marco,','al ras del fondo.','764 × 604.']),
 (4,'Puerta',['Por fuera del frente.','800 de ancho','640 de alto.'])]):
 y=146+j*70
 box(404,y-11,15,15,colors[ix])
 txt(408,y+1,str(j+1),10)
 txt(425,y,title,12)
 for k,line in enumerate(lines):txt(425,y+16+k*14,line,11,ink,False)
txt(35,429,'Se muestran los tableros enteros, antes de abrir la ventana y los pasos de servicio.',11,ink,False)
box(35,444,525,1,'#CCD5E1')
def view(indices,axis,ox,oy):
 for i in indices:
  b=bounds(parts[i]); a,A=b[axis]; z,Z=b[2]
  x=ox+a*.26; X=ox+A*.26; y=oy-Z*.26; Y=oy-z*.26
  poly([(x,y),(X,y),(X,Y),(x,Y)],colors[i])
txt(35,471,'Frente sin puerta',15,teal)
txt(313,471,'Sección lateral por el centro',15,teal)
view([5,0,2,1,3],0,48,668)
view([5,0,2,4],1,337,668)
for x,s in [(152,'800 de ancho'),(435,'768 de fondo')]:
 txt(x,494,s,11,ink,True,True)
txt(152,575,'Trasera',13,ink,True,True)
txt(152,596,'764 × 604',16,ink,True,True)
txt(152,616,'entre los cuatro tableros',10,ink,False,True)
txt(434,554,'Techo',11,teal,True,True)
txt(434,589,'750 libres',15,ink,True,True)
txt(434,630,'Base',11,teal,True,True)
for x,label in [(274,'640 de alto'),(322,'Puerta'),(551,'Trasera')]:
 c.saveState();c.translate(x,842-585);c.rotate(90)
 txt(0,842,label,11,ink,True,True);c.restoreState()
for x,y,s in [(35,690,'Ancho   18 + 764 + 18 = 800'),(35,710,'Alto       18 + 604 + 18 = 640'),(313,690,'Fondo   750 + 18 de trasera = 768'),(313,710,'Cerrado   768 + 4 + 18 = 790')]:
 txt(x,y,s,12)
txt(35,733,'Los 4 mm corresponden al burlete comprimido. El fondo cerrado excluye los herrajes.',11,ink,False)
box(35,749,525,68,'#FCEDDF')
txt(46,769,'Antes del corte definitivo',13,red)
txt(46,788,'En la hoja B, la puerta y la trasera están giradas 90°. Las medidas son las mismas.',11,ink,False)
txt(46,805,'La trasera no tiene juego previsto. Comprobá espesor real, escuadra y tolerancias.',11,ink,False)
c.showPage()
c.save()

# Separate counter copy to prevent the shop from applying both alternatives.
import pypdfium2 as pdfium
source=pdfium.PdfDocument(root/'Cortes_R14.pdf')
order=pdfium.PdfDocument.new()
order.import_pages(source,pages=[0])
order.save(root/'Easy_solo_transporte_R14_C2.pdf')
with pdfium.PdfDocument(root/'Easy_solo_transporte_R14_C2.pdf') as saved:
 assert len(saved)==1
 assert saved[0].render(scale=2).to_pil().tobytes()==source[0].render(scale=2).to_pil().tobytes()

for i,name in enumerate(['transporte','finales','montaje']):
 source[i].render(scale=3).to_pil().save(root/f'Cortes_{name}_R14.png')
