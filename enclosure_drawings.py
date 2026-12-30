"""Ejecutar con python enclosure_drawings.py (FreeCAD y ReportLab). Coordenadas de papel en mm."""
import sys
from pathlib import Path
from math import atan2, degrees, hypot
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor

root = Path(__file__).resolve().parent
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as App
import Part
import parametric_enclosure as cp

doc = App.openDocument(str(root/'genmitsu_3030_enclosure.FCStd'))
for obj in doc.Objects:
    if obj.TypeId == 'Part::FeaturePython':
        obj.Proxy = cp.Pieza.__new__(cp.Pieza)
        obj.touch()
doc.recompute()
p = doc.Parametros
def val(name):
    return getattr(p,name).Value

W,D,H,t,r,g = map(val,'ExteriorWidth ExteriorDepth ExteriorHeight BoardThickness Rebate LidGap'.split())
w,d,h = map(val,'Width Depth Height'.split())
fixed = ['Base','Trasera','Techo','FrenteFijo']
pieces = ['CostadoIzquierdo','CostadoDerecho',*fixed,'Tapa','Policarbonato']
for name in pieces:
    shape = doc.getObject(name).Shape
    assert shape.isValid() and len(shape.Solids)==1, name
    for other in pieces[:pieces.index(name)]:
        assert shape.common(doc.getObject(other).Shape).Volume < 1e-5, (name,other)

def section(name):
    shape = doc.getObject(name).Shape
    face = next(f for f in shape.Faces if f.BoundBox.XMax < shape.BoundBox.XMin+1e-5)
    return [(v.Y+t,v.Z+t) for v in face.OuterWire.OrderedVertexes]

profile = {k:section(k) for k in fixed+['Tapa']}
run = D-doc.Techo.Shape.BoundBox.YLength
front = doc.FrenteFijo.Shape.BoundBox.ZLength
rise = H-front
L = hypot(run,rise)
lw = doc.Tapa.Shape.BoundBox.XLength
fw = doc.Base.Shape.BoundBox.XLength
ww,wh,ov,gt = map(val,'WindowWidth WindowHeight GlassOverlap GlassThickness'.split())
inner = val('SlopeLength')
trim=val("EndGap")
cut=L-2*trim
bottom=val("WindowBottom")+trim-t*(L-rise)/run
offset = (t*run+(val('FrontHeight')+t-front)*rise)/L
s = bottom+offset
# Comparar las cotas repetidas en las hojas con las aristas del modelo guardado.
def check(actual,expected):
    assert abs(actual-expected)<1e-5, (actual,expected)

for name,a,b in zip(pieces[:6],[D,D,fw,fw,fw,fw],[H,H,D,H,D-run,front]):
    box=doc.getObject(name).Shape.BoundBox
    check(box.YLength if name.startswith('Costado') else box.XLength,a)
    check(box.YLength if name in ('Base','Techo') else box.ZLength,b)
check(fw,w+2*r)
check(lw,w-2*g)
check(lw+2*(g+t),W)
check(doc.Policarbonato.Shape.Volume,(ww+2*ov)*(wh+2*ov)*gt)
opening=[v for v in doc.Tapa.Shape.Vertexes if g+1e-5<v.X<w-g-1e-5]
check(len(opening),8)
for v in opening:
    check(abs(v.X-w/2),ww/2)
    check(abs((v.Y*run+(v.Z-val('FrontHeight'))*rise)/L-bottom-wh/2),wh/2)
handle_pts=[(v.X+t,v.Y+t,v.Z+t) for v in doc.Manija.Shape.Vertexes]
outline = [(0,0),(D,0),(D,H),(run,H),(0,front)]
ink,blue,shade,glass = '#142D40','#006C76','#E1EAEE','#BEE5E4'
pdf = Canvas(str(root/'enclosure_drawings_A3.pdf'),pagesize=(420*mm,297*mm))
pdf.setTitle('Cerramiento Genmitsu 3030 | Planos técnicos R04')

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
    text(371,23,f'0{n} / 06',6,True)
    text(371,14,'REV. 04',3.4,True,blue)

