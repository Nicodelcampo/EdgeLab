# MOTOR_MINI_BUILDER_K68: re-medición de REP con el roll ajustado (resultado, 2026-12-09)

Estado: RESULTADO — EF3, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (familia `MOTOR_MINI_BUILDER_K68`, padre `MOTOR_MINI_BUILDER`,
1 prueba: Fisher de los tres p del motor). Mismo diseño que la v2 (`motor_mini_builder_20261204`). El único cambio es el loader con el roll
ajustado (`tools/kaggle_mini_builder/loader_datos.py`, K68). HOLDOUT A5 y TERMINAL sin leer. Salidas: `MOTOR_MINI_BUILDER_<S>.json/.md`.

## Veredicto: **REFUTADA** — la ventaja de REP de la v2 era artefacto del roll
| Índice | R/op real (mediana Top-30) | t | Operaciones | Mediana de los nulos | p del motor | v2 (sin ajuste) R/op / p |
|---|---:|---:|---:|---:|---:|---|
| ES | −0,061 | −0,86 | 3.333 | +0,004 | 0,750 | +0,089 / 0,025 |
| NQ | +0,069 | +0,81 | 7.810 | +0,029 | 0,050 | +0,066 / 0,10 |
| YM | −0,027 | −0,37 | 4.155 | −0,025 | 0,525 | +0,008 / 0,35 |
| **Fisher** (χ² 7,86, 6 gl) | | | | | **0,249** | 0,029 |

- La regla pre-registrada pedía Fisher ≤ 0,05 y mediana de R/op real > 0. No se cumple: p 0,25. Por la regla, **no se abre el HOLDOUT A5**
  del Mini-Builder.
- ES explica el cambio: pasó de +0,089 (p 0,025) a −0,061 (p 0,75). Los saltos de roll (≈ 10 veces la vela de 1 h) entraban como
  ganancias en tenencias que cruzaban el empalme.
- NQ queda en p 0,05 sola. No se rescata: elegir el índice que funcionó después de ver los tres es selección (la prueba era el Fisher).

Lectura en dos preguntas: Pregunta 1 NO_GANA (Fisher 0,249 > 0,05; ES y YM con mediana real ≤ 0). Pregunta 2: contra la selección sobre
precios permutados, el motor no se distingue (29/39 y 20/39 nulos ≥ real en ES e YM).
Frecuencia: la más alta del repo (3.300–7.800 operaciones en ≈ 900 días REP por índice, ≈ 4–9 por día), pero sin ventaja neta.
Diagnóstico de grilla: catálogo de 6.930 combinaciones, Top-30 elegido en DESC, 39 corridas nulas por bloques de 5 días y 5 placebos
internos (el diseño de la v2, sin cambios). Evaluables 27, 30 y 27 de 30.
Episodios: el runner publica el agregado de REP por índice, no la serie mensual. PnL mediano de las firmas: ES −11,8 R, NQ +14,1 R,
YM −4,5 R.

## Lectura
- **La fuente de frecuencia más alta con evidencia del repo no tenía la evidencia.** Se corrigió el loader antes de gastar el holdout. Si se
  abría con el loader viejo, la lectura habría salido contaminada por el mismo roll.
- **Alcance de la muerte (exacto):** muere «el Mini-Builder de 6.930 combinaciones sobre NQ/ES/YM en 1 h con Top-30 de DESC como motor que
  elige mejor que el azar». No mueren:
  - los bloques de mecanismos con señal, medidos aparte;
  - las reglas sueltas medidas con su propio pre-registro.
- **NO_REPETIR:** construir estrategias intradía de alta frecuencia en índices eligiendo entre miles de combinaciones sobre DESC. Con
  costos canónicos y el roll bien hecho, lo elegido no le gana a lo elegido sobre precios permutados.

Aporte al referente: se evitó gastar el holdout de un motor cuya ventaja era un error de dato. Queda claro que la frecuencia alta en índices
no sale de la búsqueda masiva de reglas sin mecanismo.
