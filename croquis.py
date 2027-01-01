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
 txt(518,38,'02 / 02' if full else '01 / 02',11)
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
  'R = retal largo. Validar tolerancia, escuadra y medidas antes de cortar.']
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
