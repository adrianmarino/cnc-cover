import FreeCAD as App, Part, math
from FreeCAD import Vector

class Pieza:
    def __init__(self, obj, kind, params):
        obj.addProperty('App::PropertyLink','Parametros','Modelo'); obj.Parametros=params
        obj.addProperty('App::PropertyString','Tipo','Modelo'); obj.Tipo=kind
        obj.Proxy=self
    def execute(self,obj):
        p=obj.Parametros
        if not p: return
        def v(n): return float(getattr(p,n).Value)
        w,d,h,t=v('Width'),v('Depth'),v('Height'),v('BoardThickness')
        f,b=v('FrontHeight'),v('BevelRun'); rise=h-f; L=math.hypot(b,rise); m=rise/b; q=math.sqrt(1+m*m)
        A=(0,0); B=(d,0); C=(d,h); D=(b,h); E=(0,f)
        Ao=(-t,-t); Bo=(d+t,-t); Co=(d+t,h+t); Do=((h+t-f-t*q)/m,h+t); Eo=(-t,f-m*t+t*q)
        def prism(points,x,width):
            poly=[Vector(x,y,z) for y,z in points]; poly.append(poly[0]); return Part.Face(Part.makePolygon(poly)).extrude(Vector(width,0,0))
        def local(U,S,N): return Vector(U, S*b/L-N*rise/L, f+S*rise/L+N*b/L)
        def rect(u0,u1,s0,s1,n0,n1):
            pts=[local(u0,s0,n0),local(u1,s0,n0),local(u1,s1,n0),local(u0,s1,n0)]; pts.append(pts[0]); return Part.Face(Part.makePolygon(pts)).extrude(local(0,0,n1-n0)-local(0,0,0))
        ww,wh,ov,gt=v('WindowWidth'),v('WindowHeight'),v('GlassOverlap'),v('GlassThickness'); u0=(w-ww)/2; s0=(L-wh)/2
        trim=v('EndGap') if hasattr(p,'EndGap') else 0
        if hasattr(p,'WindowBottom'):
            offset=(t*b+(f-Eo[1])*rise)/L
            s0=trim+v('WindowBottom')-offset
        def along(pt,delta):
            return (pt[0]+delta*b/L,pt[1]+delta*rise/L)
        k=obj.Tipo
        angle=float(p.OpenDegrees) if hasattr(p,'OpenDegrees') else 0
        if not 0<=angle<=110:
            raise ValueError('Apertura fuera del intervalo de ensayo 0 a 110 grados')
        axis=Vector(0,Do[0],Do[1]+(v('PivotLift') if hasattr(p,'PivotLift') else 0))
        fixed={'Base':[A,B,Bo,Ao],'Trasera':[B,C,Co,Bo],'Techo':[C,D,Do,Co],'FrenteFijo':[E,A,Ao,Eo]}
        rebate=v('Rebate') if hasattr(p,'Rebate') else 0
        gap=v('LidGap') if hasattr(p,'LidGap') else 0
        if not 0 <= rebate < t: raise ValueError('Rebaje fuera del espesor')
        if k=='CostadoIzquierdo': shape=prism([Ao,Bo,Co,Do,Eo],-t,t)
        elif k=='CostadoDerecho': shape=prism([Ao,Bo,Co,Do,Eo],w,t)
        elif k in fixed:
            shape=prism(fixed[k],-rebate,w+2*rebate)
        elif k=='Tapa': shape=prism([along(D,-trim),along(E,trim),along(Eo,trim),along(Do,-trim)],gap,w-2*gap).cut(rect(u0,u0+ww,s0,s0+wh,-1,t+1))
        elif k=='Policarbonato': shape=rect(u0-ov,u0+ww+ov,s0-ov,s0+wh+ov,-gt,0)
        elif k=='Manija':
            s=v('HandleCenterS'); hw=v('HandleWidthRef'); shape=rect((w-hw)/2,(w+hw)/2,s-5,s+5,t,t+15)
        elif k=='Bisagras':
            shape=Part.makeCompound([Part.makeCylinder(4,45,Vector(x,Do[0],Do[1]+(v("PivotLift") if hasattr(p,"PivotLift") else 0)),Vector(1,0,0)) for x in (w*.2,w*.8-45)])
        elif k in ('BastidorCNC','MesaCNC','ZonaMaxima','BarridoMesa'):
            mw,md,mh=v('MachineWidth'),v('MachineDepth'),v('MachineHeight')
            cx,cy=w/2,v('ClearanceFront')+v('SweptDepth')/2
            wx,wy,wz,z=v('WorkX'),v('WorkY'),v('WorkZ'),v('TableZ')
            table=v('SweptDepth')-wy
            def box(dx,dy,dz,x,y,base):
                return Part.makeBox(dx,dy,dz,Vector(cx+x-dx/2,cy+y-dy/2,base))
            if k=='ZonaMaxima': shape=box(wx,wy,wz,0,0,z)
            elif k=='MesaCNC': shape=box(350,table,25,0,0,z-25)
            elif k=='BarridoMesa': shape=box(350,v('SweptDepth'),25,0,0,z-25)
            else:
                # Geometría orientativa. Solo el volumen máximo exterior es nominal.
                parts=[box(440,40,45,0,j*(md/2-20),0) for j in (-1,1)]
                for j in (-1,1):
                    parts.extend([box(40,md-80,45,j*200,0,0),
                                  box(28,md-90,z-70,j*130,0,45),
                                  box(40,95,mh-100,j*240,100,0)])
                parts.extend([box(mw,95,55,0,100,mh-100),
                              box(80,60,145,0,22.5,mh-190),
                              box(300,36,45,0,100,mh-45),
                              Part.makeCylinder(33,mh-220,Vector(cx,cy-41,200)),
                              Part.makeCylinder(13,15,Vector(cx,cy-41,185))])
                shape=Part.makeCompound(parts)
        elif k in ('Marco','Burlete'):
            lip=v('StopWidth'); c=v('SealClosed')
            if k=='Burlete':
                a=v('SealInset'); z=a+v('SealWidth')
                shape=rect(a,w-a,a,L-a,-c,0).cut(rect(z,w-z,z,L-z,-c-1,1))
            else:
                # Prolongar los extremos hasta las caras interiores del frente y techo.
                def ends(n):
                    return (n*rise/b,L-n*b/rise)
                def yz(s,n):
                    pt=local(0,s,n)
                    return (pt.y,pt.z)
                lo,hi=ends(-t); i,j=ends(-c)
                shape=prism([yz(lo,-t),yz(hi,-t),yz(j,-c),yz(i,-c)],0,w)
                shape=shape.cut(rect(lip,w-lip,lip,L-lip,-t-1,1))
        elif k in ('Compases','SoportesMoviles','Cierres','Ganchos'):
            parts=[]
            for side in (-1,1):
                x=w/2+side*(w/2-v('StaySide'))
                if k=='Compases':
                    a=Vector(x,v('StayY'),v('StayZ'))
                    e=local(x,v('StayS'),-20)
                    e=axis+App.Rotation(Vector(1,0,0),-angle).multVec(e-axis)
                    parts.extend(compas(a,e,side,v('StaySide')))
                elif k=='SoportesMoviles':
                    s=v('StayS')
                    parts.extend([rect(x-10,x-6,s-12,s+12,-25,0),rect(x+6,x+10,s-12,s+12,-25,0)])
                else:
                    x=w/2+side*(w/2-v('LatchSide'))
                    if k=='Ganchos':
                        parts.append(rect(x-12,x+12,30,46,t,t+22))
                    else:
                        a=Vector(x,-t-12,f-38)
                        e=local(x,38,t+22)
                        parts.append(Part.makeBox(28,12,50,Vector(x-14,-t-12,f-67)))
                        link=Part.makeCylinder(3,(e-a).Length,a,e-a)
                        if not angle: parts.append(link.cut(rect(x-12,x+12,30,46,t,t+22)).cut(parts[-1]))
            shape=Part.makeCompound(parts)
        elif k=='Huella':
            x=(w-v('MachineWidth'))/2; y=v('ClearanceFront'); dep=v('SweptDepth'); mw=v('MachineWidth')
            pts=[Vector(x,y,0),Vector(x+mw,y,0),Vector(x+mw,y+dep,0),Vector(x,y+dep,0)]; pts.append(pts[0]); shape=Part.makePolygon(pts)
        elif k=='AlturaCNC':
            z=v('MachineHeight'); pts=[Vector(0,0,z),Vector(w,0,z),Vector(w,d,z),Vector(0,d,z),Vector(0,0,z)]; shape=Part.makePolygon(pts)
        else: return
        if rebate and k in ('CostadoIzquierdo','CostadoDerecho'):
            for section in fixed.values():
                shape=shape.cut(prism(section,-rebate,w+2*rebate))
            shape=shape.removeSplitter()
        if angle and k in ('Tapa','Manija','Policarbonato','Ganchos','SoportesMoviles'):
            shape.rotate(axis,Vector(1,0,0),-angle)
            shape=Part.makeCompound([shape])
        obj.Shape=shape
    def onDocumentRestored(self,obj): pass


def compas(a,e,side,width):
    # Reserva para cuerpo telescópico, vástago y pasador de bloqueo.
    axis=e-a
    u=axis/axis.Length
    if axis.Length<355 or axis.Length>690:
        raise ValueError('Longitud fuera de la reserva del compás')
    return [Part.makeCylinder(9,355,a,u).cut(Part.makeCylinder(7,width,a,Vector(side,0,0))),
            Part.makeCylinder(5,axis.Length-355,a+u*355,u),
            Part.makeCylinder(12,14,a+u*325,u).cut(Part.makeCylinder(9,14,a+u*325,u)),
            Part.makeCylinder(7,width,a,Vector(side,0,0))]