def heading(x,y,title):
    text(x,y,title,4,True,blue)

def draw_section(x,y,scale):
    for i,k in enumerate(fixed):
        poly([(x+a/scale,y+b/scale) for a,b in profile[k]],shade if i%2==0 else '#F8F9FA',.32)

    def pt(a,b):
        return (x+(a*run+b*rise)/L/scale,y+(front+(a*rise-b*run)/L)/scale)
    poly([pt(trim,0),pt(s,0),pt(s,t),pt(offset+trim,t)],shade,.27)
    poly([pt(s+wh,0),pt(L-trim,0),pt(offset+inner-trim,t),pt(s+wh,t)],shade,.27)
    poly([pt(a,b) for a,b in [(s-ov,t),(s+wh+ov,t),(s+wh+ov,t+gt),(s-ov,t+gt)]],glass,.16)

assert p.OpenDegrees==0,'Guardar la posición cerrada para generar planos'
orange='#C8701E'
green='#8EE4AE'
def projected_part(obj,project,color):
    for part in obj.Shape.Solids:
        pts=[project(v.Point) for v in part.Vertexes]
        for e in part.Edges:
            if e.Length>1:
                pts.extend(project(q) for q in e.discretize(Number=12))
        poly(projected_hull(pts),color,.16)

sheet(1,'Conjunto y dimensiones generales','1:10')
heading(40,274,'01    PLANTA')
heading(40,138,'02    ALZADO FRONTAL')
heading(174,138,'03    PERFIL EN SECCIÓN CENTRAL')
heading(174,274,'04    AXONOMETRÍA   /   SIN ESCALA')
for y,depth in [(57,H),(168,D)]:
    rect(40,y,W/10,depth/10)
    for x in [40+t/10,40+(W-t)/10]:
        line(x,y,x,y+depth/10)
    horizontal(40,y,W,-10,10)
    vertical(40,y,depth,11,10)
    def projected(a):
        return (a*run/L if depth==D else front+a*rise/L)/10
    for a in [0,L]:
        line(40+t/10,y+projected(a),40+(W-t)/10,y+projected(a))
    rect(40+(W-ww)/20,y+projected(s),ww/10,projected(s+wh)-projected(s),glass)
    for a in [t+g,W-t-g]:
        line(40+a/10,y+projected(0),40+a/10,y+projected(L),ink,.13)
    hx=[a for a,b,c in handle_pts]
    hy=[b if depth==D else c for a,b,c in handle_pts]
    rect(40+min(hx)/10,y+min(hy)/10,(max(hx)-min(hx))/10,(max(hy)-min(hy))/10,ink,.15)
draw_section(174,57,10)
horizontal(174,57,D,-10,10)
vertical(174+D/10,57,H,-17,10)
horizontal(174+t/10,57+t/10,d,6,10)
vertical(174+(D-t)/10,57+t/10,h,-8,10)
def iso(x,y,z):
    return (159+.069*(x+y),189+.040*(y-x)+.080*z)
# Vista desde el frente y la derecha.
def face(a,b,fill):
    poly([iso(x,y,z) for x,(y,z) in [(0,a),(W,a),(W,b),(0,b)]],fill)
face(outline[2],outline[3],shade)
face(outline[3],outline[4],'#F4F8FA')
face(outline[4],outline[0],shade)
poly([iso(W,y,z) for y,z in outline],'#CDDAE0')
def on_lid(x,a):
    return iso(x,a*run/L,front+a*rise/L)
poly([on_lid((W+i*ww)/2,s+j*wh) for i,j in [(-1,0),(1,0),(1,1),(-1,1)]],glass)
for x in [t,W-t]:
    for a,b in zip(outline[2:],outline[3:]+[outline[0]]):
        line(*iso(x,*a),*iso(x,*b))
for x in [t+g,W-t-g]:
    line(*on_lid(x,0),*on_lid(x,L),ink,.13)
