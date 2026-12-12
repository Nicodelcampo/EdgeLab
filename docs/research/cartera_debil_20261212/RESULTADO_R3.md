# Cartera de ventajas débiles sin confirmación — resultado de la ronda 3: menos ideas reales (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 3 pruebas contadas (`CARTERA_DEBIL_R3_20261212`, familia `CARTERA_DEBIL`, 9 en
total con las rondas 1 y 2). No evalúa una estrategia de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO_R3.md` (commit previo a la medición, contado en el registro global antes de correr);
`python tools/cartera_debil_banco.py medir --ronda 3` (5.000 rondas de 20 ideas por escenario, semilla 20261216) → `resumen_r3.csv` y
`resultado_r3.json`; las filas por ronda no se versionan (quedan en la carpeta del proyecto de Claude Duet,
`edgelab/cartera_debil_20261212/rondas_r3.csv.gz`, y se regeneran con el mismo comando y semilla). Regla y banco idénticos a la ronda 2.
Corrido en un contenedor de Claude Duet, sin el `__init__` de `edgelab.funnel` (numba). Nada en la PC de Nico, nada sellado.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51.

## Resumen
1. **Lectura pre-registrada: SE_SOSTIENE.** La ganancia sobrevive a 1 de cada 40 ideas reales.
   - T4 (P05, 1 de 20): BAYES 0,187 R por mes DESC del pseudo-forward (IC 95 % 0,174–0,199).
   - T5 (P025, 1 de 40): BAYES 0,090 (IC 0,081–0,099).
   - T6 (P025): BAYES − AZAR = +0,104 (IC +0,096 a +0,113).
   - P025_DECAE (1 de 40 y la ventaja rinde la mitad en el forward): BAYES 0,046, sin prueba propia.
2. **La ganancia es proporcional a cuántas ideas reales hay en la tanda, no a la proporción.** Cada idea real rinde ≈ 0,18 R/mes a la
   cartera en P025, P04, P05 y P10 (0,090/0,49; 0,142/0,78; 0,187/1,02; 0,364/2,0), algo menos en P25 (0,786/4,97 = 0,16, por el tope y la
   suma ≤ 1), y las falsas casi no cuestan: la regla las deja afuera
   (con 1 de 40, la mitad de las rondas no tiene ninguna idea real y BAYES opera sólo en el 44 %). La palanca práctica es probar más ideas
   baratas, no subir la vara de cada una.
3. **No hace falta recalibrar el prior.** La regla con π = 0,10, que sobrestima 2× y 4× la tasa real, rinde lo mismo o +0,001 R/mes más
   que con la tasa verdadera (BAYES_PI_VERDAD), y opera algo más seguido. El prior importa poco en este rango; lo que importa es el
   posterior de cada celda.

## R neto por mes DESC del pseudo-forward (5.000 rondas de 20 ideas por escenario)
| escenario | BAYES | AZAR | CONFIRMA | CONFIRMA_REP | SIN_FRENO | IGUAL | PI_VERDAD | PI04 | TODAS |
|---|---|---|---|---|---|---|---|---|---|
| P05 (1 de 20) | 0,187 | −0,019 | 0,179 | 0,106 | 0,192 | 0,175 | 0,185 | 0,185 | −0,314 |
| P025 (1 de 40) | 0,090 | −0,015 | 0,088 | 0,050 | 0,092 | 0,083 | 0,089 | 0,089 | −0,348 |
| P025_DECAE (efecto ÷ 2 en el forward) | 0,046 | −0,023 | 0,044 | 0,027 | 0,050 | 0,044 | 0,046 | 0,046 | −0,363 |

Con la ronda 2 (P04 = 0,142; P10 = 0,364; P25 = 0,786) la curva queda: 1 de 40 → 0,09; 1 de 25 → 0,14; 1 de 20 → 0,19; 1 de 10 → 0,36;
1 de 4 → 0,79 R/mes, siempre con 20 ideas por tanda.

BAYES en P05: opera en el 64 % de las rondas, 1,03 celdas con 0,76 reales (precisión 74 %), P(pierde) 0,11, drawdown p95 4,5 R.
En P025: opera en el 44 %, 0,58 celdas con 0,36 reales (precisión 61 %), P(pierde) 0,12, drawdown p95 3,5 R. AZAR con la misma exposición
pierde en los tres mundos (drawdown p95 7,3–9,5 R).

## Pregunta 2 (descriptiva, diferencias pareadas por ronda, IC 95 %)
| contraste | P05 | P025 | P025_DECAE |
|---|---|---|---|
| BAYES − AZAR (elegir) | +0,205 | +0,104 | +0,069 |
| BAYES − CONFIRMA (sin puerta vs con puerta) | +0,007 | +0,002 (ns) | +0,002 |
| BAYES − BAYES_PI_VERDAD (prior 0,10 vs la tasa real) | +0,001 | +0,001 | +0,000 (ns) |
| BAYES − BAYES_SIN_FRENO (freno) | −0,006 | −0,002 | −0,004 |
- **Elegir** sigue siendo casi todo, y escala con las ideas reales.
- **Saltear la puerta** suma poco y deja de ser distinguible con 1 de 40: con pocas ideas reales, confirmar con toda la muestra y la regla
  bayesiana eligen casi lo mismo. La diferencia práctica es que BAYES opera más seguido (44 % contra 20 % de las rondas en P025).
- **El freno** sigue costando un poco de media (es un seguro, ver ronda 2).

Diagnóstico de grilla: no aplica — no hay grilla; tasas reales (1 de 20, 1 de 40) fijadas en el pedido y en `PREREGISTRO_R3.md`.
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (los meses sin operaciones cuentan 0);
TODAS es la variante más frecuente y pierde en los tres mundos.
Lectura en dos preguntas: no aplica `decidir` — calibración del proceso en un banco simulado; la pregunta 1 son T4–T6 (contadas, familia
CARTERA_DEBIL) y la pregunta 2 los contrastes de arriba. Lectura: SE_SOSTIENE. No cambia el INTEGRAR de la ronda 2.

## Qué cambia para el generador y el forward
- Nada en la regla ni en el freno: el prior del asignador (`presupuesto.prior`) puede quedar como está aunque la tasa real sea menor.
- Para el plan: si la tasa realista es 1 de 40, una tanda de 20 ideas rinde ≈ 0,09 R/mes y la mitad de los meses no opera nada; para
  llegar a lo de P10 (≈ 0,36) hacen falta ≈ 80 ideas probadas por tanda. Que el costo de las falsas siga siendo casi cero con tandas más
  grandes NO está medido (el banco usa 20 ideas por tanda y la correlación entre celdas crece con el tamaño).

## Qué no se midió
- Tandas de más de 20 ideas (más ideas falsas que pasan por azar y más correlación entre celdas).
- Ventajas que mueren del todo en el forward; fricción distinta de la del banco; datos posteriores a DESC.
