# Cartera de ventajas débiles sin confirmación — resultado de la ronda 5: qué regla usa el generador según el tamaño de la tanda (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 3 pruebas contadas (`CARTERA_DEBIL_R5_20261212`, familia `CARTERA_DEBIL`, 15 en
total con las rondas 1 a 4). No evalúa una estrategia de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO_R5.md` (commit previo a la medición, contado en el registro global antes de correr);
`python tools/cartera_debil_banco.py medir --ronda 5 --procesos 4` (5.000 rondas por escenario, 8 escenarios, semilla 20261218) →
`resumen_r5.csv` y `resultado_r5.json`; las filas por ronda no se versionan (quedan en la carpeta del proyecto de Claude Duet,
`edgelab/cartera_debil_20261212/rondas_r5.csv.gz`, y se regeneran con el mismo comando y semilla). Banco, freno y fricción idénticos a la
ronda 4. Corrido en un contenedor de Claude Duet, sin el `__init__` de `edgelab.funnel` (numba). Nada en la PC de Nico, nada sellado.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51.

## Resumen
1. **Veredicto pre-registrado (mundo FACTOR; el de CATALOGO coincide en las 4 tandas):**
   - **20 ideas → BAYES** (prior 0,10). Le gana a CONFIRMA por +0,004 R/mes (IC +0,002 a +0,007).
   - **40 ideas → CONFIRMA.** Empata con BAYES (+0,005, IC −0,001 a +0,011) y gana por usar menos capital (exposición 0,11 contra 0,21).
   - **80 ideas → CONFIRMA**, +0,013 sobre BAYES (IC +0,004 a +0,022).
   - **160 ideas → CONFIRMA**, +0,114 sobre BAYES (IC +0,100 a +0,127).
2. **T10 no pasa: la regla combinada empeora.** Con 160 ideas (CATALOGO), operar lo que BAYES elige y además confirma − CONFIRMA =
   −0,115 R/mes (IC −0,125 a −0,106). La combinación es la intersección: deja afuera confirmadas reales que BAYES no elige (por el filtro de
   correlación, el tope Σ ≤ 1 o el freno) y opera 2,1 celdas con 1,35 reales contra 3,5 con 1,68. Pierde contra CONFIRMA en todas las tandas
   y mundos (−0,005 a −0,137). La sugerencia de la ronda 4 de combinar queda descartada.
3. **T11 no pasa: aprender π de la tanda no cambia la media.** Con 160 ideas, BAYES_APRENDIDO − BAYES = −0,002 (IC −0,004 a +0,000).
   El π aprendido medio va de 0,033 (20 ideas) a 0,061 (160) con la tasa real en 0,025: lo sobrestima, y más cuanto más grande la tanda.
   Lo que sí cambia (descriptivo): baja la chance de terminar en pérdida de 6–17 % a 3–6 %, operando menos.
4. **T12 no pasa: la deriva común cuesta poco en la media.** Con 80 ideas, BAYES CATALOGO − FACTOR = +0,020 (IC −0,002 a +0,042). El factor
   sube la |correlación| media de 0,053 a 0,080. Donde sí pega es en la caída: el drawdown p95 sube 1 a 4 R (CONFIRMA con 160 ideas:
   7,4 → 11,2 R), lo que importa para el tope de una cuenta de fondeo.

## R neto por mes DESC del pseudo-forward, mundo FACTOR (5.000 rondas por escenario)
| tanda (1 de 40 reales) | BAYES | CONFIRMA | BAYES y confirma | BAYES π aprendido | AZAR |
|---|---|---|---|---|---|
| 20 ideas | 0,081 | 0,076 | 0,070 | 0,080 | −0,013 |
| 40 ideas | 0,164 | 0,159 | 0,139 | 0,161 | −0,035 |
| 80 ideas | 0,311 | 0,324 | 0,260 | 0,297 | −0,071 |
| 160 ideas | 0,514 | 0,627 | 0,491 | 0,496 | −0,128 |

Mundo CATALOGO (sin factor), mismas columnas: 20 → 0,090 / 0,086 / 0,081 / 0,089; 40 → 0,183 / 0,180 / 0,160 / 0,179; 80 → 0,331 / 0,359 /
0,302 / 0,323; 160 → 0,514 / 0,667 / 0,552 / 0,512. APRENDIDO_Y_CONFIRMA da lo mismo que BAYES y confirma (diferencia 0,000 en todas).

Chance de terminar en pérdida (FACTOR, 20 / 40 / 80 / 160 ideas): BAYES 14 / 17 / 16 / 9 %; CONFIRMA 1 / 1 / 2 / 2 %; BAYES π aprendido
6 / 6 / 5 / 4 %. Drawdown p95 en R: BAYES 4,5 / 6,1 / 7,4 / 7,9; CONFIRMA 3,8 / 5,8 / 8,5 / 11,2.

## Pregunta 2 (descriptiva)
- **Por qué CONFIRMA gana desde 40 ideas:** con 1 de 40 reales, el prior 0,10 de BAYES es 4 veces la tasa y deja entrar falsas; con 160
  ideas BAYES opera 5,4 celdas con 2,3 reales (precisión 42 %), CONFIRMA 2,9 con 1,4 (48 %) y con tamaño Kelly de π = 1, más grande en las
  que sí son reales.
- **Por qué el π aprendido no arregla:** sale 1,3 a 2,5 veces la tasa real. La mezcla supone que las falsas rinden −fricción exacta; las del
  banco tienen además ruido de muestra y comparten operaciones con las reales, así que parte de su dispersión se lee como ventaja. Sirve
  para operar menos, no para elegir mejor.
- **Correlación:** |ρ| media 0,052–0,054 (CATALOGO) y 0,078–0,080 (FACTOR) en las 4 tandas.
- **Con 20 ideas BAYES y CONFIRMA quedan a 0,004 R/mes**, pero BAYES pierde en el 14 % de las rondas y CONFIRMA en el 1 %: el veredicto
  pre-registrado elige por media, no por riesgo.

Diagnóstico de grilla: no aplica — no hay grilla; tandas, s = 0,25 y la grilla de π fijados en `PREREGISTRO_R5.md`.
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (los meses sin operaciones cuentan 0).
Lectura en dos preguntas: no aplica `decidir` — calibración del proceso en un banco simulado; la pregunta 1 son T10–T12 (contadas,
familia CARTERA_DEBIL, ninguna pasa) y el veredicto por tanda; la pregunta 2 lo de arriba. Lectura: CONFIRMA_DESDE_40.

## Qué cambia para el generador
- **Regla por tamaño de tanda:** con 20 ideas o menos, BAYES; con 40 o más, CONFIRMA (toda la muestra, BH q 0,10 sobre la tanda, ≥ 4/5
  bloques, ≥ 30 sesiones, tamaño Kelly con π = 1). Ambas con el freno. Como la meta de la ronda 4 es ≈ 84 ideas por tanda, en la práctica
  el generador usa CONFIRMA.
- **Meta revisada con CONFIRMA:** igualar 0,352 R/mes (20 ideas con 1 de 10) pide ≈ 80 ideas sin factor y ≈ 87 con factor (interpolado,
  descriptivo).
- **No combinar** BAYES con la confirmación, y **no reemplazar** el prior 0,10 por el aprendido para elegir; el aprendido sólo serviría
  como modo prudente con tandas chicas.
- **El armado del PR 221 sigue usando BAYES.** Pasarlo a CONFIRMA para tandas de 40 o más es el siguiente cambio de código.

## Qué no se midió
- Un factor más fuerte que s = 0,25 o con varios regímenes; correlación real del catálogo de NQ.
- Un veredicto que pese el riesgo (chance de pérdida, drawdown contra el tope de la cuenta) además de la media.
- Ventajas que mueren del todo en el forward; fricción distinta de la del banco; datos posteriores a DESC.