def projected_hull(points):
    def chain(ordered):
        result=[]
        for x,y in ordered:
            while len(result)>1:
                a,b=result[-2]
                u,v=result[-1]
                if (u-a)*(y-b)>(v-b)*(x-a): break
                result.pop()
            result.append((x,y))
        return result[:-1]
    pts=sorted(set(points))
    return chain(pts)+chain(reversed(pts))

poly(projected_hull([iso(*v) for v in handle_pts]),ink,.18)
poly(projected_hull([(174+b/10,57+c/10) for a,b,c in handle_pts]),ink,.18)
for obj in [doc.Ganchos,doc.Cierres]:
    projected_part(obj,lambda v:iso(v.x+t,v.y+t,v.z+t),orange)
    projected_part(obj,lambda v:(40+(v.x+t)/10,57+(v.z+t)/10),orange)
    # Desde arriba solo sobresale la parte exterior del cierre.
    projected_part(obj,lambda v:(40+(v.x+t)/10,168+(v.y+t)/10),orange)
heading(290,274,'05    CORTE DE PANELES Y VISOR')
rows=[('Elemento','Cant.','Cara exterior'),('Costados','2',(D,H)),('Base','1',(fw,D)),('Trasera','1',(fw,H)),('Techo','1',(fw,D-run)),('Frente fijo','1',(fw,front)),('Tapa','1',(lw,cut)),('Policarbonato','1',(ww+2*ov,wh+2*ov))]
for i,(name,num,dims) in enumerate(rows):
    y=259-i*13
    line(290,y-4,401,y-4,blue,.15)
    for x,v in zip([290,340,363],[name,num,dims if i==0 else ' × '.join(map(fmt,dims))]):
        text(x,y,v,3.5,i==0)
heading(290,138,'06    COTAS DE REFERENCIA')
for i,(name,values) in enumerate([('Exterior sin herrajes',(W,D,H)),('Interior máximo',(w,d,h)),('Envolvente Y provisional',(val('SweptDepth'),)),('Margen frontal y posterior',(val('ClearanceFront'),val('ClearanceBack')))]):
    text(290,124-i*12,name)
    text(353,124-i*12,(' / ' if i==3 else ' × ').join(map(fmt,values)),3.5,True)
text(290,66,'Cotas de tablero medidas en la cara larga.')
text(290,58,'CNC y herrajes en hojas 05 y 06.')
text(290,50,'Comprobar interferencias bajo la tapa inclinada.')
pdf.showPage()

sheet(2,'Costados y tapa móvil','1:5')
heading(29,273,'01    COSTADO   /   CARA INTERIOR   /   2 PIEZAS EN ESPEJO')
heading(238,273,'02    TAPA   /   VISTA NORMAL A LA CARA EXTERIOR')
x,y=32,111
poly([(x+a/5,y+b/5) for a,b in outline])
for k in fixed:
    poly([(x+a/5,y+b/5) for a,b in profile[k]],glass,.25)
horizontal(x,y,D,-11,5)
vertical(x+D/5,y,H,-10,5)
vertical(x,y,front,10,5)
horizontal(x,y+H/5,run,12,5)
horizontal(x+run/5,y+H/5,D-run,12,5)
line(x,y+front/5,x,y+H/5,blue,.17,True)
vertical(x,y+front/5,rise,10,5)
dim(x,y+front/5,x+run/5,y+H/5,-10,L)
text(102,175,'Rebajes interiores',4,True,blue)
text(102,166,'Profundidad de '+fmt(r)+' mm')
text(102,157,'Ancho de '+fmt(t)+' mm')
x,y=238,115
rect(x,y,lw/5,cut/5)
a,b=x+(lw-ww)/10,y+(s-trim)/5
rect(a,b,ww/5,wh/5,glass)
for i,j,I,J in [(a-ov/5,b-ov/5,a+(ww+ov)/5,b+(wh+ov)/5)]:
    for u in [i,I]: line(u,j,u,J,ink,.22,True)
    for v in [j,J]: line(i,v,I,v,ink,.22,True)
