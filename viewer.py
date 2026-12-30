"""Exportar las mallas CAD cerrada y abierta a un visor autónomo."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as App, Part
from extraction import colors as dust
from machine import colors as machine
cabinet=App.openDocument(str(root/'cabinet_R14.FCStd'))
cabinet.recompute()
colors={'Base':'cbd5df','LateralIzquierdo':'eff4f8','Trasera':'e2ebf0',
        'LateralDerecho':'eff4f8','Techo':'f1f5fa','Puerta':'efede6','Burlete':'116459',
        'PerfilIzq':'788d9e','PerfilDer':'788d9e','LedIzq':'fff0a2','LedDer':'fff0a2',
        **dust,
        **machine,'Visor':'76c8ed'}
for o in cabinet.Objects:
    for prefix,color in [('Soporte','485865'),('Bisagra','344651'),('Manija','203946'),
                         ('Gancho','536473'),('Cierre','ec8429'),('Estribo','aab7c1')]:
        if o.Name.startswith(prefix):
            colors[o.Name]=color
        if o.Name.startswith(('Tornillo','Fijacion','AnclajeManija')):
            colors[o.Name]='293943'
def cad_edges(shape):
    """Segmentos de las aristas reales, sin costuras de superficies cerradas."""
    for edge in shape.Edges:
        if len(shape.ancestorsOfType(edge, Part.Face)) < 2:
            continue
        points = edge.discretize(Deflection=0.08)
        coords = [[round(c, 2) for c in point] for point in points]
        yield from zip(coords, coords[1:])

meshes=[]
for angle in (0,110):
    scene={}
    for name,color in colors.items():
        shape=cabinet.getObject(name).Shape.copy()
        if angle and name.startswith('Estribo'):
            shape.rotate(App.Vector(816,24,0),App.Vector(0,0,1),180)
        elif angle and name.startswith(('Puerta','Visor','Bisagra','Manija','Gancho','FijacionBisagra','FijacionGancho','AnclajeManija')):
            shape.rotate(App.Vector(-6,-28,0),App.Vector(0,0,1),-angle)
        vertices,faces=shape.tessellate(0.65)
        edges=[] if name=='Nervios' else list(cad_edges(shape))
        scene[name]=[int(color,16),[[round(c,2) for c in v] for v in vertices],faces,edges]
    meshes.append(scene)
import json,base64
out=(root/'viewer_template.html').read_text().replace('/*MALLAS*/',json.dumps(meshes,separators=(',',':')))
out=out.replace('/*MACHINE*/',json.dumps(list(machine)))
out=out.replace('/*DUST*/',json.dumps(list(dust)))
def bounds(names):
    bb=Part.makeCompound([cabinet.getObject(n).Shape for n in names]).BoundBox
    return [[bb.XMin,bb.YMin,bb.ZMin],[bb.XMax,bb.YMax,bb.ZMax]]
case=['Base','Techo','LateralIzquierdo','LateralDerecho']
measures={'opening':bounds(['CorteVentana']),'pane':bounds(['Visor']),'closed':bounds(case+['Puerta']),'case':bounds(case),
          'machine':bounds([n for n in machine if n not in ('ZonaMaxima','BarridoMesa')]),
          'sweep':bounds(['BarridoMesa']),'bed':bounds(['MesaCNC']),'shoe':bounds(['Campana','Aro','Brida','Perno','Cepillo','Manguito'])}
floor,ceiling=bounds(['Base']),bounds(['Techo'])
measures['inside']=[[floor[0][0],floor[0][1],floor[1][2]],
                    [floor[1][0],bounds(['Trasera'])[0][1],ceiling[0][2]]]
# Separar los soportes del mando y la reserva del conector del bastidor.
plates=[s.BoundBox for s in cabinet.Plates.Shape.Solids]
motors=[s.BoundBox for s in cabinet.Motors.Shape.Solids]
uprights=sorted((b for b in plates if b.ZLength>300),key=lambda b:b.XMin)
base=sorted((b for b in plates if b.XLength>400),key=lambda b:b.YMin)
rear=max((b for b in motors if b.YLength>40),key=lambda b:b.YMax)
assert len(base)==len(uprights)==2 and rear.YLength==60
measures['baseWidth']=base[0].XLength
measures['sidePoints']=[
    [uprights[0].XMin, uprights[0].Center.y, base[0].Center.z],
    [uprights[1].XMax, uprights[1].Center.y, base[0].Center.z],
    [base[1].XMin+60,base[1].YMax,base[1].Center.z],
    [rear.Center.x,rear.YMax,rear.Center.z]]
out=out.replace('/*MEASURES*/',json.dumps(measures))
pdf=base64.b64encode((root/'cabinet_drawings_R14.pdf').read_bytes()).decode()
out=out.replace('PDF_DATA',pdf)
(root/'Genmitsu_3D.html').write_text(out)
# GitHub Pages publica solo el visor. El archivo de la raíz se puede abrir sin conexión.
site=root/'docs'
site.mkdir(exist_ok=True)
(site/'index.html').write_text(out)
