"""Exportar las mallas CAD cerrada y abierta a un visor autónomo."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
sys.path.append('/usr/lib/freecad/lib')
import FreeCAD as App, Part
import cerramiento_parametrico as cp
doc=App.openDocument(str(root/'cerramiento_genmitsu_3030.FCStd'))
for obj in doc.Objects:
    if obj.TypeId=='Part::FeaturePython':
        obj.Proxy=cp.Pieza.__new__(cp.Pieza)
        obj.touch()
colors={'Base':'cbd5df','CostadoIzquierdo':'eff4f8','Trasera':'e2ebf0','FrenteFijo':'e5eaf0',
        'CostadoDerecho':'eff4f8','Techo':'f1f5fa','Tapa':'eff4fa','Marco':'7892a3','Burlete':'116459',
        'BastidorCNC':'41658b','MesaCNC':'9ab4c9','Manija':'293d50','Bisagras':'647180','Ganchos':'ed7d20',
        'Compases':'f39931','Cierres':'e48521','SoportesMoviles':'ba5912','ZonaMaxima':'16dc81',
        'BarridoMesa':'ffa326','Policarbonato':'76c8ed'}
meshes=[]
for angle in (0,110):
    doc.Parametros.set('B47',str(angle));doc.recompute()
    scene={}
    for name,color in colors.items():
        shape=doc.getObject(name).Shape
        vertices,faces=shape.tessellate(0.65)
        scene[name]=[int(color,16),[[round(c,2) for c in v] for v in vertices],faces]
    meshes.append(scene)
import json
out=(root/'visor_plantilla.html').read_text().replace('/*MALLAS*/',json.dumps(meshes,separators=(',',':')))
(root/'Genmitsu_3D.html').write_text(out)
# GitHub Pages publica solo el visor. El archivo de la raíz se puede abrir sin conexión.
site=root/'docs'
site.mkdir(exist_ok=True)
(site/'index.html').write_text(out)