horizontal(x,y,lw,-11,5)
vertical(x+lw/5,y,cut,-10,5)
horizontal(a,b+wh/5,ww,15,5)
vertical(a+ww/5,b,wh,-13,5)
horizontal(x,b,(lw-ww)/2,12,5)
vertical(a,y,s-trim,10,5)
vertical(a,b+wh/5,cut-wh-s+trim,10,5)
text(a+ww/10,b+wh/10,'ABERTURA PASANTE',4,True,ink,True)
text(x+lw/10,y+cut/5+7,'BORDE SUPERIOR   /   BISAGRAS',3.2,True,ink,True)
heading(29,82,'03    PERFIL Y MECANIZADO')
heading(238,82,'04    VENTANA Y POLICARBONATO')
for i,desc in enumerate([
    'Tomar como origen la esquina inferior del frente, a la izquierda.',
    'Pendiente de '+fmt(round(degrees(atan2(rise,run)),2))+'° respecto de la horizontal. Dejar libre la arista inclinada.',
    'Las franjas coloreadas alojan los cuatro paneles fijos.',
    'Ver la sección del rebaje y los ingletes en la hoja 03.']):
    text(29,72-i*8,desc)
for i,desc in enumerate([
    'Centrar en ancho. Medir desde el extremo exterior inferior.',
    'Márgenes interiores inferior y superior de '+fmt(bottom-trim)+' y '+fmt(inner-bottom-wh-trim)+' mm.',
    'Contorno discontinuo del policarbonato interior de '+fmt(gt)+' mm.',
    'Solape de '+fmt(ov)+' mm por borde. Holgura lateral de tapa de '+fmt(g)+' mm por lado.']):
    text(238,72-i*8,desc)
pdf.showPage()

sheet(3,'Secciones de tableros y uniones','Varias')
heading(24,273,'01    CORTES LONGITUDINALES   /   MDF DE '+fmt(t)+' mm   /   1:5')
for i,(k,name) in enumerate(zip(fixed+['Tapa'],['BASE','TRASERA','TECHO','FRENTE FIJO','TAPA'])):
    y=240-i*43
    pts=profile[k]
    if k=='Base': uv=[(u,v) for u,v in pts]
    if k=='Trasera': uv=[(v,D-u) for u,v in pts]
    if k=='Techo': uv=[(u-run,H-v) for u,v in pts]
    if k=='FrenteFijo': uv=[(v,u) for u,v in pts]
    if k=='Tapa': uv=[((u*run+(v-front)*rise)/L,(u*rise-(v-front)*run)/L) for u,v in pts]
    if k=="Tapa": uv=[(u-trim,v) for u,v in uv]
    outer=sorted(a for a,b in uv if abs(b)<.001)
    inside=sorted(a for a,b in uv if abs(b-t)<.001)
    assert len(outer)==len(inside)==2
    text(24,y+2,name,3.6,True)
    text(24,y-5,'Ancho '+fmt(lw if k=='Tapa' else fw))
    poly([(62+a/5,y+b/5) for a,b in uv],shade,.3)
    horizontal(62,y,outer[1]-outer[0],-10,5)
    horizontal(62+inside[0]/5,y+t/5,inside[1]-inside[0],9,5)
heading(248,273,'02    COSTADO Y BASE   /   SECCIÓN FRONTAL   /   1:1')
x,y=278,185
poly([(x,y),(x+t-r,y),(x+t-r,y+t),(x+t,y+t),(x+t,y+60),(x,y+60)],shade)
rect(x+t-r,y,74,t,glass)
horizontal(x,y+60,t,10,1)
horizontal(x,y,t-r,-10,1)
vertical(x+t-r+74,y,t,-10,1)
line(x+t-r/2,y+t,x+38,y+43,blue)
line(x+38,y+43,x+86,y+43,blue)
text(x+39,y+46,'Rebaje de '+fmt(r)+' mm',3.6,True,blue)
text(x+38,y+7,'BASE',3.8,True)
text(248,159,'Repetir el rebaje en ambos costados para cada panel fijo.')
heading(248,139,'03    INGLETES   /   DESVÍO RESPECTO DE LA ESCUADRA')
angle=degrees(atan2(rise,run))
for i,(name,angle_i) in enumerate([('Base con frente y trasera',45),('Trasera con techo',45),('Frente con tapa',(90-angle)/2),('Tapa con techo',angle/2)]):
    text(248,124-i*12,name)
    text(374,124-i*12,fmt(round(angle_i,2))+'°',3.6,True,blue)
    line(248,120-i*12,395,120-i*12,blue,.15)
