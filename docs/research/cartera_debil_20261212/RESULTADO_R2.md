# Cartera de ventajas débiles sin confirmación — resultado de la ronda 2 (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 3 pruebas contadas (`CARTERA_DEBIL_R2_20261212`, familia `CARTERA_DEBIL`, 6 en
total con la ronda 1). No evalúa una estrategia de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO_R2.md` (commit 015f7bda, contado en 6cb6b162 antes de medir); `python tools/cartera_debil_banco.py
medir --ronda 2` (5.000 rondas por escenario, semilla 20261215) → `resumen_r2.csv` y `resultado_r2.json`; las filas por ronda no se
versionan (quedan en la carpeta del proyecto de Claude Duet, `edgelab/cartera_debil_20261212/rondas_r2.csv.gz`, y se regeneran con el
mismo comando y semilla). Regla (`edgelab/generador_prior/cartera_debil.py`) y banco (`banco_plantado.py` del PR 210) idénticos a la ronda
1. Corrido en un contenedor de Claude Duet, sin el `__init__` de `edgelab.funnel` (numba), igual que la ronda 1. Nada en la PC de Nico,
nada sellado.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51; error de la ronda 1 (nulo exacto sin margen).

## Resumen
1. **Veredicto pre-registrado: INTEGRAR.** T1, T2 y la cota del nulo pasan con semilla nueva; T3 también.
   - T1 (P10, 1 de cada 10 ideas real): BAYES rinde 0,364 R por mes DESC del pseudo-forward (IC 95 % 0,346–0,382); BAYES − AZAR = +0,386
     (IC +0,369 a +0,403).
   - T2: BAYES − CONFIRMA = +0,009 (IC +0,004 a +0,014). Pasa por poco, como en la ronda 1 (+0,010).
   - T3 (P04, prior de la regla 2,5 veces optimista): BAYES 0,142 (IC 0,131–0,153).
   - Cota del nulo (no inferioridad, margen 0,01 R/mes): BAYES − AZAR +0,003 (IC +0,002 a +0,004) en NULO_REALISTA y −0,004 (IC −0,008 a
     +0,000) en NULO_NETO_CERO; BAYES nunca baja de −0,10.
2. **La respuesta al pedido es sí, con una salvedad.** Sin confirmar nada se puede ser rentable neto, y la regla le gana a operar al azar
   por casi 0,4 R/mes con la misma exposición. Pero la ventaja sobre CONFIRMAR con toda la muestra es chica (0,009) y se da vuelta cuando
   hay muchas ideas reales (P25: −0,034). Lo que de verdad le gana a la cadena vigente es usar toda la muestra de una idea prefijada:
   CONFIRMA_REP (confirmar sólo en los meses REP, como hoy) queda 0,150 R/mes abajo en P10.
3. **Riesgo que hay que llevar al forward:** en NULO_NETO_CERO (ideas sin ventaja que no pagan fricción) la regla opera en el 98 % de las
   rondas con la mitad del capital, porque su prior pone a las ideas nulas en −fricción y un 0 neto le parece ventaja. El valor esperado
   es 0, pero el drawdown p95 llega a 10 R. El freno lo baja (−0,49 R de drawdown medio contra BAYES_SIN_FRENO) y es la razón para que el
   forward lo traiga obligatorio.

## R neto por mes DESC del pseudo-forward (5.000 rondas de 20 ideas por escenario)
| escenario | BAYES | AZAR | CONFIRMA | CONFIRMA_REP | SIN_FRENO | IGUAL | PI04 | TODAS |
|---|---|---|---|---|---|---|---|---|
| NULO_REALISTA | −0,002 | −0,005 | −0,000 | −0,000 | −0,002 | −0,002 | −0,001 | −0,384 |
| NULO_NETO_CERO | −0,001 | 0,002 | −0,000 | 0,000 | −0,001 | −0,002 | −0,001 | 0,001 |
| P04 | 0,142 | −0,017 | 0,134 | 0,076 | 0,146 | 0,133 | 0,140 | −0,330 |
| P10 | 0,364 | −0,022 | 0,355 | 0,215 | 0,375 | 0,340 | 0,360 | −0,247 |
| P10_DECAE (efecto ÷ 2 en el forward) | 0,178 | −0,050 | 0,176 | 0,107 | 0,189 | 0,167 | 0,176 | −0,291 |
| P25 | 0,786 | 0,064 | 0,820 | 0,579 | 0,811 | 0,733 | 0,801 | −0,037 |

En P10: BAYES opera en el 83 % de las rondas, 1,8 celdas con 1,47 reales (precisión 83 %), P(pierde) 0,08, drawdown p95 5,0 R contra
12,9 de AZAR. CONFIRMA opera en el 60 %, 1,1 celdas con 0,98 reales, P(pierde) 0,02, drawdown p95 5,1 R.

## Pregunta 2 (descriptiva, diferencias pareadas por ronda, IC 95 %)
| contraste | P04 | P10 | P10_DECAE | P25 | NULO_NETO_CERO |
|---|---|---|---|---|---|
| BAYES − CONFIRMA_REP (toda la muestra vs sólo REP) | +0,067 | +0,150 | +0,071 | +0,207 | −0,001 |
| BAYES − CONFIRMA (sin puerta vs con puerta) | +0,008 | +0,009 | +0,002 (ns) | −0,034 | −0,001 (ns) |
| BAYES − BAYES_IGUAL (Kelly por incertidumbre) | +0,009 | +0,024 | +0,011 | +0,053 | +0,001 (ns) |
| BAYES − BAYES_SIN_FRENO (freno) | −0,004 | −0,011 | −0,011 | −0,025 | −0,000 (ns) |
| BAYES − BAYES_PI04 (prior 0,10 vs 0,04) | +0,002 | +0,005 | +0,002 | −0,015 | −0,000 (ns) |
- **Elegir** es casi todo: +0,386 contra AZAR en P10.
- **Usar toda la muestra** es lo segundo y lo que más le cuesta a la cadena vigente (CONFIRMA_REP).
- **Saltear la puerta** suma poco cuando las ideas reales son pocas y resta cuando son muchas: con P25 confirmar es mejor.
- **Kelly fraccional** suma en todos los mundos con ventajas.
- **El freno cuesta media en todos estos mundos**, incluso en P10_DECAE, donde el efecto real se apaga a la mitad pero no muere; baja el
  drawdown (−0,04 R en P10, −0,10 en P10_DECAE, −0,49 en NULO_NETO_CERO). Es un seguro, no una fuente de rendimiento; su valor real
  aparece si una ventaja se apaga del todo, que este banco no tiene (NO MEDIDO).
- **Prior 0,04** en vez de 0,10 casi no cambia la media en P04–P10 y opera menos en los nulos; con P25 cuesta.

Diagnóstico de grilla: no aplica — no hay grilla; prior, κ, tope, ρ, freno y escenarios fijados en `PREREGISTRO.md` y sin cambios.
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (35 meses, los meses sin operaciones
cuentan 0); TODAS es la variante más frecuente y pierde por mes en todos los escenarios con π ≤ 0,25.
Lectura en dos preguntas: no aplica `decidir` — es una calibración del proceso en un banco simulado, no una serie de mercado; la pregunta 1
son T1–T3 con la cota (contadas, familia CARTERA_DEBIL) y la pregunta 2 los contrastes de arriba. Veredicto: INTEGRAR.

## Qué se integra y cómo (`edgelab/generador_prior/cartera_debil_uso.py`, PR aparte)
- **Generador:** `elegibles` deja pasar a la cartera débil todas las candidatas del asignador salvo COSTO_ALTO: SUBIR_N y BAJA_PRIOR ya
  no se descartan, se miden (pre-registradas y contadas como cualquier campaña). `armar_cartera` aplica la regla medida con π =
  `presupuesto.prior(c)` por candidata, sobre las operaciones netas de su muestra de desarrollo (DESC+REP de una idea prefijada; nunca
  HOLDOUT, EMBARGO ni TERMINAL), y congela las cotas del freno. La confirmación de la cadena queda como información, no como requisito.
- **Forward:** `vigilar_celda` aplica el freno medido a cada celda con las cotas congeladas, obligatorio por el riesgo de NULO_NETO_CERO.
  Se engancha en el forward del PR 207 como una pata más por celda (mismo lugar que `regimen_forward.vigilar`).
- **Límites que no cambian:** la cartera débil es una categoría de operación aparte; no promueve nada a «soportado estadísticamente» y
  su tamaño queda acotado por el tope por celda (0,25) y Σ pesos ≤ 1.

## Qué no se midió
- Ventajas que mueren del todo en el forward (el banco sólo las reduce a la mitad).
- Correlación real entre celdas de familias distintas en el mercado (el banco sortea el signo de cada fecha en común, que es lo más duro).
- Fricción distinta de la del banco; datos de mercado posteriores a DESC.
