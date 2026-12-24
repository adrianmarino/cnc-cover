# Revisión industrial 04 · Genmitsu 3030-PROVer Ultra

**Decisión de proyecto.** Conservar la carcasa y modificar el acceso móvil. Prototipar el perfil y la apertura antes de comprar el tablero cortado. Las verificaciones virtuales no autorizan el uso como resguardo.

## Tapa, cierre y ruido · Revisión 04

Las [hojas 04 a 06](planos_cerramiento_A3.pdf) muestran los componentes de referencia. Las reservas de espacio permiten evaluar la geometría. No incluyen un mecanismo de bloqueo fabricable, el mecanismo interno del pestillo ni taladros.

**Tapa abierta.** Dos compases telescópicos simétricos mantienen libres el centro y la ventana. Especificar bloqueo mecánico positivo a 110°, liberación coordinada desde una posición accesible y descenso controlado. Un [ejemplo del principio de retención de Sugatsune](https://www.sugatsune.com/content/page-files/product-literature/brochure-SS-Hardware.pdf) ilustra la función. No se eligió un modelo comercial. Los 404,22 y 674,85 mm entre centros son los resultados del montaje propuesto. Validar carrera, interferencias, esfuerzo, fallo de un apoyo y resistencia de las fijaciones con el proveedor. Si el herraje real no cumple, desplazar los anclajes y volver a simular. No depender solo de fricción ni de un resorte de gas.

**Tapa cerrada.** Dos [cierres de tracción regulables](https://southco.com/en_us_int/latches/draw-latches) repartidos cerca de los extremos inferiores permiten ajustar la presión. Los ganchos van en la tapa y las bases en el frente. La transición angular entre paneles exige comprobar que el tirante libre el canto y ejerza tracción hacia el asiento. Verificar compatibilidad con montaje en ángulo, tope de compresión y regulación de bisagras. La representación suprime los tirantes al abrir. No simula la maniobra de soltarlos.

**Junta.** Se agregó un contramarco fijo con apoyo de 24 mm que cubre las juntas de la madera. Deja un hueco sobre la pendiente de 716 × 531,7 mm antes de descontar herrajes. Sellar las uniones traseras del contramarco. La banda de 12 mm ocupa 4 mm de espesor en cierre y recorre unos 2583 mm por su centro. El cálculo de intersección de caras verifica contacto geométrico nominal de 31 000,8 mm² contra ambas superficies. No mide presión. Elegir goma celular de baja fuerza de cierre según curva del fabricante, con unión de esquinas estanca. El espesor de compra depende de la compresión admisible. Medir el contacto con película indicadora o tiras testigo en esquinas, centro y bisagras. Si el centro pierde presión, revisar planitud y rigidez antes de aumentar el apriete.

**Ruido y calor.** Sellar también el visor, los cantos y los pasacables. Evitar una trayectoria directa de sonido a través de los conductos. La [guía de HSE sobre cerramientos y ruido](https://www.hse.gov.uk/NOISE/goodpractice/concretegeneralinfo.htm) explica la importancia de las aberturas. Resolver la entrada de aire, extracción y control térmico según el proceso. Evitar contacto de la máquina o mangueras con los paneles. Medir ruido con igual herramienta, carga, aspiración y posición de micrófono. No se declara hermeticidad ni atenuación.

## Qué máquina debe entrar

El [dibujo dimensional de la Ultra de SainSmart](https://www.sainsmart.com/cdn/shop/files/101-60-3030PU_4.webp?v=1776753815&width=1445) indica 555 × 533 × 421 mm y un campo de trabajo de 313,5 × 307 × 78,5 mm. La [página comercial](https://www.sainsmart.com/products/3030-prover-max) reúne variantes. Se tomó el dibujo identificado como Ultra.

La mesa móvil, los cables, el mando y una manguera pueden superar la silueta publicada. Los 625 mm de envolvente en Y son una hipótesis del proyecto. No sumar los 307 mm de recorrido al fondo nominal sin conocer las posiciones extremas.

| Decisión | Fundamento | Qué puede cambiarla |
|---|---|---|
| Mantener 800 × 800 × 640 mm exteriores de madera | Interior máximo de 764 × 764 × 604. Centrada en X quedan 104,5 mm nominales por lado y bajo el techo plano quedan 183 mm sobre los 421 mm. | Mando, parada, cables, aspiración y acceso para mantenimiento deben caber y funcionar. La holgura lateral por sí sola no garantiza acceso manual. |
| Conservar fondo interior de 764 mm | La hipótesis de 625 deja 70 mm delante y 69 detrás. Con una envolvente de 675 quedarán solo 89 mm a repartir. | Medir extremos cargados con radio real de cables y manguera. Aumentar fondo si no quedan los márgenes requeridos. |
| Mantener zócalo exterior de 115 mm | Retiene viruta y une los dos costados. Altura interior a salvar de 92,5 mm. | Ensayar montaje, carga, sujeción y limpieza. Si obliga a levantar la máquina sobre el borde sin apoyo, prever montaje de la carcasa alrededor de la CNC o frente desmontable. |
| Mantener MDF de 18 y rebajes de 3 mm | Los cuatro paneles de 770 mm apoyan en los costados con 15 mm residuales. Los rebajes facilitan el posicionamiento. | Comprobar tablero real, escuadra, sellado de cantos, uniones y fijación de bisagras. Los ingletes exigen precisión. Si el taller no los reproduce, rediseñar con apoyos rectos y recalcular cortes. |

## Lectura de la zona de trabajo

El verde representa los recorridos nominales XYZ referidos a la mesa centrada. No equivale al tamaño de pieza permitido ni a una altura de material garantizada. El naranja discontinuo en la hoja 05 representa la envolvente de la mesa. El visor la dibuja como sólido translúcido. La longitud de mesa supuesta de 318 mm sale de restar el recorrido Y de 307 mm a la hipótesis de 625 mm. Anchura de mesa de 350 mm y altura de 100 mm también supuestas. El bastidor está centrado en X y en la envolvente Y, con 116 mm delante y 115 detrás de su fondo nominal. Pórtico, motores y husillo son orientativos. No se incluyen mando, cables, aspiración ni accesorios.

En 23 posiciones, la separación mínima observada entre compases y bastidor simplificado fue de 41,5 mm. Con tapa abierta a 110° quedaron 21,05 mm del compás al marco fijo. Revisar con la máquina real. El color verde identifica un volumen de referencia que se mueve con la mesa, no una zona que permanezca inmóvil durante el mecanizado.

## El ángulo no decide por sí solo la visibilidad

Se mantuvieron los 525 mm de subida y se compararon tres perfiles. Y crece desde la cara interior frontal hacia el fondo. Z se mide desde el piso interior. En la franja cubierta por el visor de 5 mm, a Z = 421, la siguiente Y mínima representa el límite geométrico sin reserva adicional.

| Avance exterior | Ángulo sobre la horizontal | Y mínima con visor | Frente libre de techo en proyección exterior | Puntos visibles con hueco centrado | Con margen exterior inferior de 120 mm |
|---|---|---|---|---|---|
| 250 mm | 64,54° | 161,8 mm | 250 mm | 473 de 484 | 484 de 484 |
| 280 mm | 61,93° | 180,9 mm | 280 mm | 473 de 484 | 484 de 484 |
| 300 mm | 60,26° | 193,6 mm | 300 mm | 451 de 484 | 484 de 484 |

Se eligen 280 mm de forma provisional. Frente a 250 se ganan 30 mm de acceso superior en proyección y se conservan las piezas fijas. Frente a 300 se recuperan casi 13 mm de espacio a la altura de referencia. No hay un óptimo demostrado. Si un elemento a Z = 421 requiere una Y límite, incluida la reserva, entre 162 y 181 mm, probar 250. Por debajo de 162, estudiar un frente más vertical o una carcasa más profunda. Verificar la sección a cada altura. No se exige que toda la huella llegue a 421 mm.

El ensayo de [visibilidad](verificar_uso.py) proyecta 121 puntos por postura a través de ambas caras de la abertura de 400 × 300. Se supuso una superficie de trabajo centrada en la caja, a Z = 100 mm. Ojos centrados en X, con pares (distancia al frente interior, altura sobre piso interior) de (450, 800), (600, 700), (350, 900) y (650, 650) mm. Son escenarios exploratorios. No modelan postura real, husillo, mordazas, desplazamiento de la mesa, reflejos ni refracción.

**Cambio del visor.** Bajar el hueco 21,85 mm sobre la pendiente respecto de R02 recuperó la fila delantera de 11 puntos en la cuarta postura. Se mantienen anchura y altura porque aumentarlas no mejora el resultado de esa prueba. En la tapa nueva quedan 180 mm por lado y márgenes exteriores de 120 abajo y 170 arriba. Se conserva el policarbonato de 440 × 340 × 5 con 20 mm de solape. El solape define espacio de montaje. La fijación, dilatación y capacidad de contención deben verificarse por separado.

## Acceso y esfuerzo de apertura

- Recortar la longitud de la tapa de 595 a 590 mm libera 2,5 mm por extremo sobre la pendiente. Se conservan 2 mm por lado. Verificar mecanizado, deformación y compresión del burlete en una muestra. Las juntas abiertas dejan pasar polvo y ruido.
- El eje anterior coincidía con la arista del techo. El nuevo eje de referencia, 6 mm más alto, deja 2 mm entre el cilindro de radio 4 y el techo. No se definieron hojas, tornillos ni perforaciones. La manija sigue centrada en el ancho y baja 10 mm para separarse del visor. Su sólido marca posición, no representa el espacio real para los dedos.
- El [ensayo de giro](ensayo_uso.txt) comprueba 23 posiciones cada 5° hasta 110°. La distancia mínima muestreada es 2 mm respecto de la carcasa y de los cilindros. Este primer cálculo aísla la carcasa y los ejes. La segunda serie del mismo archivo añade los compases, el marco, la junta y la máquina simplificada. Ninguna serie demuestra ausencia de interferencia entre muestras.
- En el perfil de madera, el barrido frontal alcanza unos 318 mm y la altura a 110° unos 1089 mm desde el apoyo exterior. A 110° aún sobresalen unos 132 mm hacia el operador. Comprobar espacio de cabeza, alcance para cerrar y estantes. Si no hay espacio frontal o superior, estudiar una puerta dividida antes de fabricar.
- Con densidades supuestas de 700 kg/m³ para MDF y 1200 para PC, la carcasa completa con visor pesa unos 35,4 kg sin máquina ni herrajes. Verificar banco, apoyo continuo y capacidad de carga. La parte móvil de 4,96 kg produce hasta 14,7 N·m de par gravitatorio en las posiciones probadas y todavía 10,3 N·m a 110°. Requiere retención positiva y control de descenso. El par no dimensiona por sí solo un resorte. Faltan anclajes, brazos de palanca y masa final.

## Condiciones para pasar del prototipo al corte

1. Con la máquina sin mecanizar, registrar posiciones extremas según el procedimiento de su fabricante. Incluir pieza, fijaciones, cableado, manguera y altura máxima real. Presentar una plantilla del perfil con visor y medir la menor separación. Documentar la reserva que exigen movimiento, flexión y tolerancias.
2. Probar una plantilla de la ventana a la altura real del banco. Comprobar herramienta, esquinas de pieza, lectura del mando, cambio de fresa, carga y retirada de viruta desde la postura habitual. Si falla la vista, localizar la obstrucción antes de cambiar la pendiente.
3. Comprobar que sea posible parar la máquina con el cerramiento cerrado y sin alcanzar el interior. Resolver el acceso al mando, la prevención de apertura peligrosa, la retención, el riesgo de atrapamiento y la resistencia de visor, marco y fijaciones. El resguardo requiere una evaluación específica de la aplicación. Véase la [guía de OSHA sobre proyecciones](https://www.osha.gov/etools/woodworking/machine-hazards/flying-chips).
4. Definir el material a mecanizar, captación y paso de servicios. Para madera, priorizar [extracción localizada en el origen](https://www.osha.gov/etools/woodworking/production/wood-dust). Ensayar el recorrido de la manguera y la temperatura en servicio según límites de los equipos. Dejar las perforaciones sin fijar hasta conocer conexiones y radios. Medir ruido antes y después en condiciones iguales. No se estima una reducción en dB.
5. Elegir herrajes, probarlos con carga equivalente sobre un banco de ensayo y volver a comprobar giro, topes, juntas, esfuerzo, retención y fijaciones. Actualizar el modelo y los planos con esas referencias antes de mecanizar.