text(248,68,'En cada sección, la cara exterior se representa abajo.')
text(248,59,'La tapa se muestra por el larguero lateral, desde el frente.')
text(248,50,'Juego de 2,5 mm por extremo, medido a lo largo de la tapa.')
pdf.showPage()
sheet(4,'Apertura y espacio de servicio','1:10')
heading(22,270,'01    GIRO DE REFERENCIA   /   PERFIL DERECHO')
heading(231,270,'02    CONDICIONES DE MONTAJE')
x,y=83,94
poly([(x+a/10,y+b/10) for a,b in outline],shade)
pivot=App.Vector(0,run-t,H-t+val('PivotLift'))
def side(v):
    return (x+(v.y+t)/10,y+(v.z+t)/10)
def rotate_at(pts,angle):
    rotation=App.Rotation(App.Vector(1,0,0),-angle)
    return [side(pivot+rotation.multVec(v-pivot)) for v in pts]
corners=[App.Vector(0,a-t,b-t) for a,b in profile['Tapa']]
sweep=[rotate_at(corners,a) for a in range(111)]
left=min(u for pose in sweep for u,v in pose)
top=max(v for pose in sweep for u,v in pose)
for i in range(0,110,2):
    line(*min(sweep[i]),*min(sweep[i+1]),blue,.2)
for angle in [0,30,60,90,110]:
    poly(sweep[angle],glass if angle in (0,110) else '#FFFFFF',.28)
    if angle:
        u,v=min(sweep[angle])
        text(u-20,v,fmt(angle)+'°',3.3,True,blue)
u,v=side(pivot)
rect(u-.45,v-.45,.9,.9,ink,.1)
line(u,v,u+25,v+29,blue)
text(u+26,v+29,'Eje teórico',3.5,True,blue)
dim(left,y,x,y,-14,round((x-left)*10))
line(left,y,left,y+63,blue,.18,True)
dim(x+D/10,y,x+D/10,top,-16,round((top-y)*10))
line(max(sweep[-1],key=lambda pair:pair[1])[0],top,x+D/10,top,blue,.18,True)
a=App.Vector(val('StaySide'),val('StayY'),val('StayZ'))
b0=App.Vector(a.x,(val('StayS')*run+20*rise)/L,val('FrontHeight')+(val('StayS')*rise-20*run)/L)
for angle in (0,110):
    base=side(a)
    end=rotate_at([b0],angle)[0]
    line(*base,*end,orange,.7,angle==0)
    for u,vv in (base,end):
        rect(u-.7,vv-.7,1.4,1.4,orange,.1)
text(22,68,'Compás lateral en naranja. Línea discontinua en posición cerrada.',3.3,True,orange)
text(22,59,'Ocupación aproximada de la madera en mm. Ángulo desde la posición cerrada.')
text(22,50,'Barrido de la tapa sin herrajes. Dejar margen adicional para la instalación.')
for i,(title,notes) in enumerate([
    ('Eje y juntas', ['Eje a 280 mm del frente exterior y 6 mm sobre el techo.',
                       'Juego lateral de 2 mm y longitudinal de 2,5 mm por extremo.',
                       'Ajustar topes y sellos con una muestra del herraje real.']),
    ('Apertura y retención', ['110° es una posición de ensayo. Verificar alcance y altura libre.',
                               'Exigir bloqueo mecánico y descenso controlado.',
                               'Masa estimada de madera y visor de 5 kg, sin accesorios.']),
    ('Acceso a la máquina', ['Comprobar los extremos de Y con pieza, cables y aspiración.',
                             'Prever mando y parada accesibles con la tapa cerrada.',
                             'Comprobar el cambio de herramienta y la retirada de la mesa.']),
    ('Límites de esta revisión', ['Sin taladros ni especificación definitiva de herrajes.',
                                  'Validar extracción, temperatura y resistencia del conjunto.',
                                  'No usar este plano como autorización de fabricación.'])]):
    yy=248-i*51
    text(231,yy,title,4,True)
    for j,note in enumerate(notes):
        text(231,yy-10-j*8,note)
