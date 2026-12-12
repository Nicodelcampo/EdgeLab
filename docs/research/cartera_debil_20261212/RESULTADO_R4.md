# Cartera de ventajas débiles sin confirmación — resultado de la ronda 4: tamaño de la tanda y correlación (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 3 pruebas contadas (`CARTERA_DEBIL_R4_20261212`, familia `CARTERA_DEBIL`, 12 en
total con las rondas 1 a 3). No evalúa una estrategia de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO_R4.md` (commit previo a la medición, contado en el registro global antes de correr);
`python tools/cartera_debil_banco.py medir --ronda 4 --procesos 4` (5.000 rondas por escenario, 10 escenarios, semilla 20261217) →
`resumen_r4.csv` y `resultado_r4.json`; las filas por ronda no se versionan (quedan en la carpeta del proyecto de Claude Duet,
`edgelab/cartera_debil_20261212/rondas_r4.csv.gz`, y se regeneran con el mismo comando y semilla). Regla, freno y banco idénticos a la
ronda 3. Corrido en un contenedor de Claude Duet, sin el `__init__` de `edgelab.funnel` (numba). Nada en la PC de Nico, nada sellado.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51.

## Resumen
1. **Lectura pre-registrada: ESCALA.** Con 1 de cada 40 ideas reales, agrandar la tanda sube la ganancia aun con la correlación del
   catálogo.
   - T7: BAYES con 80 ideas − con 20 = +0,257 R/mes (IC +0,239 a +0,274).
   - T8: con 160 ideas (≈ 156 falsas), BAYES − AZAR = +0,662 (IC +0,645 a +0,678).
   - T9 no pasa: con 80 ideas, ideas independientes − ideas del catálogo = +0,003 (IC −0,019 a +0,026).
2. **Cifra objetivo: ≈ 84 ideas por tanda** con 1 de 40 reales (≈ 2 reales por tanda) rinden lo mismo que 20 ideas con 1 de 10
   (0,352 R/mes en esta ronda). Con ideas independientes, ≈ 82. Curva con el catálogo: 20 → 0,083; 40 → 0,192; 80 → 0,339; 160 → 0,528.
3. **La correlación del catálogo casi no cuesta hasta 80 ideas.** En el banco, la |correlación| media entre las sumas diarias de dos ideas
   es 0,054 (piso de ruido con ideas independientes: 0,023). Con 160 ideas empieza a costar: 0,528 contra 0,603 independientes (−0,075,
   descriptivo). Ojo: el banco sortea el signo de cada fecha, así que conserva que dos ideas operen el mismo día pero no una deriva común
   del mercado; la correlación real del catálogo puede ser mayor (NO MEDIDO).
4. **Con tandas grandes, confirmar vuelve a ganar.** Con el catálogo, BAYES − CONFIRMA es +0,003 con 20 ideas, −0,032 con 80 y −0,143
   con 160. Con 160 ideas BAYES opera 5,6 celdas de las que 2,5 son reales (precisión 44 %): el prior 0,10 de la regla, 4 veces la tasa
   real, deja pasar falsas que con 20 ideas eran pocas. CONFIRMA opera 3,5 celdas con 1,6 reales y rinde 0,672. Con ideas independientes
   la reversión no aparece (+0,012 con 160).

## R neto por mes DESC del pseudo-forward (5.000 rondas por escenario)
| tanda (1 de 40 reales) | BAYES catálogo | CONFIRMA catálogo | AZAR catálogo | BAYES indep. | CONFIRMA indep. |
|---|---|---|---|---|---|
| 20 ideas | 0,083 | 0,079 | −0,019 | 0,087 | 0,079 |
| 40 ideas | 0,192 | 0,189 | −0,038 | 0,181 | 0,159 |
| 80 ideas | 0,339 | 0,371 | −0,083 | 0,343 | 0,300 |
| 160 ideas | 0,528 | 0,672 | −0,133 | 0,603 | 0,591 |
| referencia: 20 ideas con 1 de 10 | 0,352 | 0,340 | −0,022 | 0,359 | 0,327 |

BAYES con el catálogo, por tanda (20 / 40 / 80 / 160 ideas): opera en el 45 / 69 / 90 / 99 % de las rondas; reales en la tanda 0,5 / 1,0 /
2,0 / 4,0, de las que entran 0,37 / 0,72 / 1,36 / 2,47; exposición total 0,12 / 0,24 / 0,47 / 0,79 (tope Σ ≤ 1); P(pierde) 0,12 / 0,15 /
0,14 / 0,06; drawdown p95 3,5 / 4,6 / 5,3 / 5,2 R. AZAR con la misma exposición pierde siempre, con drawdown p95 de hasta 17,7 R.

## Pregunta 2 (descriptiva)
- **Por qué escala:** cada idea real que entra rinde lo mismo y el tope Σ ≤ 1 todavía no aprieta hasta 160 (exposición 0,79). La
  ganancia por idea real de la tanda baja algo con 160 (0,13 contra 0,17–0,19 con 20–80), por las falsas que entran y la correlación.
- **Freno:** cuesta 0,003 a 0,022 R/mes de media según la tanda; es el seguro de la ronda 2.
- **Correlación medida:** |ρ| media 0,051 (20 ideas) a 0,054 (160) con el catálogo; 0,023 con ideas independientes.
- **CONFIRMA contra BAYES:** ver el punto 4 del resumen. El banco no permite separar si la reversión viene del prior sobrestimado o de las
  ideas del catálogo que comparten eventos con una real (en el banco, una celda que comparte operaciones con una celda real hereda parte de
  su efecto, como pasaría en el mercado). Medir BAYES con el prior bajado a la tasa real en tandas grandes queda para una ronda nueva.

Diagnóstico de grilla: no aplica — no hay grilla; tandas (20, 40, 80, 160) y ruidos fijados en `PREREGISTRO_R4.md`.
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (los meses sin operaciones cuentan 0).
Lectura en dos preguntas: no aplica `decidir` — calibración del proceso en un banco simulado; la pregunta 1 son T7–T9 (contadas, familia
CARTERA_DEBIL) y la pregunta 2 lo de arriba. Lectura: ESCALA; T9 no pasa (la correlación del catálogo en el banco no cuesta a 80 ideas).

## Qué cambia para el generador
- **Meta:** ≈ 80–85 ideas baratas y prefijadas por tanda si la tasa real es 1 de 40. Con 1 de 20 alcanzaría la mitad (≈ 40), porque lo
  que manda es tener ≈ 2 ideas reales por tanda.
- **Con tandas de 80 o más, la puerta de confirmación con toda la muestra rinde igual o más que BAYES con prior 0,10.** Hasta medir un
  prior más bajo en tandas grandes, conviene que el generador use BAYES con tandas chicas (≤ 40) y que, con tandas grandes, opere sólo las
  celdas que BAYES elige Y que además confirman (no medido como regla combinada).
- **Diversificar mercados u horarios** no cambia la cuenta hasta 80 ideas en este banco; con 160 vale ≈ 0,075 R/mes.

## Qué no se midió
- BAYES con el prior bajado a la tasa real en tandas grandes, y la regla combinada BAYES + confirmación.
- Correlación por deriva común del mercado (el signo sorteado por fecha la borra).
- Ventajas que mueren del todo en el forward; fricción distinta de la del banco; datos posteriores a DESC.
