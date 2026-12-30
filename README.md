# Cerramiento para Genmitsu 3030-PROVer Ultra

Modelo paramétrico de FreeCAD con puerta frontal, ventana de policarbonato y cierre perimetral. La **revisión 14** incorpora uniones a 90°, iluminación interior y aspiración de viruta.

**[Abrir el visor 3D en GitHub Pages](https://adrianmarino.github.io/cnc-cover/)** · [Descargar para uso sin conexión](https://github.com/adrianmarino/cnc-cover/raw/refs/heads/main/Genmitsu_3D.html)

![Armario R14 cerrado, abierto y vista superior de la CNC con el barrido de mesa](views_R14.jpg)

## Explorar el diseño

- **[Visor 3D](https://adrianmarino.github.io/cnc-cover/)**. Girá el conjunto con el mouse. Activá **Mostrar cotas** para medir la ventana y **Mostrar aristas** para ver las uniones. Los enlaces públicos apuntan a `main`. Para ver esta rama, [levantá el visor local](#cómo-levantar-el-visor-local).
- **[Planos técnicos en PDF](cabinet_drawings_R14.pdf)**. Revisión R14 / P2. Nueve hojas A3 con despiece, puerta, herrajes, máquina, servicios y fijaciones. Imprimí al 100 %.
- **[Modelo FreeCAD](cabinet_R14.FCStd)**. El grupo Ultra contiene la máquina y sus recorridos. Consultá la [guía de regeneración](#consultar-y-regenerar-r14) para modificar el diseño.
- **[Revisión industrial](#verificaciones-y-límites-de-r14)**. Consultá las hipótesis, las verificaciones y las pruebas pendientes.

## Medidas principales

| Elemento | Medidas en mm |
|---|---|
| Carcasa de MDF sin puerta | 800 × 768 × 640 |
| Exterior cerrado sin herrajes | 800 × 790 × 640 |
| Exterior cerrado con herrajes | 828 × 850 × 640 |
| Interior hasta el plano frontal | 764 × 750 × 604 |
| Puerta de MDF | 800 × 640 × 18 |
| Abertura y visor | 400 × 300 y 440 × 340 × 5 |
| CNC nominal | 555 × 533 × 421 |
| Recorridos XYZ de referencia | 313,5 × 307 × 78,5 |

El [dibujo de SainSmart para la Ultra](https://www.sainsmart.com/cdn/shop/files/101-60-3030PU_4.webp?v=1776753815&width=1445) indica las dimensiones y los recorridos. El barrido estimado de 625 mm deja 62,5 mm delante y detrás con la mesa centrada. Consultá [cómo medir las holguras](#cómo-medir-las-holguras).

## Estado de validación

El [generador](cabinet.py) reabre el modelo y comprueba 84 componentes del armario, 53 sólidos de la CNC y 23 posiciones de la puerta entre 0° y 110°. El modelo representa el contacto del burlete sin calcular su presión ni la atenuación acústica.

**Planos R14 / P2 en revisión.** Esta edición sustituye al PDF de ocho hojas. Las vistas exteriores de los laterales tienen el frente en extremos opuestos. El paso eléctrico Ø10 va solo en el techo. El paso de aspiración Ø54 se mide desde la cara interior de la trasera. Las secciones de tornillería muestran diámetros nominales. La broca guía, la profundidad de perforación, las tolerancias de montaje y el ajuste del visor dependen de los materiales y herrajes elegidos.

**Diseño provisional.** Antes de cortar, comprobar el recorrido real con cables y aspiración, el acceso a la parada, la retención de la puerta, las uniones y la ventilación. El cerramiento no está certificado como resguardo.

![Interior del armario R14 con la CNC y la manguera de aspiración, sin techo ni lateral derecho](preview_R14.jpg)

## Índice de documentación

| Tema | Dónde consultarlo |
|---|---|
| Armario R14 | [Dimensiones y montaje](#dimensiones-y-montaje) · [Regenerar modelo y planos](#consultar-y-regenerar-r14) · [Verificaciones y límites](#verificaciones-y-límites-de-r14) |
| Criterios para modificar el diseño y revisar los planos | [Reglas del proyecto](AGENTS.md) |
| Antecedentes del diseño inclinado | [Especificación inicial de FreeCAD](codex_freecad_instructions.md) · [Revisión industrial R04](industrial_design_review.md) |
| Pruebas de la tapa inclinada R04 | [Control de sólidos](geometry_checks.txt) · [Giro y visibilidad](usage_test.txt) · [Script de ensayo](check_usage.py) |
| Archivos y herramientas R04 | [Guía histórica](#archivo-histórico-r04--tapa-inclinada--24122026) · [Modelo paramétrico](parametric_enclosure.py) · [Abrir](open_enclosure.FCMacro) · [Crear](create_enclosure.FCMacro) · [Generar planos](enclosure_drawings.py) |
| Visor R14 | [Levantar el servidor](#cómo-levantar-el-visor-local) · [Actualizar el sitio](#cómo-actualizar-el-sitio) · [Controles y publicación](#visor-y-publicación-de-r14) |

## Cómo levantar el visor local

Desde la raíz del repositorio, donde está la carpeta `docs`, ejecutá con Python 3.

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Dejá la terminal abierta y entrá en [el visor local](http://127.0.0.1:8765/). Para detener el servidor, pulsá **Ctrl+C** en esa terminal. Si el puerto está ocupado, cambiá `8765` por otro puerto libre tanto en el comando como en la dirección.

También podés abrir [Genmitsu_3D.html](Genmitsu_3D.html) directamente en el navegador desde tu computadora. Incluye las mallas y funciona sin conexión. Para estas dos opciones no necesitás instalar FreeCAD ni ejecutar `viewer.py`.

La opción **Mostrar aristas** marca en negro los bordes de todas las piezas visibles, incluidos los herrajes, el burlete, el policarbonato, la CNC y los volúmenes de referencia. Abrí la puerta para ver cómo encajan la base, el techo y los laterales.

## Cómo actualizar el sitio

El servidor local muestra el último HTML generado. Si cambiaste [la plantilla](viewer_template.html), [el exportador](viewer.py) o ya tenés el modelo y los planos actualizados, abrí otra terminal en la raíz del proyecto y ejecutá con el Python que tiene FreeCAD instalado.

```sh
/usr/bin/python viewer.py
```

El exportador lee el modelo guardado e incorpora el PDF al visor. Reescribe tanto [docs/index.html](docs/index.html) como [Genmitsu_3D.html](Genmitsu_3D.html). Para conservar los cambios de interfaz, editá la plantilla.

Recargá [el sitio local](http://127.0.0.1:8765/) con **Ctrl + Shift + R**. Podés dejar el servidor en marcha. Comprobá que aparezca **Revisión 14** y que **Planos A3** descargue el PDF correspondiente.

Si cambiaste el diseño en los scripts, seguí la [secuencia completa de regeneración](#consultar-y-regenerar-r14). **Si editaste el modelo directamente en FreeCAD, guardá una copia antes de ejecutar `cabinet.py`** porque sobrescribe el archivo con los parámetros del script.

Para actualizar la web pública, los archivos generados y sus fuentes deben llegar a la rama `main`. GitHub Pages publica el contenido de `docs/`. Los cambios locales no se publican automáticamente.

## Cómo medir las holguras

Activá **Holguras interiores (mm)** para ver la CNC dentro del contorno interior punteado. Girá la vista para leer las cotas a izquierda, derecha, techo, frente y fondo. Con **Barrido estimado de mesa** activo, las cotas naranjas indican el margen al final de cada recorrido. Desactivalo para medir la máquina fija con la reserva trasera. El frente se mide hasta el borde de la base. Las cotas excluyen la manguera y la zapata.

Con el barrido activo, **Y útil · 300 mm** muestra sobre la mesa el área útil del manual, centrada como referencia. La cota **Carrera ≈ 307 mm** representa el desplazamiento de un mismo punto de la mesa entre extremos. **Barrido ≈ 625 mm** abarca desde el borde delantero en un extremo hasta el borde trasero en el otro. Ambas medidas siguen sin confirmar en la máquina.

Las cotas de las placas toman las placas del pórtico como borde del bastidor. Dejan 159,5 mm por lado. El motor X a la izquierda y el mando a la derecha reducen ese margen a 104,5 mm. El travesaño inferior de 417 mm deja 173,5 mm por lado. Sin barrido, detrás quedan 147 mm desde la base, 87 mm desde el motor Y y 70 mm incluida la reserva estimada de 17 mm para el conector.

## Dimensiones y montaje

**R14 conserva el aumento de 30 mm delante y 30 mm detrás de la mesa respecto a R10.** La profundidad interior de 750 mm deja 125 mm para repartir alrededor del barrido estimado. Activá **Mostrar cotas (mm)** para ver dimensiones proyectadas durante el giro. Cerrada se acota la caja con puerta y sin herrajes. Abierta se acota la carcasa. Para ver las cotas de la Ultra, activá **Aislar máquina y recorridos** y desactivá **Barrido estimado de mesa**. Si además ocultás el bastidor y el husillo, verás las cotas de la mesa. **Detalle de la zapata** muestra las del accesorio. Las cotas proceden de los sólidos guardados.

El [manual oficial de la Ultra, lámina 08](https://genmitsu.s3.dualstack.us-east-1.amazonaws.com/101-60-3030PU/Genmitsu_3030_PROVer_Ultra_Manual_V2.0_2606.pdf#page=10) indica una base de 417 × 456 mm y 516 mm de fondo total. La ficha del mismo manual da 533. Los 17 mm de diferencia se representan como reserva trasera provisional. El manual declara 300 × 300 × 78 de trabajo. Para comprobar el espacio se conserva el recorrido Y mayor de 307 del gráfico comercial.

| Referencia desde el frente de la carcasa hasta la trasera interior | Delante | Detrás |
|---|---:|---:|
| Base fija de 456 mm | 147 mm | 147 mm |
| Máquina estática con reserva de 533 mm | 147 mm | 70 mm |
| Mesa en extremos, barrido supuesto de 625 mm | 62,5 mm | 62,5 mm |

Centrar la mesa a 375 mm del frente de la carcasa reparte el margen por igual. La prueba comprueba la mesa en el centro y a ±153,5 mm, sin mordazas, piezas ni flexión del conducto.

Carcasa de MDF de 800 × 768 × 640 mm con uniones a tope a 90°. Sellar las juntas fijas. La puerta de 800 × 640 cubre 18 mm alrededor del hueco de 764 × 604. Burlete continuo de 12 mm centrado sobre los cantos, con 3 mm libres a cada borde. Los 4 mm comprimidos son una hipótesis. Fondo cerrado sin herrajes 790 mm. Seleccionar el perfil según su curva y comprobar presión uniforme con tiras testigo y dos cierres regulables a la derecha.

La ventana central mide 400 × 300 mm. El visor interior de policarbonato de 440 × 340 × 5 mm deja 20 mm de solape por lado.

### Apertura y cierre

**Ventana y herrajes R14.** Con la puerta cerrada, activá Mostrar cotas y mirá de frente. La cota central acompaña la puerta al abrir. Los márgenes son 170 mm arriba y abajo y 200 mm a cada lado. El hueco mide 400 × 300 mm y el policarbonato (PC) mide 440 × 340 × 5 mm, con 20 mm de solape por lado.

**Manija (hoja 03).** Dos tornillos M5 × 30 entran desde la cara interior por pasos Ø5,5 a 90 mm del canto derecho y a 230 y 410 mm de la base. Entre centros hay 180 mm. Con arandela Ø15 × 1 y puerta de 18 mm quedan 11 mm dentro de cada apoyo. El modelo supone alojamientos de 14 mm y omite la rosca. Confirmar entrecentros, rosca y profundidad útil de la manija comercial antes de perforar.

Los 24 tornillos adicionales de Ø4 × 20 se reparten entre tres bisagras (cuatro por conjunto), dos cierres (cuatro por placa) y dos ganchos (dos por pieza). La cabeza Ø8 queda al ras de la placa de 6 mm. Quedan 4 mm de MDF sin atravesar. Validar el patrón de la hoja 08 y la resistencia al arrancamiento con los herrajes elegidos antes de perforar.

**Fijaciones de la carcasa.** Propongo 24 tornillos a canto de Ø5 × 50 mm con cabeza avellanada Ø10 al ras. Atraviesan 18 mm y entran 32 mm en la pieza contigua. Así se puede montar desde fuera sin alojar una tuerca dentro del canto. Los pernos pasantes requerirían escuadras u otro anclaje.

- En cada lateral, colocar tres hacia la base y tres hacia el techo a 90, 384 y 678 mm del frente. Otros tres entran en la trasera a 9 mm del fondo y alturas de 150, 320 y 490 mm para librar la aspiración.
- Desde la base y el techo, colocar tres por panel hacia la trasera a 9 mm del fondo y 72, 382 y 692 mm del canto izquierdo de cada tablero, mirando desde el frente.

El CAD representa el volumen del tornillo sin rosca. El Ø5 del alojamiento representa la envolvente ocupada. Para definir la broca guía, el avellanado y el apriete, ensayar el tornillo elegido en un retal de MDF de 18 mm y comprobar que el canto no se abra y que la unión retenga la carga. Sellar los pasos. Las posiciones se fijan en cabinet.py para estas medidas y deben regenerarse si cambia el despiece.

El conjunto cerrado ocupa 828 × 850 × 640 mm. Las tres bisagras de esquina comparten eje a la izquierda, a 100, 320 y 540 mm desde la base. La separación extrema de 440 mm y el apoyo central permiten repartir la carga y controlar el alabeo. El peso estimado sin herrajes produce unos 23 N·m de momento de vuelco sobre las bisagras. Verificar con el proveedor el peso completo, el ancho de hoja y la fijación al MDF con escuadras o pernos y contraplacas fuera de la pista del burlete.

La manija vertical deja 40 × 160 mm libres para los dedos. Para abrir, liberar los dos estribos y tirar de la manija. Para cerrar, apoyar la puerta, enganchar ambos estribos y bajar las palancas. Se proponen cierres de tracción regulables de punto muerto con seguro, montados en el lateral derecho a 100 mm de cada extremo. Tiran hacia el fondo sobre los ganchos de la puerta. Dejar acceso por la derecha.

La línea media del burlete mide 2808 mm. Si el perfil admite pasar de 5 a 4 mm, la compresión objetivo sería del 20 %. Con una fuerza lineal de q N/mm a esa compresión, la reacción total sería 2808 × q N. Para una hoja rígida con carga uniforme, cada cierre tomaría aproximadamente un cuarto de esa carga y las bisagras el resto. Confirmar con la curva del fabricante y una prueba de contacto en esquinas y centros. Si se abre una luz central, revisar planitud y rigidez antes de aumentar la tensión. Las posiciones son reservas de montaje, no plantillas de taladrado.

### Referencia de máquina

[Modelo de la CNC](machine.py) basado en el [dibujo dimensional de SainSmart](https://www.sainsmart.com/cdn/shop/files/101-60-3030PU_4.webp?v=1776753815&width=1445) y la [variante Ultra de 710 W](https://www.sainsmart.com/products/3030-prover-max). Se toman como nominales los 555 × 533 × 421 mm y los recorridos XYZ de 313,5 × 307 × 78,5 mm. Para inspeccionarla en el visor, activá **Aislar máquina y recorridos** y desactivá **Barrido estimado de mesa**.

Las proporciones internas, mesa de 404 × 318 mm, patrón de 48 agujeros, guías, motores, posición del mando y salida de cable son aproximaciones visuales. La cota de 421 incluye la salida de cable representada. La mesa está centrada en el fondo útil, con el bastidor asimétrico por el motor trasero. Los 625 mm son una [hipótesis heredada de R04](industrial_design_review.md#lectura-de-la-zona-de-trabajo). De ella se dedujeron los 318 mm de fondo de mesa restando 307 mm. Esa resta no valida el barrido.

El [centro oficial de recursos Ultra](https://docs.sainsmart.com/article/6xn8e4dst2-3030-prover-ultra) enlaza el manual. No se encontraron cotas de la mesa metálica en ambos extremos de Y. La [placa de sacrificio compatible](https://www.sainsmart.com/products/3030-mdf-spoilboard-for-3030-prover-max) mide 360 × 300 × 12 mm. Sus dimensiones no determinan las de la mesa. Con 750 mm interiores, conservar 50 delante y 100 detrás permite un barrido máximo de 600 mm. Incluso una placa de 300 mm en Y desplazada 300 mm ocupa 600 mm en total. Para confirmar el ajuste se necesitan los salientes máximos delantero y trasero respecto de la base fija, incluidas las fijaciones.

No se simulan los ejes en movimiento ni el recorrido completo del cableado. Verificar sobre la máquina antes de definir soportes o perforaciones.

## Iluminación y extracción de viruta

En el visor, abrí la puerta y girá la vista hacia arriba para ver **Barras LED del techo**. Activá **Aislar máquina y recorridos** y desactivá el barrido de mesa para estudiar **Zapata y manguera**. Las capas muestran geometría, sin simular luz ni caudal.

- Dos perfiles de 600 mm con difusor a 90 mm de los laterales exteriores iluminan desde ambos lados. Se proponen LED de 24 V con fuente exterior. Confirmar luz y reflejos en la ventana, alimentación y sujeción del cable antes de elegir el pasacables de la hoja 5.
- **Entrada trasera inferior derecha**, mirando de frente. Centro a 70 mm del exterior derecho y 100 mm desde el apoyo de la caja. En el tablero de 764 × 604 queda a 52 del borde derecho interior y 82 del inferior. Mirando desde atrás queda a la izquierda. El techo conserva únicamente el paso eléctrico.
- La [manguera corrugada](extraction.py) tiene Ø32 interior, Ø40 sobre crestas y extremos lisos. El casquillo trasero Ø54/40 queda al ras. Confirmar la conexión exterior y sellado antes de perforar. El eje asciende por el lateral derecho, cruza sobre el pórtico a Z530 y baja hacia la zapata. Las tres curvas de radio 110 y los 1214 mm al eje describen la posición central. No usar esa longitud como corte. Falta definir la suspensión interior, la reserva móvil, el radio mínimo y el tramo hasta la aspiradora.
- Activá **Detalle de la zapata** para girarla y ver su interior. La brida partida de Ø65 sujeta una cámara redondeada con toma desplazada a 45°. El aro inferior con cepillo de 16 mm se plantea desmontable para acceder a la pinza. Falta seleccionar su retención y validar el apriete. La falda queda a 1 mm de la mesa vacía, el aro rígido a 17 mm. Comprobar herramienta, pieza y mordazas en todo el recorrido antes de mecanizar.
- La ruta y la zapata se regeneran con el script. El cálculo estático no simula el peso ni la flexión. Ensayar los extremos de X, Y y Z con manguera real y verificar que no tire del cabezal, se aplaste ni toque la cadena o la mesa. Comprobar entrada de aire y captación con el material previsto.

## Consultar y regenerar R14

Abrí el modelo directamente en FreeCAD. En el árbol, seleccioná una pieza y pulsá espacio para mostrarla u ocultarla. Para probar variantes, guardá una copia, editá la columna B de **Parámetros** conservando las unidades y recalculá con Ctrl+R.

Para reproducir esta revisión necesitás Python con los módulos de FreeCAD y ReportLab. Ejecutá desde la raíz del proyecto, en este orden.

```sh
/usr/bin/python cabinet.py
python cabinet_drawings.py
/usr/bin/python viewer.py
```

[cabinet.py](cabinet.py) sobrescribe el modelo con los valores del script, lo reabre y exporta las [medidas verificadas](cabinet_dimensions_R14.json). [cabinet_drawings.py](cabinet_drawings.py) usa [cabinet_views.py](cabinet_views.py) con FreeCAD y TechDraw para contrastar las medidas con los sólidos guardados y proyectar las vistas. Genera nueve hojas A3. La primera muestra el conjunto y el despiece. La segunda detalla la puerta, el visor y el burlete. La tercera ubica bisagras, manija y cierres. La cuarta muestra la CNC en planta y alzado. La quinta acota el techo y la trasera. La sexta detalla el conducto y la zapata. La séptima acota la carcasa y la octava detalla la ventana y los tornillos de los herrajes. La novena muestra el lateral izquierdo y la base desde fuera. Imprimí al 100 %.

Los cambios manuales en FreeCAD no se transfieren automáticamente al PDF. Para conservar otra configuración, actualizá los parámetros del generador, las comprobaciones y las cotas específicas de R14 en ambos scripts. Contrastá las vistas, escalas y cortes con los sólidos guardados.

## Verificaciones y límites de R14

El script reabre el modelo y verifica 84 componentes del armario, 53 sólidos de referencia de la CNC en posición central, intersecciones y 23 posiciones de 0 a 110° cada 5°. Eje izquierdo provisional según hoja 1. A 90° el extremo alcanza 849 mm con gancho delante de la carcasa. Comprobar espacio lateral, retención y altura sobre el banco. Con MDF de 700 kg/m³ y PC de 1200 kg/m³ se estiman 5,84 kg móviles sin herrajes. Validar anclajes y caída del borde libre. Se comprueban los estribos ya liberados. No se simulan el desenganche, el mecanismo interno ni la deformación de la junta.

Interior hasta el plano frontal de 764 × 750 × 604 mm. El visor interior sobresale 1 mm dentro de ese volumen. Para la referencia nominal Ultra de 555 × 533 × 421 quedan 104,5 mm por lado y 183 arriba. El barrido supuesto de 625 deja 125 mm totales hasta el plano frontal y la trasera. Confirmar en la unidad real con cables, aspiración y fijaciones. Ensayar visibilidad, cambio de fresa y limpieza desde delante con techo fijo.

Prototipo pendiente de validar antes de cortar. Falta seleccionar herrajes comerciales y validar perforaciones, fijación y resistencia al impacto del visor, parada accesible, protección ante apertura, extracción y ventilación. Medir temperatura y ruido a igual carga. El contacto geométrico no demuestra hermeticidad ni atenuación.

---

## Archivo histórico R04 · Tapa inclinada · 24/12/2026

Las medidas, macros y ensayos de esta sección corresponden exclusivamente a R04.

Usar los [planos técnicos A3](enclosure_drawings_A3.pdf), con el despiece en la primera hoja, y el [modelo FreeCAD](genmitsu_3030_enclosure.FCStd). La imagen preview.png muestra el conjunto en FreeCAD. Las instrucciones de revisión 01 son antecedentes históricos.

Exterior de MDF de 800 × 800 × 640 mm. Interior máximo de 764 × 764 × 604 mm. La profundidad incluye 70 mm delante, 625 mm de envolvente provisional y 69 mm detrás. Las dimensiones de corte en la cara exterior son múltiplos de 5 mm en esta configuración. Los ingletes conservan sus medidas exactas. Si se editan parámetros, revisar el despiece de nuevo.

Los dos costados de 800 × 640 mm llevan un corte inclinado de 280 mm de avance y 525 mm de subida. El borde inclinado mide 595 mm. Los rebajes interiores en espejo de 3 mm (Rebate) reciben los cuatro paneles fijos de 770 mm. La tapa de 760 mm deja 2 mm libres por lado (LidGap). La tapa mide 760 × 590 mm y deja 2,5 mm de juego longitudinal en cada extremo. La ventana de 400 × 300 mm queda centrada en ancho, a 120 mm del borde inferior exterior sobre la pendiente. Revisar el giro y los encuentros antes de fabricar.

Abrir FreeCAD, ejecutar la macro `open_enclosure.FCMacro` y seleccionar `genmitsu_3030_enclosure.FCStd`. Mantener `parametric_enclosure.py` en la misma carpeta que el FCStd. La macro carga el módulo necesario para regenerar las piezas; abrir el FCStd directamente sin tener el módulo en la ruta de Python puede mostrar la geometría guardada pero no permitirá regenerarla correctamente.

En el árbol, abrir la hoja **Parámetros** y editar los valores de la columna B, por ejemplo `Height` para la altura interior, `Width` para el ancho o `SweptDepth` para la profundidad dinámica. Conservar unidades, por ejemplo `620 mm`. `Depth` y las demás cotas derivadas se calculan automáticamente. Recalcular el documento después del cambio (Ctrl+R). Guardar. MachineDepth controla el bastidor simplificado. No cambia la caja.

En FreeCAD, abrir el archivo con la macro indicada abajo. En la hoja Parámetros, cambiar **B47** a **110** para abrir o a **0** para cerrar y recalcular. Los tirantes de los pestillos se omiten al abrir, simulando que ya se soltaron. El grupo Maquina contiene la mesa, el bastidor, el volumen XYZ verde y el barrido opcional. Seleccionar un objeto en el árbol y pulsar espacio para ocultarlo o mostrarlo. El grupo Equipamiento contiene los elementos fijos y los compases. Los ganchos y anclajes móviles acompañan a la tapa.

La regeneración se comprobó con SweptDepth de 625 a 635 mm y Height de 604 a 620 mm, restaurando después los valores iniciales. Las comprobaciones de sólidos se encuentran en `geometry_checks.txt`. La parametrización no impide combinaciones geométricas inválidas: comprobar que la ventana y la manija sigan dentro de la tapa después de cambiar dimensiones.

Pendientes: medir la envolvente real y el espacio con tapa cerrada y abierta, incluyendo accesorios y cables; confirmar tablero y policarbonato; resolver holguras, bisagras, retención, burlete, ventilación y aislamiento acústico. A la altura nominal 421 mm, el bisel exige Y ≥ 175,2 mm, antes de considerar el policarbonato u otros elementos. El diseño no es un cerramiento certificado ni está liberado para corte.

Guardar cerrado antes de ejecutar `python enclosure_drawings.py` y `python check_usage.py`. La macro de creación usa la carpeta donde está guardada y sobrescribe el modelo y geometry_checks.txt. Ejecutarla en una copia. Reservar `CNC_COVER_BATCH=1` para una instancia aislada, ya que la cierra al finalizar. Para consultar el modelo usar la macro de apertura.

Ver la [evaluación de diseño y las pruebas pendientes](industrial_design_review.md). Ejecutar `python check_usage.py` para repetir el ensayo de giro y visibilidad registrado en [usage_test.txt](usage_test.txt).

### Planos técnicos

Ejecutar `python enclosure_drawings.py` con FreeCAD y ReportLab instalados. El script abre el FCStd guardado, recalcula los sólidos, comprueba solapes y genera ocho hojas vectoriales A3 en `enclosure_drawings_A3.pdf`. Revisar las vistas, cotas y escalas tras cada modificación. Imprimir al 100 %. El PDF se traza con ReportLab desde la geometría y los parámetros de FreeCAD.

## Visor y publicación de R14

Abrir el [visor en GitHub Pages](https://adrianmarino.github.io/cnc-cover/) o descargar [Genmitsu_3D.html](Genmitsu_3D.html) y abrirlo en un navegador. Incluye las mallas de FreeCAD y funciona sin conexión. Arrastrá para girar y usá la rueda o los botones de zoom para ajustar la vista. Al abrir el visor, **Barrido estimado de mesa** está activo y **Zona máxima XYZ** está desactivada.

El indicador inferior del visor muestra el motor de dibujo. Al pasar el puntero por encima se puede consultar el adaptador informado por el navegador.

- **WebGL 2** utiliza la ruta gráfica del navegador. Si el navegador oculta el adaptador, este estado por sí solo no confirma el uso de una GPU física.
- **WebGL 2 · software** indica que el navegador reportó un adaptador de software conocido, como SwiftShader o llvmpipe.
- **CPU · Canvas 2D** aparece si falla la inicialización de WebGL 2 o se pierde el contexto. Para volver a intentar WebGL, recargar la página.

Si el renderizado es lento, revisar la aceleración gráfica del navegador y el controlador. En Chromium se puede consultar `chrome://gpu` y en Firefox, la sección de gráficos de `about:support`.

Antes de [publicar la actualización](#cómo-actualizar-el-sitio), ejecutá `cmp Genmitsu_3D.html docs/index.html` para comprobar que ambas versiones coincidan.
