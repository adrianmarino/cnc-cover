> **Archivo histórico de la revisión 01.** Para las dimensiones y entregables vigentes, consultar [README.md](README.md).

# Instrucciones para Codex — cerramiento CNC Genmitsu 3030 PROVer Ultra

**Revisión 01 · 23/12/2026 · unidades: mm**

Adjuntar el PDF `plano_cerramiento_genmitsu_A3.pdf` como referencia. La tarea es construir un **modelo CAD paramétrico en FreeCAD**, no reproducir una imagen o generar una sola malla. La geometría definida en este documento prevalece sobre ilustraciones previas. El PDF contiene dos láminas A3 vectoriales.

## 1. Objetivo y restricciones

- Cerramiento de MDF melaminado blanco; espesor de diseño 18 mm (supuesto a confirmar con el proveedor).
- Dimensiones interiores nominales: **760 × 765 × 600 mm** (X × Y × Z).
- Profundidad Y provisional: 765 mm = 70 + 625 + 70. Los 625 mm de envolvente dinámica son una hipótesis del diseño, no una medida de fábrica.
- Ancho de referencia CNC 555 mm; centrada en X deja 102,5 mm por lado. Altura nominal 421 mm, con margen de 179 mm bajo techo horizontal. Profundidad nominal de referencia 533 mm, distinta de la envolvente dinámica.
- El frente tiene un zócalo fijo de 100 mm de altura interior. Arriba, una **única placa inclinada de madera** con una abertura rectangular; proyección horizontal del bisel de 250 mm. Techo posterior horizontal.
- La tapa completa abre por sus bisagras superiores. **La manija debe estar en la tapa móvil, centrada debajo de la ventana; nunca en el frente fijo.**
- Abertura visible centrada de 400 mm de ancho × 300 mm de altura medida sobre el plano inclinado. Policarbonato de alto impacto (material a confirmar) de 5 mm, de 440 × 340 mm, montado por el interior con solapamiento nominal de 20 mm por cada borde.
- El modelo nominal representa los paneles cerrados, con uniones a inglete idealizadas en la sección YZ. Es una decisión de modelado, no una especificación de carpintería definitiva. No suponer perfiles de aluminio externos.
- No presentar este diseño como un cerramiento de seguridad certificado ni como un plano liberado para corte.

## 2. Parámetros editables

Crear una hoja de cálculo o un objeto de parámetros con estos alias. Las cotas derivadas deberán recalcularse al modificar los parámetros principales.

| Alias | Valor inicial | Descripción |
|---|---:|---|
| Width | 760 mm | ancho interior |
| MachineWidth | 555 mm | ancho nominal de referencia |
| MachineDepth | 533 mm | profundidad nominal de referencia |
| MachineHeight | 421 mm | altura nominal de referencia |
| SweptDepth | 625 mm | envolvente dinámica supuesta |
| ClearanceFront | 70 mm | margen frontal nominal |
| ClearanceBack | 70 mm | margen trasero nominal |
| Depth | 765 mm | SweptDepth + ClearanceFront + ClearanceBack |
| Height | 600 mm | altura interior |
| FrontHeight | 100 mm | frente fijo interior |
| BevelRun | 250 mm | proyección horizontal de bisel |
| BoardThickness | 18 mm | espesor de MDF supuesto |
| WindowWidth | 400 mm | abertura X sobre tapa |
| WindowHeight | 300 mm | abertura medida a lo largo de la pendiente |
| GlassThickness | 5 mm | espesor policarbonato |
| GlassOverlap | 20 mm | solapamiento por borde |
| HandleCenterS | 65 mm | posición ilustrativa, ajustable, sin perforaciones |
| HandleWidthRef | 120 mm | ancho ilustrativo de manija, no herraje seleccionado |

Expresiones:
- Depth = SweptDepth + ClearanceFront + ClearanceBack.
- SideClearance = (Width - MachineWidth) / 2 = 102,5.
- TopClearanceNominal = Height - MachineHeight = 179.
- RoofInnerDepth = Depth - BevelRun = 515.
- Rise = Height - FrontHeight = 500.
- SlopeLength = sqrt(BevelRun² + Rise²) = 559,016994.
- SlopeAngle = atan(Rise / BevelRun) = 63,434949° desde la horizontal.
- ExteriorWidth = Width + 2 × BoardThickness = 796.
- ExteriorDepth = Depth + 2 × BoardThickness = 801.
- ExteriorHeight = Height + 2 × BoardThickness = 636.

