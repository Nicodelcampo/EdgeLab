# Zona LuxImb, acercamiento y valle entre dos campanas de volumen: diseño

Estado: DISEÑO fijado el 2026-12-26 antes de ver resultados. Carril EXPLORAR, sólo DESC. REP y HOLDOUT no se miran; sus precios entran sólo como pasado.
Pedido de Nico (notas y cuatro respuestas del 2026-12-26). Quién está obligado a operar: nadie con hora fija; la idea es que el precio cruza rápido un valle de poco volumen y que el desequilibrio de arriba quedó pendiente.

## Regla (compra; la venta es el espejo)
1. **Zona:** OG y VI del detector validado contra NinjaTrader (`lux_imb_series.detect_series`), velas de 1 minuto, por encima del precio. Vive hasta 1.500 velas y muere si el precio la atraviesa entera.
2. **Punto más lejos `P`:** el mínimo desde que nació la zona. **Reversión `Q`:** el máximo desde `P`, que recorrió al menos el 60 % de la distancia de `P` a la zona. Pierna `D = Q − P`, de 10 costos o más.
3. **Se aleja:** se confirma cuando una vela cierra a `r·D` por debajo de `Q` (r = 0,10 y 0,25).
4. **Área de volumen:** alto `D` (de `P` a `Q`), o `2·D` con media pierna de cada lado. Hacia atrás desde la confirmación hasta juntar `N` velas enteras adentro (60, 240 y 960).
5. **Campanas:** perfil de 100 escalones, volumen de cada vela repartido parejo entre su mínimo y su máximo, suavizado al 2,5 % del alto. Dos picos son dos campanas si sus POC están a más del 10 % del alto y el valle queda al 90 % del pico menor o menos. Se toman las dos de más volumen.
6. **Entrada A:** compra límite en el punto de menor volumen entre los dos POC. **Entrada B:** el precio toca la campana lejana (su área de valor, B1, o su POC, B2), después una vela cierra por encima del área de valor (70 %) de la campana cercana, y se compra en la apertura siguiente.
7. **Se cancela** si el precio vuelve a la zona, si pasan 240 velas, si termina la sesión o, en A, si hace un `Q` nuevo (se dibuja otra vez).
8. **Objetivos (10):** zona (la base), mitad de camino, POC cercano, `Q`, borde lejano de la zona, 1,5 veces la distancia, 1R, 2R, 3R y ninguno. **Stops (5):** estructural (A: bajo la campana lejana; B: bajo el mínimo del toque), bajo el área (A) o la campana lejana (B), y 0,25, 0,5 y 1 `D`; nunca menos de 4 costos.
9. Todo plano a las 15:55 de Nueva York; sin entradas desde las 15:30.

Tocar la zona sin atravesarla y quedarse cerca se miden por separado.

## Entrada C, por densidad (pedido de Nico, agregado antes de ver resultados)
Densidad = velas dividido distancia. **Referencia:** velas desde `P` hasta el punto más lejos del alejamiento, dividido el recorrido de ida (`P` a `Q`) más el de vuelta. **Umbral:** las últimas `T` velas (20 o 60), todas posteriores a la confirmación, tienen al menos 4 veces esa densidad, con su rango como distancia. Se entra en la apertura siguiente si el precio está a más de `x·D` de la zona (0,25 o 0,5). Se cancela si el precio vuelve a la zona, hace un `Q` nuevo o pasan 240 velas. No usa el perfil. Stop estructural: bajo el rango de esas `T` velas; «área»: bajo `P`. El resto, igual que A y B, sin el objetivo en el POC.

## Conteo
2 toques × 2 altos × 3 N × 2 r = 24 definiciones; 3 entradas × 5 stops × 10 objetivos = 150 salidas: **3.600 variantes por mercado** en A y B, menos las imposibles (en B el POC cercano ya quedó atrás). La C suma 2 toques × 2 r × 2 T × 2 x × 45 salidas = **720**. Los rasgos de las notas (edad y cantidad de zonas, separación, velas de cada tramo, acercamiento, alejamiento, hora) se miran como cortes aparte, sobre pocas variantes, y se suman al conteo.

## Llenado y costo
Límite y objetivo llenan sólo si el precio los pasa por un tick. Si stop y objetivo caen en la misma vela, vale el stop. En la vela de entrada de A no se cobra el objetivo. Costo completo de `edgelab/costos.py`, también en las entradas límite.

## Controles
- **Valle falso:** la misma operación con la entrada en un punto al azar entre los dos POC.
- **Zona falsa:** todo el proceso con las zonas corridas al azar.
- **Precio al azar:** caminata sin ventaja; el bruto tiene que dar cero o apenas menos.
- **Ticks reales** (agosto 2025 a julio 2026, meses DESC): perfil verdadero contra el repartido, y la operación rehecha tick por tick.

## Qué se considera pista
Bruto de 2 costos o más, neto positivo, mejor que las dos falsas, meseta en las variantes vecinas, más de un mercado o período, y 4 operaciones o más por mes. El máximo de la búsqueda se compara con el máximo de los controles. **Refuta la idea:** bruto menor que el costo o igual al de las falsas.

## Segunda vuelta: mecanismo más confiable (pedido de Nico, después de ver la primera)
Fijado antes de correrla, pero **después** de ver que en M1 el bruto no paga el costo. No usa las zonas falsas para aprobar ni descartar.
1. **Deriva pura:** cuánto se mueve a favor a 5, 15, 30, 60 y 120 minutos de la entrada, sin stop ni objetivo.
2. **Velas de 5 y 15 minutos**, con las mismas 4.320 variantes: piernas más grandes contra el mismo costo. En 15 minutos la salida es a las 15:45.
3. **Selector:** regresión penalizada con todos los rasgos de las notas partidos en cinco tramos, juntando mercados. Se entrena sin el grupo de años que se juzga (cinco grupos seguidos) y se opera el 20 % y el 10 % mejor. Stop 1 `D`; objetivos zona y ninguno. Pasa si el neto fuera de los años de entrenamiento es positivo con t de 2 o más, y en más de la mitad de los mercados.

## Antecedentes que juegan en contra
La zona Lux como objetivo dio +1,5 puntos de acierto y 0,001 a 0,002 rangos brutos contra 0,022 de costo (`lux_hft_25_20261222`); el nodo de volumen después del impulso no agregó. Lo nuevo es entrar en el valle y la confirmación entre campanas.

K68: excluye — ningún tramo de velas cruza un cambio de contrato.
