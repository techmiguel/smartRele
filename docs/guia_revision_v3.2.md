# Guía de revisión de la placa v3.2, por bloques funcionales

Proyecto: `smartRele-v3.2/rele-esp12f.kicad_pro` (rama `v3.2-fridge`, commit `fef1e07`).

**Cómo usarla:**
- Abre el esquemático y el PCB.
- En el PCB, las coordenadas que se citan son las de KiCad, en mm, las de la barra de estado: X de 100 a 166,5 e Y de 93 a 156,5.
- Para localizar una pieza, pulsa `Ctrl+F` y escribe la referencia.
- Para ver solo una red, haz clic en una pista y pulsa `` ` `` (resaltar red).
- Para ver la cara inferior: `Ver → Voltear vista del tablero`.

Cada bloque tiene cuatro partes:
- **Qué mirar:** dónde está en KiCad.
- **Decisiones:** qué se eligió y por qué.
- **Implicaciones:** qué consecuencias tiene.
- **Comprueba tú:** lo que debes verificar con tus ojos y aprender a ver.

---

## Bloque 0. Visión general y reglas de aislamiento

**Qué mirar**
- `Archivo → Configuración de la placa → Reglas personalizadas` (el archivo `rele-esp12f.kicad_dru`).
- `Clases de red`: la clase `MAINS` agrupa L_IN, L_OUT, L_F, N, OPTO_R, OPTO_A y SNUB.

**Decisiones**

| Regla | Valor | Por qué |
|---|---|---|
| Red → baja tensión | 4 mm | Distancia en aire y de fuga para 120 VAC (aislamiento funcional reforzado con margen). Es lo que separa a una persona que toca el USB-serie de la red. |
| Red ↔ red | 2 mm | Entre L y N basta aislamiento funcional; 2 mm evitan arcos con los picos que deja pasar el varistor. |
| Zonas de baja tensión → red | 4,5 mm | Añadida en esta revisión. KiCad rellenaba la zona GND justo a 4,00 mm de R11, y la tolerancia del grabado podía comerse el mínimo. Las zonas llevan 0,5 mm de margen; las pistas y los pads siguen a 4 mm. |
| L_IN ↔ L_OUT, creepage | 3 mm | Entrada y salida del relé. Lo consiguen las ranuras de aislamiento (bloque 3). |
| Red → borde y ranuras | 0,5 mm | El fresado tiene tolerancia; el cobre de red no debe quedar expuesto en el canto. |
| OPTO_A ↔ N | 0,5 mm | Única excepción. Los pines 1 y 2 de U3 están a 0,76 mm por el propio encapsulado. Entre ellos hay, como mucho, 1,2 V, porque el LED y D4 los fijan. |

**Implicaciones**
- La placa queda dividida en dos mundos: la **zona de red** (izquierda y abajo) y la **zona de baja tensión** (derecha y arriba). Ninguna pista cruza de una a otra.
- El único puente entre ambos mundos son dos piezas aisladas por dentro:
  - **PS1**, el transformador de la fuente;
  - **U3**, el optoacoplador (5000 Vrms y más de 7,62 mm de línea de fuga, según su datasheet).
- La bobina de K1 y sus contactos también están aislados entre sí: 8 mm según Omron, con aislamiento reforzado.

**Comprueba tú**
- Activa la vista de zonas rellenas y resalta GND. El rellenado se detiene lejos de cualquier pista de red.
- Mide con la regla (`Ctrl+Shift+M`) entre el pin 1 de U3 (X 125,7, Y 95,5) y la zona GND. Debe dar unos 4,5 mm.

---

## Bloque 1. Entrada de red y protección (J1, F1, RV1)

**Qué mirar**
- **J1**, borna de 3 polos con paso de 5,08 mm (X 103, Y 149): N, L_OUT y L_IN. En v3.2 bajó 5 mm con el borde de la placa para dejar sitio al snubber.
- **F1**, fusible T1A lento (X 117,5, Y 126,6). Es el valor que recomienda Hi-Link para el HLK-PM01 (1 A/250 VAC, lento).
- **RV1**, varistor 07D221K (X 109, Y 126,6).
- Red L_IN → F1 → L_F, y red N.

**Decisiones**
- **F1 protege solo la fuente, no la carga.** La corriente del compresor va de L_IN al relé sin pasar por F1:
  - Un fusible en la placa no tendría poder de corte para un cortocircuito de red, que pueden ser kA.
  - Por eso el README exige un **magnetotérmico ≤ 10 A aguas arriba**, dedicado a esta salida.
- **F1 es de acción lenta (T)** porque el HLK-PM01 tiene un pico de arranque al cargar su condensador. Uno rápido se fundiría al enchufar.
- **RV1 va después de F1.** Si un pico de red destruye el varistor en cortocircuito, F1 se funde y aísla el fallo, en lugar de quemar la pista o el magnetotérmico.
- **RV1 es de 220 V nominales** (tensión a 1 mA). Para una red de 120 VAC, el pico es 170 V. El varistor no conduce en servicio normal y recorta los picos a unos 360 V.

**Implicaciones**
- **La placa solo sirve para 110–120 VAC.** A 230 VAC el pico es 325 V y RV1 conduciría continuamente: se calentaría, se rompería y fundiría F1.
- Para 230 V habría que cambiar como mínimo:
  - RV1 por un 07D471K;
  - R10/R11 por resistencias de más tensión.

  Eso sería otra variante; esta no.
- J1 está homologado para 18 A, más que la carga. No es el límite.
- **F1 frente al pico de arranque de PS1** ([datasheets en el README](../README.md#documentation)): F1 funde con 2,34 A²s; la HLK-PM01 pide ≤ 10 A al enchufar. Suponiendo 2 ms (Hi-Link no da la duración), el pulso son unos 0,2 A²s, el 8,5 % de lo que funde F1. Hi-Link recomienda 1 A lento; 0,5 A también sirve y protege mejor la fuente.

**Comprueba tú**
- Sigue con el resaltado de red el camino L_IN: debe ir de J1 a K1 por pistas anchas, y de L_IN a F1 por una pista más fina, la de alimentación.
- Comprueba que la serigrafía de J1 indica bien N / OUT / L.

---

## Bloque 2. Fuente de alimentación (PS1, U1 y condensadores)

**Qué mirar**
- **PS1**, HLK-PM01 (X 104, Y 109,5): entrada L_F/N, salida +5V/GND.
- **C1** (220 µF THT), **C2** (22 µF) y **C3** (100 nF) en +5V.
- **U1**, AMS1117-3.3 (X 144, Y 126): de +5V a +3V3.
- **C4** (22 µF), **C9** (10 µF), **C5** y **C6** (100 nF) en +3V3.

**Decisiones**
- **El HLK-PM01 es un módulo aislado certificado.** Da 5 V y 0,6 A, más que suficiente:
  - bobina del relé, 80 mA;
  - ESP-12F, picos de unos 400 mA al calibrar el RF;
  - LEDs, unos pocos mA.
- **C1 de 220 µF** cubre los picos de transmisión Wi-Fi para que +5V no se hunda. Es un electrolítico THT Nippon Chemi-Con KYA de 16 V y 5000 h a 105 °C (C2972622): unos 12 años a 60 °C dentro de la caja. El anterior era de 2000 h y duraba unos 5 años. Se descartó un polímero porque Hi-Link pide electrolítico de aluminio a la salida del HLK-PM01. Hi-Link recomienda 100–220 µF a la salida del HLK-PM01; los 470 µF de antes quedaban por encima y podían entorpecer su arranque o su detección de sobrecarga.
- **AMS1117:** se cae unos 1,1 V, así que 5 V bastan para dar 3,3 V. A 0,3 A medios disipa (5 − 3,3) × 0,3 ≈ 0,5 W, lo que justifica el encapsulado SOT-223 con su pestaña de cobre.

**Implicaciones**
- El revisor señaló que el AMS1117 está pensado para un condensador de tántalo a la salida (cierta ESR). Con solo cerámicos, en algunos fabricantes puede oscilar.
  - Se dejó así porque la v3.1 fabricada funciona.
  - Cuando tengas la placa, mira +3V3 con el osciloscopio: no debe haber oscilación.
- PS1 está en la zona de red por su entrada, y su salida ya es baja tensión. Por eso queda justo en la frontera.

**Comprueba tú**
- Cada condensador de 100 nF debe estar pegado al pin que desacopla; C5, por ejemplo, junto a la alimentación del ESP-12F.
- La pestaña del AMS1117 (pin 2 = salida) tiene cobre debajo para disipar.

---

## Bloque 3. Camino de potencia y relé (K1)

**Qué mirar**
- **K1**, Omron G5RL-1A-E-HR DC5 (X 143,4, Y 133,6).
- Redes **L_IN** y **L_OUT**: pistas de 2,5 mm, duplicadas en F.Cu y B.Cu.

**Decisiones**
- **Variante HR (High Inrush):** contactos preparados para picos de arranque. Es la clave para un compresor.
- **Pistas de 2,5 mm en las dos caras**, con cobre de 35 µm:
  - Para 10 A dan unos 12 °C de calentamiento (IPC-2221).
  - Por eso la placa se especifica a **10 A** aunque el relé aguante 16 A.
- **8 mm entre la bobina y los contactos**, por diseño del relé: aislamiento reforzado. La baja tensión, que mueve la bobina, nunca queda a menos de eso de la red.

**Valores nominales del relé** ([datasheet de Omron](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5rl.pdf)):

| Ensayo | Valor | Maniobras |
|---|---|---|
| Resistiva, cos φ = 1, 85 °C | 16 A, 250 VAC | 15.000 |
| Pico de arranque (HR) | 100 A de pico, 10 A rms en régimen, 240 VAC, 85 °C | 50.000 |
| Motor (UL) | 1/2 HP a 120 VAC, 40 °C | 6.000 |
| Motor (UL) | 60 A de rotor bloqueado / 10 A a plena carga (LRA/FLA), 250 VAC | 6.000 |
| Bobina | 5 V, 80 mA, 62,5 Ω; cierra al 70 % y suelta al 10 % | — |

**Implicaciones**
- **El límite de la placa son 10 A, impuestos por las pistas, no por el relé.**
- Para un motor, el límite práctico es la homologación UL: **≤ 1/2 HP a 120 VAC**, es decir, unos 10 A en marcha y ≤ 60 A de arranque.
- 6.000 maniobras con motor es poco, y por eso el firmware limita los arranques:
  - a 6 por hora;
  - con un mínimo de 5 minutos apagado entre uno y otro.

**Comprueba tú**
- Resalta L_IN y L_OUT y verifica que existen en las dos capas, unidas por vías.
- Mira que nada de baja tensión pasa entre los pines de contacto y los de bobina de K1.

### Snubber en paralelo con la carga (R13 + C10, nuevo en v3.2)

**Qué mirar**
- **R13**, 100 Ω 2512 1 W, cara superior (X 106,55, Y 132,5), con su pad 1 sobre la pista N.
- **C10**, 100 nF X2 310 VAC de película, THT, vertical (pads en X 113,3, Y 131 y 138,5); el pad 2 cae sobre la pista L_OUT.
- Circuito: N → R13 → SNUB → C10 → L_OUT, es decir, en paralelo con la carga (el compresor).
- L_OUT va ahora de la columna de contactos de K1 por Y 138,5 hasta J1. Antes iba por Y 133,6 y ocupaba la franja junto a la pista N.

**Decisiones**
- **Para qué sirve:** el compresor es una carga inductiva. Al abrir el contacto, su corriente no puede cortarse de golpe; sin snubber salta un arco que erosiona el contacto y genera ruido. Con el snubber en paralelo con la carga, esa corriente sigue circulando un instante por C10 y la tensión en el contacto sube despacio.
- **En la carga y no en el contacto:** con el relé abierto, el snubber no tiene tensión, así que a la carga no le llega nada (en paralelo con el contacto pasaban unos 4,5 mA). Además, así nada puentea el contacto abierto, y las ranuras separan de verdad entrada y salida.
- **C10 es X2:** es la clase de condensador pensada para ir conectada a la red; si falla, falla en abierto. Es THT porque JLCPCB no tiene X2 en SMD.
- **R13 limita la carga de C10 al cerrar el contacto:** unos 1,7 A de pico y 1,4 mJ, muy por debajo de lo que admite una 2512 (500 V de sobrecarga).
- **SNUB está en la clase MAINS:** medido ≥ 2,50 mm a las demás redes de red y ≥ 4,5 mm a las zonas de baja tensión.

**Implicaciones**
- Con el relé cerrado pasan unos 4,5 mA por el snubber a 120 V (la reactancia de 100 nF a 60 Hz es de 26,5 kΩ): 2 mW en R13.
- Con el relé abierto, la salida queda sin tensión (lo que siempre hay que comprobar con un comprobador antes de tocar la carga).

**Comprueba tú**
- Resalta la red SNUB: debe unir solo R13 pad 2 y C10 pad 1, por la cara superior.
- Resalta N: el pad 1 de R13 queda encima de la pista N que sube desde J1.

### Ranuras de aislamiento entre entrada y salida (nuevo en v3.2)

**Qué mirar** (capa Edge.Cuts)
- Dos ranuras de 1 mm a los lados del pin OUT de J1: X 105,9 (N | OUT) y X 110,8 (OUT | L), de Y ≈ 141–152,6.
- Una entre las dos columnas de contactos de K1, X 121, de Y 130,2 a 146,9: a un lado NO (L_OUT), al otro COM (L_IN).

**Decisiones**
- **Por qué ranuras:** la distancia que cuenta para la fuga superficial (creepage) es el camino por la superficie de la placa. Con polvo, humedad o el hollín que deja el arco del relé, esa superficie puede llegar a conducir. Una ranura obliga a que el camino la rodee y lo alarga sin tener que separar las piezas.
- **Resultado:** entre L_IN y L_OUT el camino más corto pasa de 2,25 mm a 3,0 mm. Ahora lo impone una regla de DRC de creepage (≥ 3 mm). El límite que queda está encima de la ranura de K1, donde pasa la pista L_IN que alimenta F1.
- Las ranuras no llegan al borde: se dejan 1,4 mm de FR-4 para que la zona de J1 no pierda rigidez al apretar los tornillos.

**Implicaciones**
- Como el snubber va en la carga, nada puentea el contacto abierto: con el relé abierto, entrada y salida quedan separadas por el aire del contacto y por estas ranuras.
- La serigrafía de J1 y K1 que cruza las ranuras la recorta el fabricante (avisos silk_edge_clearance).

**Comprueba tú**
- Activa la vista 3D (`Alt+3`) y mira las ranuras atravesando la placa junto a J1 y bajo K1.
- Rodea con la regla la ranura de K1, desde la pista L_OUT hasta la pista L_IN: debe dar ≥ 3 mm.

---

## Bloque 4. Driver del relé (Q1, D1, R6, R7, D2, R8)

**Qué mirar**
- **Q1**, SS8050 NPN (X 153, Y 135,9).
- **R6**, 1 kΩ de base; **R7**, 10 kΩ de base a GND.
- **D1**, 1N4148W, el diodo de rueda libre sobre la bobina.
- **D2** (LED rojo) con **R8** (1 kΩ), en /RELAY.

**Decisiones**
- **GPIO5 → R6 → base:**
  - Ib = (3,3 − 0,7) / 1 k ≈ 2,6 mA.
  - La bobina pide 80 mA, así que hacen falta β ≥ 31. El SS8050 tiene un hFE de 200–350: saturación garantizada, con Vce ≈ 0,2 V.
- **R7 a GND:** durante el arranque y el reset el GPIO flota. R7 mantiene la base a 0 V, y así **el relé nunca se cierra solo al encender**. Para un compresor esto es seguridad, no un adorno.
- **D1:** al abrir la bobina, su inductancia genera un pico de tensión inversa que destruiría Q1. D1 lo descarga.
- **D2 en /RELAY:** se enciende cuando el ESP manda cerrar, con (3,3 − 2,0) / 1 k ≈ 1,3 mA.

**Implicaciones**
- D2 indica la **orden** del ESP, no el estado real del contacto. Un contacto soldado no se vería en el LED.

**Comprueba tú**
- La banda del cátodo de D1 va hacia +5V (es inverso a la bobina).
- R7 está cerca de Q1. Q1 está cerca de K1, para que el lazo de la bobina sea corto.

---

## Bloque 5. ESP-12F, arranque y programación (U2, R1–R5, C7, C8, SW1, SW2, J3, D3, R9)

**Qué mirar**
- **U2**, ESP-12F (X 154, Y 110), con la antena sobre el recorte de la esquina superior derecha.
- Resistencias de arranque:
  - **R3**: GPIO0 a +3V3;
  - **R4**: GPIO2 a +3V3;
  - **R5**: GPIO15 a GND.
- **R1/C7** en EN; **R2/C8** en RST.
- **SW1** (GPIO0) y **SW2** (RST). **J3**, conector 2×3 de programación.
- **D3** (LED azul, Vf 2,6–2,9 V) con **R9** (100 Ω), en GPIO4: 4–7 mA. Con 220 Ω quedaba en 2 mA o menos y podía verse muy tenue.

**Decisiones**
- **Pines de arranque:** el ESP8266 lee GPIO0, GPIO2 y GPIO15 al arrancar. Para ejecutar desde la flash tienen que estar así: GPIO0 = 1, GPIO2 = 1, GPIO15 = 0. Si alguno está mal, la placa no arranca.
- Por eso el relé (GPIO5), el LED (GPIO4) y el sensor nuevo (GPIO14) van en **pines que no son de arranque**.
- **Recorte bajo la antena:** sin cobre ni FR-4 debajo, como recomienda Espressif. El cobre debajo desafina la antena y reduce el alcance.
- **SW1 = GPIO0:**
  - pulsado durante el reset → modo de programación;
  - pulsación corta en marcha → punto de acceso para configurar.
- **J3 lleva 5 V, no 3,3 V,** para que el adaptador USB-serie alimente la placa a través del regulador. **Solo se usa con la red desconectada**: J3 es baja tensión, pero si la red está conectada y algo falla, tu PC queda en riesgo.

**Implicaciones**
- El revisor señaló que R1/C7 y R2/C8 son iguales (τ = 1 ms), así que EN y RST suben a la vez. El datasheet pide 0,1 ms de retardo entre ellos. Funciona en la v3.1, pero fuera de especificación estricta.

**Comprueba tú**
- La zona del recorte de la antena no tiene cobre en ninguna capa.
- GPIO14 (pad 5 de U2) lleva la red /MAINS_SENSE, que sube por F.Cu hasta U3, C11 y R12 en la franja superior.

---

## Bloque 6. Sensor de pérdida de red (nuevo en v3.2, franja superior)

**Qué mirar** (franja de 7 mm sobre PS1, cara superior)
- **R10** (X 106) y **R11** (X 115), 47 kΩ en 2512, en Y 96,75.
- **D4**, 1N4148W (X 122, Y 97,1).
- **U3**, EL817 (X 130,5, Y 96,75): pines 1–2 (red) a la izquierda, 3–4 (baja tensión) a la derecha.
- **R12**, 10 kΩ (X 143,4, Y 96,3), sobre el pin 8 de U2.
- **C11**, 10 nF 0603 (X 138, Y 96,3), entre MAINS_SENSE y GND, junto al pin 4 de U3.
- El circuito: L_F → R10 → R11 → LED de U3 → N. D4 va en antiparalelo con el LED. El transistor de U3 tira de GPIO14 a GND; R12 hace de pull-up a 3,3 V.

**Decisiones**
- **Para qué sirve:**
  - Ante un corte corto de luz, de pocos cientos de ms, el HLK-PM01 aguanta con sus condensadores y el ESP no se reinicia.
  - El compresor se para, pero al volver la luz el relé sigue cerrado y el motor intenta arrancar **contra la presión del gas**: no puede, se queda con el rotor bloqueado, consume la corriente de arranque varios segundos y se calienta.
  - El sensor detecta el corte en 50 ms como máximo, abre el relé y fuerza 5 minutos de espera para que se igualen las presiones.
- **Dos resistencias en serie:** cada una aguanta 200 V. En serie suman 400 V, y ante un pico recortado por RV1 a unos 360 V les tocan unos 180 V a cada una. Una 1206 se descartó porque la separación entre sus pads (1,8 mm) es menor que los 2 mm de la regla red ↔ red.
- **Corriente por el LED:**
  - pico de 170 V / 94 kΩ ≈ 1,8 mA, y unos 93 mW por resistencia a 132 VAC (bien por debajo de 1 W);
  - con un CTR mínimo del 200 % (rango C) y la caída a baja corriente, el transistor puede dar unos 2 mA;
  - para tirar R12 a nivel bajo basta con 0,33 mA: margen de unas 6 veces.
- **C11, filtro de la salida:** el ruido de conmutar el relé o el compresor puede crear flancos falsos en GPIO14. Con R12 forma un filtro de 100 µs: elimina picos de microsegundos y deja intactos los pulsos de red, que duran milisegundos (el EL817 conmuta en ≤ 18 µs). Sin él, un flanco falso durante un corte real retrasaría la detección.
- **D4:** en el semiciclo negativo, el LED vería −170 V. D4 conduce y lo limita a unos −0,7 V; el LED aguanta 6 V en inverso.
- **Franja superior:** el bloque estuvo en la cara inferior, pero el montaje a doble cara encarecía el pedido. Desde el 2026-12-12 va en una franja de 7 mm añadida sobre PS1, respetando las mismas reglas de 4 mm y 2 mm.

**Implicaciones**
- Con un pulso por ciclo, el firmware declara corte tras 40 ms sin pulsos (unos 2,4 ciclos a 60 Hz). Lo comprueba cada 10 ms, así que el relé abre entre 41 y 50 ms después del último pulso (test nativo `test_mains`). Los cortes más cortos se ignoran, por ejemplo la conmutación red ↔ inversor.
- En una placa v3.1 sin sensor, el firmware detecta que no llegan pulsos y lo da por ausente. La guarda de tiempos sigue funcionando.
- **Rotación en JLCPCB:** U3 va a 0° en el CPL, cara superior. Se comprueba en el visor (bloque 8).

**Comprueba tú**
- Pin 1 de U3 en (125,7, 95,5), junto a D4. La banda del cátodo de D4 queda en el pad de arriba, hacia U3 pin 1.
- L_F llega a R10 por F.Cu desde el pin 1 de PS1; N sube por B.Cu y pasa a F.Cu en la vía de (120,5, 100,3).
- La zona GND queda a ≥ 4,5 mm de R10, R11, D4 y los pines 1–2 de U3 (medido: 4,50 mm).

---

## Bloque 6b. Sensor de corriente de carga (nuevo en v3.2, cara superior bajo K1)

**Qué mirar**
- **U4**, ACS724KMATR-20AB-T (X 128,65, Y 150,1), SOIC-16 ancho. Primario **invertido a propósito**: pines 1–4 (IP+) a L_IN, hacia K1 y F1; pines 5–8 (IP−) a L_LINE, que viene del borne L de J1. En la cara superior el encapsulado queda en espejo, y así se conserva el recorrido de corriente revisado. El firmware usa el RMS, así que el signo no importa.
- **C12** 100 nF junto al pin 10 (VCC). **R14** 47k, **R15** 10k y **C13** 10 nF en la franja superior, junto al pin TOUT del ESP-12F (X 150–154, Y 97,5).

**Por qué no molesta a la carga ni al arranque del compresor**
- Está **en serie** con la fase, pero el primario es una pieza de cobre de 0,85 mΩ: 8,5 mV y 85 mW a 10 A. Admite 60 A continuos, así que el pico de arranque (35–55 A durante décimas de segundo) solo cuesta unos milivoltios.
- Mide por efecto Hall: el lado de señal está aislado del primario dentro del encapsulado (4,8 kVrms, 8,2 mm de fuga entre los pines 1–8 y 9–16).

**Límites**
- Rango ±20 A: el pico de arranque satura, así que solo se mide la corriente en marcha.
- No mide tensión: la potencia es aparente, a la tensión nominal elegida en *Ajustes* (120 V por defecto, o 230 V; desde el firmware 1.6.4). Ese ajuste solo cambia la potencia mostrada: no hace apta la placa para 230 VAC. La real del compresor es menor (factor de potencia 0,7–0,9).
- Escala nominal (±5 %): compárala con una pinza amperimétrica en el banco.

**Cobre del primario**
- Zonas macizas de L_LINE (pines 5–8, unida al pad L de J1) y L_IN (pines 1–4) en las dos caras, con vías. Allegro da 60 A continuos medidos con 1500 mm² de cobre de 4 oz; aquí hay unos 241 mm² de 1 oz. Basta porque el compresor consume 4–5 A en marcha y el pico de arranque dura menos de 1 s.

**Regla especial**
- L_LINE ↔ L_IN a 0,2 mm: son los dos extremos del primario, a milivoltios. Los pines 4 y 5 de U4 están a 0,67 mm por el encapsulado.

---

## Bloque 7. Firmware que usa el hardware (resumen)

| Protección | Qué hace | Por qué |
|---|---|---|
| Tiempo mínimo apagado | 5 min tras cualquier apagado antes de volver a arrancar | Iguala las presiones del circuito frigorífico; el motor arranca sin carga |
| Retardo al volver la luz | 5 min tras el arranque o un corte (+ 10 s de tensión estable) | Igual, tras un corte |
| Tiempo mínimo encendido | 2 min en las órdenes automáticas | Evita ciclos cortos que calientan el motor y gastan el relé |
| Máximo de arranques | 6 por hora | Vida del relé (6.000 maniobras UL con motor) y del motor |
| Detección de corte | Abre el relé en ≤ 50 ms desde un temporizador de 10 ms, sin depender del bucle principal | No rearrancar contra presión |
| Corriente (firmware 1.6) | Una lectura del ADC cada 23 ms con un temporizador (sin ráfagas, para no perturbar el Wi-Fi) y RMS cada 2,3 s; API `load` y web. Atasco: > 14 A durante 4 s ⇒ abre. Sobrecarga: > 12 A durante 60 s. Contacto soldado: corriente con el relé abierto ⇒ alarma. Apagado automático: espera hasta 15 min a que pare el compresor | Rotor bloqueado sin disparo térmico, sobrecargas y desgaste de contactos. U4 satura a ±20 A, por eso el umbral de atasco es 14 A |

Una orden que viola un tiempo **se aplaza, no se pierde**. Ninguna orden, ni de la web ni de LoadPilot, se salta la guarda.

---

## Bloque 8. Fabricación (BOM, CPL y gerbers)

**Qué mirar**
- `fabrication/BOM_JLCPCB.csv`, `CPL_JLCPCB.csv` y `gerbers_JLCPCB.zip`.

**Decisiones**
- **El CPL usa el centro de los pads**, que es la convención de JLCPCB, no el centro del cuerpo. En U2 y K1 son distintos.
- **Una sola cara:** todas las piezas van arriba; ya no hace falta convertir rotaciones de la cara inferior.
- **Rotación del CPL = rotación de KiCad**, salvo K1 (270° en KiCad, 180° en el CPL, corregido en el visor en la v3.1). Las placas v3.1 llegaron bien montadas con esa regla.
- **Por qué no se usa la huella EasyEDA:** un revisor emparejó los pads de cada huella KiCad con la huella EasyEDA del código LCSC (el método de `pcb_v5/scripts/jlc_cpl_corrections.py`). Ese método pedía girar U2, Q1, U1 y J3, que en la v3.1 se montaron bien sin girar. Por tanto, aquí no es fiable, y U4 se queda a 0° como el resto de huellas estándar de KiCad. Se confirma en el visor.

**Comprueba tú, en el pedido**
1. Visor (cara superior):
   - el punto de pin 1 de U3 debe caer en el pad de arriba a la izquierda, junto a D4;
   - el cátodo de D4 debe quedar arriba, hacia U3 pin 1;
   - el pin 1 de U4 (marca del encapsulado) debe caer en el pad de arriba a la izquierda, junto a K1;
2. Marca **Confirm Parts Placement**.
3. Cada línea del BOM debe tener una pieza seleccionada, con stock.

---

## Resumen: para qué cargas sirve la placa

| Parámetro | Valor | Límite que lo fija |
|---|---|---|
| Tensión de red | **110–120 VAC, 50/60 Hz** (no 230 V) | RV1 07D221K y R10/R11 de 200 V |
| Carga resistiva | **≤ 10 A** (1,2 kW a 120 V) | Pistas de 2,5 mm × 2 (IPC-2221, unos 12 °C) |
| Motor o compresor | **≤ 1/2 HP a 120 VAC**: ≤ 10 A en marcha y ≤ 60 A de rotor bloqueado | Homologación UL de K1 |
| Pico de arranque | hasta 100 A de pico | K1 HR |
| Protección aguas arriba | Magnetotérmico **≤ 10 A** dedicado | F1 solo protege la fuente |
| No previsto | Cargas de 230 V; más de 10 A continuos; aislamiento reforzado de la salida (el relé abre la fase, no el neutro) | — |
