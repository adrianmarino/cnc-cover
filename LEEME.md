# Cerramiento CNC paramétrico

## Revisión 04 · 24/12/2026

Abrir el [visor en GitHub Pages](https://adrianmarino.github.io/cnc-cover/) o descargar [Genmitsu_3D.html](Genmitsu_3D.html) y abrirlo en un navegador. Incluye las mallas de FreeCAD y funciona sin conexión. Arrastrar para girar, usar la rueda para acercar y pulsar **Desde arriba** para ver la zona verde XYZ sin el pórtico. Activar el barrido naranja por separado.

En FreeCAD, abrir el archivo con la macro indicada abajo. En la hoja Parámetros, cambiar **B47** a **110** para abrir o a **0** para cerrar y recalcular. Los tirantes de los pestillos se omiten al abrir, simulando que ya se soltaron. El grupo Maquina contiene la mesa, el bastidor, el volumen XYZ verde y el barrido opcional. Seleccionar un objeto en el árbol y pulsar espacio para ocultarlo o mostrarlo. El grupo Equipamiento contiene los elementos fijos y los compases. Los ganchos y anclajes móviles acompañan a la tapa.

Guardar cerrado antes de ejecutar `python planos.py`, `python verificar_uso.py` y `python visor.py`. El último requiere `visor_plantilla.html`. La macro de creación usa la carpeta donde está guardada y sobrescribe el modelo y comprobaciones.txt. Ejecutarla en una copia. Reservar `CNC_COVER_BATCH=1` para una instancia aislada, ya que la cierra al finalizar. Para consultar el modelo usar la macro de apertura.

Ver la [evaluación de diseño y las pruebas pendientes](revision_industrial.md). Ejecutar `python verificar_uso.py` para repetir el ensayo de giro y visibilidad registrado en [ensayo_uso.txt](ensayo_uso.txt).

Usar los [planos técnicos A3](planos_cerramiento_A3.pdf), con el despiece en la primera hoja, y el [modelo FreeCAD](cerramiento_genmitsu_3030.FCStd). La imagen preview.png muestra el conjunto en FreeCAD. Las instrucciones de revisión 01 son antecedentes históricos.

Exterior de MDF de 800 × 800 × 640 mm. Interior máximo de 764 × 764 × 604 mm. La profundidad incluye 70 mm delante, 625 mm de envolvente provisional y 69 mm detrás. Las dimensiones de corte en la cara exterior son múltiplos de 5 mm en esta configuración. Los ingletes conservan sus medidas exactas. Si se editan parámetros, revisar el despiece de nuevo.

Los dos costados de 800 × 640 mm llevan un corte inclinado de 280 mm de avance y 525 mm de subida. El borde inclinado mide 595 mm. Los rebajes interiores en espejo de 3 mm (Rebate) reciben los cuatro paneles fijos de 770 mm. La tapa de 760 mm deja 2 mm libres por lado (LidGap). La tapa mide 760 × 590 mm y deja 2,5 mm de juego longitudinal en cada extremo. La ventana de 400 × 300 mm queda centrada en ancho, a 120 mm del borde inferior exterior sobre la pendiente. Revisar el giro y los encuentros antes de fabricar.

Abrir FreeCAD, ejecutar la macro `abrir_cerramiento.FCMacro` y seleccionar `cerramiento_genmitsu_3030.FCStd`. Mantener `cerramiento_parametrico.py` en la misma carpeta que el FCStd. La macro carga el módulo necesario para regenerar las piezas; abrir el FCStd directamente sin tener el módulo en la ruta de Python puede mostrar la geometría guardada pero no permitirá regenerarla correctamente.

En el árbol, abrir la hoja **Parámetros** y editar los valores de la columna B, por ejemplo `Height` para la altura interior, `Width` para el ancho o `SweptDepth` para la profundidad dinámica. Conservar unidades, por ejemplo `620 mm`. `Depth` y las demás cotas derivadas se calculan automáticamente. Recalcular el documento después del cambio (Ctrl+R). Guardar. MachineDepth controla el bastidor simplificado. No cambia la caja.

La regeneración se comprobó con SweptDepth de 625 a 635 mm y Height de 604 a 620 mm, restaurando después los valores iniciales. Las comprobaciones de sólidos se encuentran en `comprobaciones.txt`. La parametrización no impide combinaciones geométricas inválidas: comprobar que la ventana y la manija sigan dentro de la tapa después de cambiar dimensiones.

Pendientes: medir la envolvente real y el espacio con tapa cerrada y abierta, incluyendo accesorios y cables; confirmar tablero y policarbonato; resolver holguras, bisagras, retención, burlete, ventilación y aislamiento acústico. A la altura nominal 421 mm, el bisel exige Y ≥ 175,2 mm, antes de considerar el policarbonato u otros elementos. El diseño no es un cerramiento certificado ni está liberado para corte.

## Planos técnicos

Ejecutar `python planos.py` con FreeCAD y ReportLab instalados. El script abre el FCStd guardado, recalcula los sólidos, comprueba solapes y genera seis hojas vectoriales A3 en `planos_cerramiento_A3.pdf`. Revisar las vistas, cotas y escalas tras cada modificación. Imprimir al 100 %. El PDF se traza con ReportLab desde la geometría y los parámetros de FreeCAD.

## Motor gráfico y publicación

El indicador inferior del visor muestra el motor de dibujo. Al pasar el puntero por encima se puede consultar el adaptador informado por el navegador.

- **WebGL 2** utiliza la ruta gráfica del navegador. Si el navegador oculta el adaptador, este estado por sí solo no confirma el uso de una GPU física.
- **WebGL 2 · software** indica que el navegador reportó un adaptador de software conocido, como SwiftShader o llvmpipe.
- **CPU · Canvas 2D** aparece si falla la inicialización de WebGL 2 o se pierde el contexto. Para volver a intentar WebGL, recargar la página.

Si el renderizado es lento, revisar la aceleración gráfica del navegador y el controlador. En Chromium se puede consultar `chrome://gpu` y en Firefox, la sección de gráficos de `about:support`.

Para actualizar el visor, editar `visor_plantilla.html` o el modelo de FreeCAD, ejecutar `python visor.py` y comprobar con `cmp Genmitsu_3D.html docs/index.html` que ambas versiones coinciden. Subir ambos archivos generados junto con los fuentes. GitHub Pages publica la carpeta `docs/` de la rama `main`.
