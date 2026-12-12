# Cartera de ventajas débiles sin confirmación — resultado de la ronda 6: regla final del generador por tanda, con prior aprendido y tope de riesgo total (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 3 pruebas contadas (`CARTERA_DEBIL_R6_20261212`, familia `CARTERA_DEBIL`, 18 en
total con las rondas 1 a 5). No evalúa una estrategia de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO_R6.md` (commit previo a la medición, contado en el registro global antes de correr); calibración
`calibracion_r6.json` (semilla 20261219, vista antes del pre-registro, no se reusa);
`python tools/cartera_debil_banco.py medir --ronda 6 --procesos 4` (5.000 rondas por escenario, 8 escenarios, semilla 20261220) →
`resumen_r6.csv` y `resultado_r6.json`; las filas por ronda no se versionan (quedan en la carpeta del proyecto de Claude Duet,
`edgelab/cartera_debil_20261212/rondas_r6.csv.gz`, y se regeneran con el mismo comando y semilla). Banco, freno, fricción y mundos
idénticos a la ronda 5. Corrido en un contenedor de Claude Duet, sin el `__init__` de `edgelab.funnel` (numba). Nada en la PC de Nico,
nada sellado. Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51.

## Resumen
1. **Las tres pruebas pasan.** La regla final del generador queda: menos de 40 ideas → BAYES con el π aprendido de la tanda; 40 o más →
   CONFIRMA con toda la muestra; después, un tope que achica toda la cartera para que la caída prevista al 95 % no pase de 8 R.
2. **T13 pasa: el π aprendido no cuesta media con 20 ideas.** FINAL_SIN_TOPE − BAYES (prior 0,10), K = 20, FACTOR = −0,001 R/mes
   (IC −0,002 a −0,001; el umbral era −0,01). A cambio, la chance de terminar en pérdida baja de 13,2 % a 5,8 % (CATALOGO: 11,5 → 4,7 %).
3. **T14 pasa: el tope cumple.** Con 160 ideas y factor común, P(caída del forward > 8 R) de FINAL = 1,2 % (IC 0,9 a 1,5 %; el umbral
   era < 7,5 %).
4. **T15 pasa: el tope es el que baja la caída.** Con 160 ideas (FACTOR), sin tope la caída pasa 8 R en el 11,2 % de las rondas; con tope
   en el 1,2 %. Diferencia pareada 0,100 (IC 0,092 a 0,109).
5. **Lo que cuesta (descriptivo):** el tope se pasa de prudente. Apunta a 5 % y deja 0,0–1,2 %, y se lleva entre un cuarto y un tercio del
   R/mes (K = 160 FACTOR: 0,633 → 0,415). El R por mes por cada R de caída p95 queda igual o algo mejor (0,057 → 0,066): el tope funciona
   como una perilla de apalancamiento, no como un filtro que saque ruido.

## R neto por mes DESC del pseudo-forward (5.000 rondas por escenario)
| tanda (1 de 40 reales) | mundo | FINAL (con tope) | FINAL sin tope | BAYES 0,10 | CONFIRMA |
|---|---|---|---|---|---|
| 20 ideas | FACTOR | 0,051 | 0,075 | 0,076 | 0,072 |
| 40 ideas | FACTOR | 0,101 | 0,153 | 0,157 | 0,153 |
| 80 ideas | FACTOR | 0,214 | 0,341 | 0,318 | 0,341 |
| 160 ideas | FACTOR | 0,415 | 0,633 | 0,509 | 0,633 |
| 20 ideas | CATALOGO | 0,065 | 0,087 | 0,087 | 0,084 |
| 40 ideas | CATALOGO | 0,135 | 0,180 | 0,183 | 0,180 |
| 80 ideas | CATALOGO | 0,269 | 0,358 | 0,325 | 0,358 |
| 160 ideas | CATALOGO | 0,527 | 0,650 | 0,509 | 0,650 |

Caída p95 en R, FACTOR (20 / 40 / 80 / 160 ideas): FINAL 3,5 / 4,0 / 5,1 / 6,2; sin tope 4,5 / 5,7 / 8,7 / 11,2; BAYES 0,10 4,5 / 6,3 /
7,4 / 7,9. P(caída > 8 R), FACTOR: FINAL 0,3 / 0,1 / 0,5 / 1,2 %; sin tope 1,2 / 2,5 / 6,1 / 11,2 %. Chance de terminar en pérdida, FACTOR:
FINAL 5,8 / 1,5 / 1,5 / 1,6 %; BAYES 0,10 13,2 / 17,4 / 15,7 / 8,4 %. Escala media del tope: 0,98 / 0,97 / 0,93 / 0,89 (CATALOGO 0,98 /
0,97 / 0,95 / 0,93). R/mes por R de caída p95, FACTOR: FINAL 0,015 / 0,025 / 0,042 / 0,066; sin tope 0,017 / 0,027 / 0,039 / 0,057.

## Pregunta 2 (descriptiva)
- **Por qué el tope cuesta más de lo que achica en promedio:** toca pocas carteras (7 % con 20 ideas, 33 % con 160 en FACTOR) pero las
  achica fuerte (escala 0,61–0,73) y son justo las que tienen más ideas reales (1,3–2,4 reales operadas contra 0,2–1,4 en el resto): una
  cartera con ventajas reales pone pesos Kelly grandes y por eso tiene σ alta. El costo cae sobre las rondas que ganan.
- **Por qué se pasa de prudente:** k_dd es el percentil 95 del cociente caída / (σ · √sesiones) de cada ronda, así que el tope garantiza el
  95 % ronda por ronda. Como la mayoría de las carteras quedan muy por debajo, la chance total de pasar 8 R termina en 1 %, no en 5 %.
- **El π aprendido con 20 ideas:** opera 0,49 celdas en vez de 0,61 y deja la media igual; la chance de pérdida baja a menos de la mitad.
  Con 40 o más ideas FINAL usa CONFIRMA y queda igual a CONFIRMA antes del tope.

Diagnóstico de grilla: no aplica — no hay grilla; tandas, s = 0,25, regla y k_dd fijados en `PREREGISTRO_R6.md` y `calibracion_r6.json`.
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (los meses sin operaciones cuentan 0).
Lectura en dos preguntas: no aplica `decidir` — calibración del proceso en un banco simulado; la pregunta 1 son T13–T15 (contadas,
familia CARTERA_DEBIL, las tres pasan); la pregunta 2 lo de arriba. Lectura: REGLA_FINAL_CON_TOPE_CUMPLE.

## Qué cambia para el generador
- `armar_cartera` (PR 221) usa esta regla: `regla_por_tanda`, π aprendido en la rama BAYES, `pesos_confirma` desde 40 ideas y
  `tope_riesgo` contra `reglas.dd_max_r` de `config/cartera/cartera.json` (hoy 8 R), con las sesiones del período medido.
- El tope es la elección de una cuenta con límite de caída: con 8 R deja la chance de pasarlo en ~1 % y cuesta entre 25 y 35 % del R/mes.
  Si la cuenta tolera más, `dd_max_r` es la perilla; la regla no cambia.

## Qué no se midió
- Un tope menos prudente que apunte al 5 % total (por ejemplo, k_dd del percentil 95 de la caída total y no ronda por ronda). Sería una
  prueba nueva.
- El forward real: cuántas celdas corta el freno y si la σ de la muestra predice la del forward fuera del banco.
- Costos y reglas propias de cada cuenta de fondeo (pérdida diaria, caída arrastrada).
