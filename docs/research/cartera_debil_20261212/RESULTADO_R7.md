# Cartera de ventajas débiles sin confirmación — resultado de la ronda 7: holgura del tope de riesgo para apuntar a 5 % (2026-12-12)

Estado: PROVISIONAL — calibración del proceso de decisión, 2 pruebas contadas (`CARTERA_DEBIL_R7_20261212`, familia `CARTERA_DEBIL`, 20 en
total con las rondas 1 a 6). No evalúa una estrategia de mercado. North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12
Procedencia: pre-registro `PREREGISTRO_R7.md` (commit previo a la medición, contado en el registro global antes de correr); elección de
la holgura `eleccion_r7.json` (filas de la ronda 6, semilla 20261220, vista antes del pre-registro, no se reusa);
`python tools/cartera_debil_banco.py medir --ronda 7 --procesos 4` (5.000 rondas por escenario, 8 escenarios, semilla 20261222, mundos
nuevos) → `resumen_r7.csv` y `resultado_r7.json`; las filas por ronda no se versionan (quedan en la carpeta del proyecto de Claude Duet,
`edgelab/cartera_debil_20261212/rondas_r7.csv.gz`, y se regeneran con el mismo comando y semilla). Banco, freno, fricción, mundos, regla
por tanda y k_dd idénticos a la ronda 6. Corrido en un contenedor de Claude Duet, sin el `__init__` de `edgelab.funnel` (numba). Nada en
la PC de Nico, nada sellado. Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC), §4, §10, K51.

## Resumen
1. **Las dos pruebas pasan y la holgura se adopta:** `HOLGURA_TOPE` = 1,44 en `cartera_debil.py`. El tope achica la cartera para que la
   caída prevista al 95 % no pase 1,44 × `dd_max_r` (11,5 R con la config actual); la caída se sigue midiendo contra los 8 R de la cuenta.
2. **T16 pasa: cumple el 5 %.** En mundos nuevos, con 160 ideas y factor común, P(caída del forward > 8 R) = 5,3 % (IC 4,7 a 5,9 %;
   la banda era 2,5 a 7,5 %). Con el tope de la ronda 6 fue 1,6 % y sin tope 11,5 %.
3. **T17 pasa: recupera R/mes.** FINAL_HOLGURA − FINAL = +0,089 R/mes (IC +0,084 a +0,094): 0,491 contra 0,402. Recupera el 44 % de lo
   que costaba el tope (sin tope, 0,603).
4. **En el resto de las tandas y mundos (descriptivo) la chance de pasar 8 R queda entre 0,04 % y 1,8 %** y la holgura suma entre
   +0,009 (20 ideas) y +0,075 R/mes (160, sin factor). La chance de terminar en pérdida no cambia (el tope sólo escala la cartera).

## R neto por mes DESC del pseudo-forward, mundos nuevos (5.000 rondas por escenario)
| tanda (1 de 40 reales) | mundo | tope ronda 6 (h = 1) | tope con holgura (h = 1,44) | sin tope |
|---|---|---|---|---|
| 20 ideas | FACTOR | 0,052 | 0,062 | 0,077 |
| 40 ideas | FACTOR | 0,103 | 0,124 | 0,158 |
| 80 ideas | FACTOR | 0,204 | 0,248 | 0,324 |
| 160 ideas | FACTOR | 0,402 | 0,491 | 0,603 |
| 20 ideas | CATALOGO | 0,064 | 0,075 | 0,087 |
| 40 ideas | CATALOGO | 0,135 | 0,157 | 0,177 |
| 80 ideas | CATALOGO | 0,269 | 0,315 | 0,354 |
| 160 ideas | CATALOGO | 0,538 | 0,614 | 0,660 |

P(caída > 8 R), FACTOR (20 / 40 / 80 / 160 ideas): h = 1 0,1 / 0,1 / 0,4 / 1,6 %; h = 1,44 0,3 / 0,6 / 1,7 / 5,3 %; sin tope 1,1 / 2,2 /
5,9 / 11,5 %. CATALOGO con h = 1,44: 0,04 / 0,2 / 0,7 / 1,8 %. Caída p95 en R, FACTOR: h = 1 3,6 / 3,8 / 4,9 / 6,4; h = 1,44 4,0 / 4,7 /
6,3 / 8,1; sin tope 4,6 / 5,7 / 8,6 / 11,0. Escala media con h = 1,44, FACTOR: 0,99 / 0,98 / 0,97 / 0,95. R/mes por R de caída p95, FACTOR:
h = 1 0,015 / 0,027 / 0,041 / 0,063; h = 1,44 0,015 / 0,026 / 0,040 / 0,061; sin tope 0,017 / 0,028 / 0,038 / 0,055.

## Pregunta 2 (descriptiva)
- **La elección no aprovechó ruido:** con las filas de la ronda 6 la h = 1,44 daba 5,0 % y 0,511 R/mes; en mundos nuevos da 5,3 % y
  0,491. La diferencia está dentro del error de una proporción con 5.000 rondas.
- **Por qué la misma h es más prudente en tandas chicas:** el 5 % se fijó con 160 ideas y factor común, el caso más riesgoso. Con menos
  ideas o sin factor, la caída sin tope casi nunca llega a 8 R y la holgura sólo devuelve parte de lo que el tope sacaba.
- **El R por R de caída casi no cambia** (0,063 → 0,061 con 160 ideas y factor): la holgura mueve el apalancamiento, no la calidad de lo
  que se opera.

Diagnóstico de grilla: no aplica — no hay grilla; la holgura sale de una búsqueda a 0,01 sobre filas de otra semilla (`eleccion_r7.json`).
Episodios: no aplica — banco simulado de 5.000 rondas independientes por escenario; no hay episodios de mercado que agrupar.
Frecuencia: no aplica como estrategia — la unidad ya es R neto por mes DESC del pseudo-forward (los meses sin operaciones cuentan 0).
Lectura en dos preguntas: no aplica `decidir` — calibración del proceso en un banco simulado; la pregunta 1 son T16–T17 (contadas,
familia CARTERA_DEBIL, las dos pasan); la pregunta 2 lo de arriba. Lectura: ADOPTAR_HOLGURA.

## Qué cambia para el generador
- `tope_riesgo` usa por defecto `HOLGURA_TOPE` = 1,44 y `armar_cartera` (PR 221) la toma sin cambios en su llamada. `dd_max_r` de la
  config sigue en 8 R y sigue siendo el límite de la cuenta.
- Con 160 ideas y factor común se espera ≈ 0,49 R/mes con ≈ 5 % de chance de pasar 8 R de caída en los 35 meses del pseudo-forward.

## Qué no se midió
- Una holgura por tanda (con 20 a 80 ideas se podría aflojar más sin pasar 5 %). Sería una prueba nueva.
- El forward real: si la σ de la muestra predice la del forward fuera del banco y cuántas celdas corta el freno.
- Costos y reglas propias de cada cuenta de fondeo (pérdida diaria, caída arrastrada).