## 3. Convención de coordenadas y perfil exacto

Origen global (0,0,0): esquina inferior izquierda del espacio interior, en la cara superior de la base, junto al frente.
- X positivo a la derecha (mirando de frente).
- Y positivo hacia atrás.
- Z positivo hacia arriba.

En una sección YZ, definir los cinco vértices interiores en orden antihorario:
```
A = (0, 0)
B = (Depth, 0)
C = (Depth, Height)
D = (BevelRun, Height)
E = (0, FrontHeight)
```
El punto D es el borde superior interior de la tapa, E el inferior interior. La parte inclinada satisface Z = FrontHeight + m*Y, donde m = (Height-FrontHeight)/BevelRun. El interior de la caja queda por debajo de esa recta.

Sea t = BoardThickness y q = sqrt(1 + m*m). Los vértices exteriores se obtienen desplazando cada cara hacia afuera una distancia NORMAL de t y calculando las intersecciones. No desplazar la cara inclinada 18 mm solo en Y o solo en Z.

```
Ao = (-t, -t)
Bo = (Depth+t, -t)
Co = (Depth+t, Height+t)
Do = ((Height+t-FrontHeight-t*q)/m, Height+t)
Eo = (-t, FrontHeight-m*t+t*q)
```

Valores iniciales (Y,Z) para verificar:
```
A = (0,0)          Ao = (-18,-18)
B = (765,0)        Bo = (783,-18)
C = (765,600)      Co = (783,618)
D = (250,600)      Do = (238.875388,618)
E = (0,100)        Eo = (-18,104.249224)
```
Los valores mostrados en el PDF están redondeados; el modelo debe calcular con precisión completa.

## 4. Construcción de sólidos independientes

Organizar bajo un App::Part o grupo de conjunto, con objetos nombrados claramente. Usar sólidos BRep válidos (Part o PartDesign); evitar importación STL como geometría de trabajo.

### Costados

Dos piezas idénticas: polígono cerrado exterior Ao-Bo-Co-Do-Eo en YZ, extruido en X un espesor t.
- Izquierdo: X = -t a 0.
- Derecho: X = Width a Width+t.

### Paneles entre costados

Cada cara es un prisma independiente de ancho Width, extruido en X desde X=0 hasta X=Width. Para cada par de vértices interiores P,Q y exteriores Po,Qo, generar un cuadrilátero YZ cerrado (P,Q,Qo,Po) y extruir:

| Objeto | Cuadrilátero de sección |
|---|---|
| Base | A, B, Bo, Ao |
| Trasera | B, C, Co, Bo |
| Techo | C, D, Do, Co |
| Tapa (antes de corte) | D, E, Eo, Do |
| Frente fijo | E, A, Ao, Eo |

Cada cuadrilátero es nominalmente continuo con sus vecinos, sin penetración volumétrica. Respetar el espesor normal de las caras. Las cinco piezas mantienen el ancho de 760 mm entre costados.

## 5. Abertura de ventana y policarbonato

Definir coordenadas locales de la tapa:
- U = X, ancho.
- S = distancia a lo largo de E→D.
- N = coordenada normal; positiva hacia el exterior.

```
L = SlopeLength
u = (0, BevelRun/L, Rise/L)       # dirección S
n = (0, -Rise/L, BevelRun/L)      # dirección normal exterior
P(U,S,N) = (U, 0, FrontHeight) + S*u + N*n
```

La cara inclinada nominal interior está en N=0; la exterior en N=t. El polígono del tablero tiene extremos de su cara exterior recortados a inglete. Por esto, la longitud exterior no coincide con L.

- Abertura centrada respecto de la cara nominal interior:
  - U0 = (Width-WindowWidth)/2 = 180.
  - U1 = U0 + WindowWidth = 580.
  - S0 = (L-WindowHeight)/2 = 129,508497.
  - S1 = S0 + WindowHeight = 429,508497.
- Crear el prisma rectangular en coordenadas locales U,S desde U0 a U1, S0 a S1, N=-1 a t+1. Restarlo **solo de la tapa**. El hueco atraviesa todo su espesor normal.
- La placa de policarbonato permanece como sólido separado:
  - U de U0-GlassOverlap a U1+GlassOverlap (160 a 600).
  - S de S0-GlassOverlap a S1+GlassOverlap (109,508497 a 449,508497).
  - N de -GlassThickness a 0; añadir después un parámetro de separación si se define el espesor real del burlete.
