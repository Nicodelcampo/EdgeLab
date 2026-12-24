# M1 V5: banco con aleatorización de dominio y compuerta por reglas sonda

Estado: VIVO (2026-12-18). Sólo forma; DESC ES/NQ K68; no se abrió REP ni HOLDOUT; no se mira la media del resultado de las reglas.
Frecuencia: diaria (resúmenes por sesión); reglas sonda por operación.
Lectura en dos preguntas: Pregunta 1 (¿el mercado real cae dentro del banco?): en la mayoría de los rasgos, sí (ver tabla). Pregunta 2 (¿mejora frente al motor fijo?): sí; la cobertura de resúmenes pasa de 56 % a 81 % y la de reglas sonda de 83 % a 92 %.

## Qué es

- `edgelab/discovery/banco_dr.py`: cada mundo se genera con el motor A4 (`regimen_v4.remuestrear`) y sortea:
  - `cola`: exponente sobre la sorpresa del día donante (menor que 1 achica las colas; mayor que 1 las agranda);
  - `rho`, `sigma`: choques de volatilidad AR(1) de varios días;
  - `p_salto`, `salto`: entrada de crisis que luego decae.
- La mezcla es 1/3 de mundos calmos y 2/3 de mundos amplios.
- Compuerta (Hashimoto et al. 2026; investigación §3), sin discriminador. Pide que el valor real caiga entre los percentiles 5 y 95 de 60 mundos, en dos grupos:
  - resúmenes sin escala: q = rango / mediana de los 20 días previos (P50/P95/P99), persistencia del log-rango, fracción de cuerpos cero y peso de la noche;
  - forma operativa de las reglas sonda del generador (las mismas de `banco_m1`): disparos por 100 sesiones, desvío del resultado por operación y erosión por costo.
- Medición limpia: sólo se cuentan los días cuya escala y sus 20 previos vienen del pasado real (`validos`). Antes, el relleno de escala inflaba las colas sintéticas.

## Cobertura (60 mundos por año)

| Año | Resúmenes | Reglas sonda | Fuera de la banda |
|---|---|---|---|
| 2022 | 8/12 | 24/24 | cola P95/P99 de ES (el real es más calmo), P99 de NQ, peso de la noche en NQ |
| 2023 | 12/12 | 22/24 | — |
| 2024 | 9/12 | 16/18 | cola P95/P99 de ES (el real tiene el choque de agosto), peso de la noche en ES |
| 2025 | 10/12 | 29/33 | fracción de cuerpos cero en ES y NQ |
| Total | 39/48 (81 %) | 91/99 (92 %) | |

Referencia del motor A4 fijo, sin aleatorizar: 27/48 en resúmenes y 77/93 en reglas sonda (corrida previa con la misma compuerta).
Fuente: `runs/kreg4local/compuerta_dr.json`; está ignorado por git y se regenera con `runs/kreg4local/compuerta_dr.py <datos> <salida> 60`.

## Qué falta

- Las colas extremas de ES en un año calmo (2022) y en un choque puntual (agosto de 2024) quedan justo fuera: son 20 a 37 días válidos, así que el P95 es casi el máximo.
- El peso de la noche y la fracción de cuerpos cero son estructurales (perfil horario y tick). Se pueden sortear como parámetro más.
- Paso siguiente: plantar mecanismos conocidos en estos mundos y medir si el buscador los recupera (la tasa de recuperación es la métrica del banco), sin tocar REP ni HOLDOUT.
