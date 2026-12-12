# RUPTURA3H-REGIMEN: la ruptura de 3 h de USDJPY leída como ventaja de régimen — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas (R2, R3, R4) en la familia `RUPTURA3H_REGIMEN` (campaña `RUPTURA3H_REGIMEN_20261212`), más una
lectura descriptiva de estabilidad (R1) que no es hipótesis. Etapa EF2 (sólo DESC).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/profundizar-rupturas-ath-20261212` (PR 234). Escrito y committeado antes de correr nada sobre datos reales.
Pedido: Nico, 2026-12-12, sobre el resultado de RUPTURAS-HISTORIA («Ya llegamos a la conclusion de que no necesariamente un edge tiene que
haber funcionado siempre»), con la nota del coordinador: seguir la ruptura como ventaja de régimen vigente desde 2016–2018; medir qué tan
estable es dentro del régimen (por año, sin un tramo que cargue todo), qué condición explica el cambio si la hay, y una regla de corte para
cuando el régimen termine; todo en DESC, sin abrir REP salvo que algo pase.
Definición congelada: la regla es la de `tools/rupturas_historia_motor.py` (`ruptura_dia`, `correr_ruptura`, sin cambios); lo nuevo está
en `tools/ruptura3h_regimen_motor.py` y `tools/kaggle_ruptura3h_regimen_20261212.py`, tests `tests/research/test_ruptura3h_regimen_motor.py`,
todo en el mismo commit que este pre-registro.

## Qué se mide
Operaciones: RUPTURA3H en USDJPY, días DESC de A5 desde 2003-05-05 hasta 2026-07-31 (lo mismo que C1 + CTRL de RUPTURAS-HISTORIA), con el
costo de ese pre-registro: spread estimado 1,0 pip antes de 2016-01-01 y 0,5 pip desde ahí (adverso 2,0 y 1,0), comisión y desliz 1,2 pip
(adverso 1,95). Unidad: R = ancho del rango.
- **R1 Estabilidad (descriptiva, no cuenta).** Por año calendario: operaciones, meses DESC, R neto por operación y por mes, peso del año en
  el R total y media mensual del resto sin ese año. Resumen desde 2016 y desde 2018: años con R por mes > 0, peso máximo de un año y la
  menor media mensual al sacar un año. Criterio de «estable dentro del régimen» (fijado ahora): desde 2018, al menos 70 % de los años
  positivos, ningún año con más del 50 % del R total y la media mensual sigue > 0 al sacar cualquier año.
- **R2 Regla de corte por desempeño propio (cuenta).** Se opera el mes DESC m sólo si la suma del R neto de los 12 meses DESC anteriores es
  > 0 (K = 12 fijado ahora; K = 6 y 24 se publican como diagnóstico, no se eligen). Se evalúa en toda la historia 2003–2026: es la
  forma operable de «ventaja de régimen»: si el régimen existe, la regla tenía que apagarse en los años malos y prenderse en los buenos sin
  saber cuáles eran. Se publica qué meses de 2016+ habría apagado.
- **R3 Condición de mercado: tendencia (cuenta).** Eficiencia de tendencia de USDJPY a 60 días DESC (|c[t−1] − c[t−61]| / suma de |Δc|,
  con cierres de días anteriores), como percentil expansivo (sólo el pasado, mínimo 250 valores). Estado alto = percentil > 0,5.
- **R4 Condición de mercado: volatilidad (cuenta).** Desvío de los retornos logarítmicos diarios de los 60 días DESC anteriores, como
  percentil expansivo igual que R3.

## Justificación económica
Las rupturas de rango ganan cuando hay flujos que persisten después de romper (stops que disparan y posiciones que se reacomodan, Osler
2005) y pierden cuando el par vuelve al rango (reversión, intervenciones). En USDJPY eso depende del régimen de política: con la BoJ
fijando la curva (desde 2016) y el diferencial de tasas abierto desde 2022, el yen tuvo tendencias largas. Si la ventaja es de régimen,
(a) su propio desempeño reciente debería anticiparla, porque los regímenes duran años, y (b) una medida de tendencia o de volatilidad
del par debería separar días buenos de malos también antes de 2016, cuando la regla perdía.

## Cómo podría refutarse
- R1: si desde 2018 un solo año pesa más de la mitad o sacar un año deja la media ≤ 0, la «ventaja de régimen» es un tramo, no un régimen.
- R2: si el filtro de 12 meses no le gana a prender meses al azar (p_filtro > 0,05) o su serie filtrada no es > 0, el régimen no se
  puede detectar a tiempo con el propio desempeño y no sirve como regla de corte.
- R3/R4: si la diferencia de R entre días de estado alto y bajo no es positiva en las dos eras, el estado no explica el cambio.

## Decisión (antes de mirar)
- R2 gana si p_neto ≤ 0,05 (t de una cola sobre la serie mensual filtrada, meses apagados = 0) y p_filtro ≤ 0,05 (2000 máscaras al azar
  con la misma cantidad de meses prendidos, entre los meses con 12 previos), y la serie filtrada con costo adverso es > 0. p = máx de los dos.
- R3 y R4 ganan si p ≤ 0,05 en la diferencia media(R diario | alto) − media(R diario | bajo) contra 2000 corrimientos circulares de la
  serie de estados (conserva su persistencia), la diferencia es > 0 en 2003–2015 y en 2016+ por separado, y el R neto por operación en
  estado alto de 2003–2015 es > 0 (el estado tiene que rescatar la era mala, no sólo ordenar la buena).
- Multiplicidad: BH q 0,10 sobre las 3. Semilla 20261213.
- Pasa en DESC: gana y sobrevive a BH. Una que pasa queda pre-registrada para su REP sin leerla y se le avisa a Nico antes de abrirla.
  Ninguna otra cosa se abre: el HOLDOUT A5 sigue cerrado.
- Una que no pasa: NO_CONFIRMA si su efecto es ≤ 0; SIN_POTENCIA si es > 0 sin llegar.
- Regla de corte recomendada para el forward, sea cual sea el resultado: se publica el desempeño histórico del filtro de 12 meses
  (meses apagados, R evitado) como insumo para el e-proceso del forward; no se elige otro K por mejor resultado.

## Datos
Cuaderno privado de Kaggle de la cuenta principal (`nicolasbuttaro`), sin internet, sobre `nicolasbuttaro/edgelab-sqx-m1`
(USDJPY_M1_dukas). El script lo genera `tools/kaggle_ruptura3h_regimen_20261212.py` con los días DESC de A5 embebidos como tramos; filtra
cada bloque de la CSV por esa lista antes de convertir precios y verifica con `assert` que no quedó otro día. Nunca se lee REP, EMBARGO,
el HOLDOUT ni nada desde la sesión 2026-10-01. Las ventanas de 12 meses y de 60 días saltan los meses que no son DESC (en el forward
correrían sobre meses seguidos): es una diferencia declarada. A la nube de Duet sólo vuelven números agregados del registro.
K68: no aplica — CFD al contado de Dukascopy.

Antecedentes: `docs/research/rupturas_historia_20261212/RESULTADO.md` (C1 −0,028 R/op en 2003–2015: 2003–05 −0,134, 2006–11 −0,058,
2012–15 +0,085; CTRL 2016–17 −0,033, 2018+ +0,048); F-USDJPY-RUPTURA-3H-HISTORIA (PISTA_VIVA, «sólo 2018+, posible régimen»);
F-USDJPY-RUPTURA-3H (REP +0,070, p 0,107); F-FX-STOP-USDJPY-DESC (NO_REPETIR: estructuras STOP de SQX en USDJPY contra drift y timing);
F-RUPTURA3H-EURUSD-NO (NO_REPETIR).
Cambio respecto a falla previa: lo que falló fue pedirle a la regla que ganara siempre; acá no se cambia la regla, se pregunta si su
régimen se puede reconocer a tiempo (con su propio desempeño o con un estado del par medido antes del día), que es otra pregunta. No se
eligen horas ni lados de la tabla por hora (sería buscar en la historia que tiene que confirmar).
Potencia previa: con la desviación mensual de RUPTURAS-HISTORIA (≈ 40–42 R por mes, 210 operaciones por mes), R2 sobre ≈ 150 meses
elegibles detecta con potencia 0,8 desde ≈ 8 R por mes de media filtrada; si el filtro apagara 2003–2015 entera y dejara prendido 2016+
(+6,8 R por mes), la media filtrada sería ≈ 3,4 R por mes y la potencia ≈ 0,2. R3/R4: con ≈ 3.300 días y un desvío diario del orden de
8 R, la diferencia mínima detectable es ≈ 0,7 R por día (≈ 0,07 R por operación). Las tres pruebas tienen poca potencia: se corren porque
son baratas, usan datos ya filtrados a DESC y lo que más importa es descriptivo (R1 y el mapa de meses apagados), que sirve para el
forward aunque nada pase.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (costos estimados declarados K33), §6
(unidades en R), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no hay perillas libres en la regla; el filtro tiene un único K fijado (6 y 24 sólo diagnóstico) y los estados
un único umbral (mediana expansiva); se publican R por era en estado alto y bajo y en meses prendidos y apagados, que es la lectura de
episodios (K55/K56).
Frecuencia: ≈ 210 operaciones por mes con la regla prendida (10 horas por día, muy correlacionadas dentro del día); el filtro deja la
misma frecuencia en los meses prendidos y cero en los apagados.
Pregunta 1: ¿gana? R2, R3 y R4 con su p y BH q 0,10 sobre las 3; R1 contra su criterio de estabilidad.
Pregunta 2: ¿de dónde? Meses prendidos contra apagados por era (si el filtro sólo funciona porque 2016+ es bueno, se ve en que no aporta
dentro de cada era); estado alto contra bajo por era.