- Aplicar apariencia translúcida al policarbonato, MDF blanco a los paneles. La ventana debe seguir asociada al grupo de tapa móvil.
- Márgenes de madera nominales: 180 mm laterales; 129,508497 mm inferior y superior, medidos sobre cara interior nominal.
- La tapa exterior entre sus aristas a inglete mide aproximadamente 760 × 574,390830 mm; no confundir con el rectángulo interior nominal de 760 × 559,016994 mm.

## 6. Manija, bisagras y apertura

- Crear grupo `TapaMovil` que incluya tablero perforado, policarbonato y referencias de herrajes.
- Manija de referencia centrada en U=Width/2, S=HandleCenterS, sobre cara exterior N=t; ancho de referencia 120 mm. Representarla como sólido simple o marcador. Debe quedar enteramente en la banda inferior de madera y no en el frente vertical fijo.
- Bisagras: referencias sobre la arista superior exterior (Do), paralelas a X. La posición definitiva del eje de giro requiere herraje real y comprobación de holguras.
- No perforar ni elegir tornillería, resortes a gas o bisagras definitivas. No afirmar que el giro puede realizarse sin roce: el modelo cerrado tiene ajuste nominal sin holguras. Si se implementa un parámetro de apertura, tratarlo como visualización preliminar.
- Prever burlete perimetral continuo y retención segura de la tapa abierta, a definir antes de fabricación.

## 7. Referencia de la CNC y validación de envolvente

Crear un grupo de referencia separado, con visibilidad conmutable y transparencia:
- Huella dinámica **provisional**, como rectángulo sobre Z=0:
  - X = (Width-MachineWidth)/2 a (Width+MachineWidth)/2.
  - Y = ClearanceFront a ClearanceFront+SweptDepth (70 a 695 inicialmente).
- Altura nominal independiente: plano de referencia Z=421.
- Opcional: silueta esquemática según dimensiones nominales; no representarla como un modelo validado de la máquina. No confundir su huella rectangular con una caja 3D ocupada completamente hasta Z=421.
- La altura local disponible bajo la tapa es Zmax(Y)=min(Height,FrontHeight+m*Y), para Y entre 0 y Depth. Para Z=421, el bisel nominal requiere Y≥160,5 mm incluso antes de considerar policarbonato, burletes, herrajes y holgura.
- Antes de liberar el corte, medir ambos extremos del eje Y, el ancho máximo real, la altura máxima real y cualquier salida de cables, accesorios, morsa, piezas y extracción. Verificar la envolvente en todas las posiciones con la tapa cerrada y recalcular Depth. Confirmar también que no se interfiera con la apertura.
- No usar una adición de 300 mm a la profundidad nominal como si fuera un dato dinámico verificado.

## 8. Entrega solicitada a Codex

1. Crear el archivo FreeCAD `cerramiento_genmitsu_3030.FCStd` con geometría regenerable y parámetros centrales editables.
2. Mantener por separado los **7 sólidos de MDF** (2 costados, base, trasera, techo, frente fijo, tapa) y **1 sólido de policarbonato**. Añadir referencias de herrajes sin confundirlas con piezas de corte.
3. Probar regeneración: variar SweptDepth de 625 a 635 (Depth debe ser 775; techo y base +10, bisel y ventana sin cambios), restaurar valores iniciales y guardar.
4. Comprobar validez topológica de cada sólido, sólidos únicos por pieza, ausencia de intersecciones volumétricas nominales entre tableros y corte completo de abertura. Verificar caja envolvente exterior 796 × 801 × 636 mm, sin incluir manija/herrajes externos; ventana 400 × 300, PC 440 × 340 × 5.
5. Crear una página TechDraw A3, o dos páginas A3 como las del PDF, con planta, alzado, perfil, axonométrica y detalle de tapa. Acotar geometría interior y exterior por separado; indicar valores provisionales. Si hay cambios de unión o espesor, actualizar despiece y cotas desde el modelo.
6. Guardar un macro/script fuente si se utilizó, más el FCStd y un PDF exportado de TechDraw. Si FreeCAD no está instalado o no se pudo ejecutar, entregar el script con esa limitación explícita; no declarar el modelo probado.
7. Documentar comprobaciones ejecutadas y advertencias sin resolver: profundidad dinámica, interferencia con bisel, espesor y tipo de tablero confirmado, holguras, herrajes, aislación acústica y ventilación. No deducir una reducción de dB ni protección al impacto certificada.

**Estado:** diseño de referencia preciso en geometría, pendiente de validación física y de ingeniería de fabricación.
