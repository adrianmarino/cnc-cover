# Cerramiento para Genmitsu 3030-PROVer Ultra

Modelo paramétrico de FreeCAD con una tapa inclinada, visor de policarbonato y cierre perimetral. La **revisión 04** incluye un modelo simplificado de la CNC para estudiar el acceso y los espacios libres.

**[Abrir el visor 3D en GitHub Pages](https://adrianmarino.github.io/cnc-cover/)** · [Descargar para uso sin conexión](https://github.com/adrianmarino/cnc-cover/raw/refs/heads/main/Genmitsu_3D.html)

![Cerramiento cerrado y abierto, y vista superior de los recorridos](vistas_R04.jpg)

## Explorar el diseño

- **[Visor 3D](https://adrianmarino.github.io/cnc-cover/)**. Usa WebGL 2 con aceleración gráfica cuando está disponible. El indicador inferior muestra el motor activo. Girá el conjunto con el mouse y usá **Desde arriba** para comparar el campo de trabajo verde con el barrido naranja de la mesa.
- **[Planos técnicos en PDF](planos_cerramiento_A3.pdf)**. Seis láminas A3. Las hojas 1 a 3 contienen el despiece y las uniones. La 4 muestra el giro, la 5 los espacios libres y la 6 los compases, cierres y burlete. Imprimí al 100 %.
- **[Modelo FreeCAD](cerramiento_genmitsu_3030.FCStd)**. Descargá el proyecto completo para poder regenerar las piezas. Seguí la [guía de uso y verificación](LEEME.md).
- **[Revisión industrial](revision_industrial.md)**. Explica los criterios de diseño, las hipótesis y las pruebas pendientes.

## Medidas principales

| Elemento | Medidas en mm |
|---|---|
| Exterior de MDF sin herrajes | 800 × 800 × 640 |
| Interior máximo bajo techo plano | 764 × 764 × 604 |
| Tapa de MDF de 18 mm | 760 × 590 |
| Abertura y visor | 400 × 300 y 440 × 340 × 5 |
| CNC nominal | 555 × 533 × 421 |
| Campo de trabajo nominal XYZ | 313,5 × 307 × 78,5 |

El [dibujo de SainSmart para la Ultra](https://www.sainsmart.com/cdn/shop/files/101-60-3030PU_4.webp?v=1776753815&width=1445) indica las dimensiones de la máquina y los recorridos. Los 625 mm de barrido de mesa y los 100 mm de altura de apoyo son supuestos del modelo. El espacio disponible depende también de la herramienta, la pieza y las fijaciones.

## Estado de validación

El [control de geometría](comprobaciones.txt) y el [ensayo de apertura](ensayo_uso.txt) cubren los sólidos y 23 posiciones de la tapa entre 0° y 110°. Los herrajes representan el espacio previsto. El modelo registra el contacto del burlete sin calcular su presión ni la atenuación acústica.

**Diseño provisional.** Antes de cortar, comprobar el recorrido real con cables y extracción, el acceso a la parada, la retención de la tapa, las uniones, la ventilación y la resistencia del conjunto. El cerramiento no está certificado como resguardo.

![Vista de FreeCAD con la máquina y los compases en el interior](preview.png)