pdf.showPage()
sheet(5,'Ultra | zona máxima y espacios libres','1:5')
heading(31,272,'01    PLANTA INTERIOR   /   FRENTE ABAJO')
heading(232,272,'02    PERFIL DERECHO   /   FRENTE A LA IZQUIERDA')
work=doc.ZonaMaxima.Shape.BoundBox
machine=doc.BastidorCNC.Shape.BoundBox
table=doc.MesaCNC.Shape.BoundBox
travel=doc.BarridoMesa.Shape.BoundBox
x,y=33,93
rect(x-t/5,y-t/5,W/5,D/5,shade)
rect(x,y,w/5,d/5,'#FFFFFF')
def plan(v): return (x+v.x/5,y+v.y/5)
def profile_pt(v): return (235+v.y/5,112+v.z/5)
def plan_box(bb,fill):
    rect(x+bb.XMin/5,y+bb.YMin/5,bb.XLength/5,bb.YLength/5,fill,.24)
for obj in [doc.BastidorCNC,doc.MesaCNC]:
    projected_part(obj,plan,'#B3C6D0')
    projected_part(obj,profile_pt,'#B3C6D0')
plan_box(work,green)
for i,j in [(travel.XMin,travel.YMin),(travel.XMax,travel.YMax)]:
    line(x+i/5,y+travel.YMin/5,x+i/5,y+travel.YMax/5,orange,.52,True)
    line(x+travel.XMin/5,y+j/5,x+travel.XMax/5,y+j/5,orange,.52,True)
for obj in (doc.Compases,doc.SoportesMoviles):
    projected_part(obj,plan,'#F5CB8C')
    projected_part(obj,profile_pt,'#F5CB8C')
wx,wy,wz=work.XLength,work.YLength,work.ZLength
cx,cy=x+work.Center.x/5,y+work.Center.y/5
text(cx,cy+5,'ZONA DE TRABAJO',3.6,True,ink,True)
text(cx,cy-3,fmt(wx)+' × '+fmt(wy),4,True,ink,True)
text(cx,cy-11,'Z máx. '+fmt(wz),3.4,True,ink,True)
horizontal(x,y,machine.XMin,-13,5)
horizontal(x+machine.XMin/5,y,machine.XLength,-13,5)
horizontal(x+machine.XMax/5,y,w-machine.XMax,-13,5)
vertical(x,y,d,13,5)
horizontal(x,y+d/5,w,10,5)
draw_section(235-t/5,112-t/5,5)
rect(235+work.YMin/5,112+work.ZMin/5,wy/5,wz/5,green,.25)
vertical(235+d/5,112,machine.ZLength,-11,5)
vertical(235+d/5,112+machine.ZLength/5,h-machine.ZLength,-11,5)
for start,length in [(0,travel.YMin),(travel.YMin,travel.YLength),(travel.YMax,d-travel.YMax)]:
    horizontal(235+start/5,112,length,-13,5)
for j in [travel.YMin,travel.YMax]:
    u=235+j/5
    line(u,112,u,112+travel.ZMax/5,orange,.38,True)
line(235+travel.YMin/5,112+travel.ZMax/5,235+travel.YMax/5,112+travel.ZMax/5,orange,.38,True)
text(235,251,'Verde   /   Campo XYZ nominal sobre la mesa en posición media.',3.4,True,blue)
text(235,243,'Naranja   /   Compases y barrido supuesto de mesa en línea discontinua.',3.3,True,orange)
heading(31,64,'03    LECTURA DE LAS COTAS')
text(31,55,'Máquina nominal de 555 × 533 × 421 mm. Perfil, centrado, mesa y altura de apoyo de 100 mm aproximados. Comprobar con la unidad real.')
text(31,47,'Los 625 mm de barrido son provisionales. El campo XYZ está referido a la mesa. Mordazas, pieza y herramienta pueden reducir el espacio útil.')
pdf.showPage()

sheet(6,'Retención, cierre y sellado perimetral','Varias')
heading(26,271,'01    MARCO FIJO   /   VISTA NORMAL   /   1:5')
heading(226,271,'02    SECCIÓN LATERAL DE JUNTA   /   2:1')
x,y=31,121
lip=val('StopWidth')
ins=val('SealInset')
bw=val('SealWidth')
c=val('SealClosed')
def inset(a,color):
    rect(x+a/5,y+a/5,(w-2*a)/5,(inner-2*a)/5,color,.24)
inset(0,shade)
inset(ins,blue)
inset(ins+bw,shade)
inset(lip,'#FFFFFF')
horizontal(x,y+inner/5,w,10,5)
vertical(x,y,inner,10,5)
for xx in [val('LatchSide'),w-val('LatchSide')]:
    rect(x+xx/5-2.4,y+6,4.8,3.2,orange,.15)
for xx in [a.x,w-a.x]:
    rect(x+xx/5-2,y+val('StayS')/5-2,4,4,orange,.15)
text(x+w/10,188,'HUECO DEL MARCO SIN HERRAJES',4,True,ink,True)
text(x+w/10,178,fmt(w-2*lip)+' × '+fmt(inner-2*lip),4.2,True,blue,True)
text(x+w/10,165,'Trazo verde   /   Junta continua',3.4,True,blue,True)
text(x+w/10,157,'Arriba   /   Apoyos móviles de los compases',3.3,False,ink,True)
text(x+w/10,149,'Abajo   /   Ganchos de los cierres',3.3,False,ink,True)
x,y=272,207
rect(x-2*t,y-2*t,2*t,4*t,shade)
rect(x+2*g,y,112,2*t,shade)
rect(x,y-2*t,2*lip,2*(t-c),'#B1C3CD')
rect(x+2*ins,y-2*c,2*bw,2*c,blue)
text(x+49,y+16,'TAPA',4,True)
text(x+5,y-26,'MARCO',3.5,True)
horizontal(x,y-2*t,lip,-9,.5)
horizontal(x+2*ins,y,bw,9,.5)
line(x+2*ins+bw,y-c,x+62,y-c,blue)
text(x+63,y-c-1,'Junta de '+fmt(c)+' mm cerrada',3.1,True,blue)
text(230,147,'Juego lateral de '+fmt(g)+' mm. Inicio de junta a '+fmt(ins)+' mm del costado interior.')
text(230,138,'Marco de '+fmt(lip)+' mm de ancho. Sellar su unión con la carcasa y las esquinas.')
heading(26,105,'03    DOS COMPASES CON BLOQUEO POSITIVO')
heading(226,105,'04    DOS CIERRES DE TRACCIÓN REGULABLES')
for i,txt in enumerate([
    'Centros a 54 mm de cada costado interior. Anclaje fijo a Y = 530 y Z = 200.',
    'Origen en la esquina interior delantera inferior. Ver el giro en la hoja 04.',
    'Centro móvil a 420 mm sobre la pendiente desde el vértice interior',
    'frontal teórico y 20 mm hacia dentro, normal a la tapa.',
    'Entre centros de 404 a 675 mm aprox. Bloqueo previsto a 110°.',
    'Validar fuerza, retención y liberación conjunta antes de elegir el herraje.']):
    text(26,94-8*i,txt,3.25)
for i,txt in enumerate([
    'Ubicar ambos cierres a 85 mm de los costados interiores.',
    'Gancho en la tapa y palanca en el frente fijo. Ajustar la precarga por igual.',
    'Junta propuesta de 12 mm de ancho. Seleccionar el perfil según su curva',
    'de compresión y probar contacto uniforme, incluido el borde superior.',
    'Sellar el visor y los pasos de servicio. Verificar ventilación y extracción.',
    'Herrajes esquemáticos. No trasladar a perforaciones definitivas.']):
    text(226,94-8*i,txt,3.25)
pdf.showPage()
pdf.save()
