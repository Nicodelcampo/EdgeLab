# M1 V4: diagnóstico y corrección de los dos motores

Estado: CERRADO_SIN_PROMOVER (2026-12-18). Sólo forma de mercado; DESC ES/NQ K68; no se abrió REP ni HOLDOUT; no se miró rentabilidad.
Frecuencia: diaria (una fila por sesión, 60–78 sesiones útiles por año).
Lectura en dos preguntas: Pregunta 1 (¿algún motor pasa los umbrales de M1_V3_PLAN?): no, ni V3 ni V4. Pregunta 2 (¿el fallo es del motor o del criterio?): las dos cosas; ver abajo.

Umbrales sin cambios (M1_V3_PLAN): AUC ≤ 0,65, error relativo P50/P95 ≤ 20 %, persistencia ≤ 0,15.

## Qué cambió en V4 (`edgelab/discovery/regimen_v4.py`)

- A: escala noche y día por separado, redondeo a tick estocástico (antes empujaba movimientos chicos a cero), donantes desde 2016, corrección de extremos tras redondear.
- B: perfil intradía móvil de 40 sesiones previas, innovaciones t de Student por activo, estado diario AR(1) con residuos empíricos y calibración (rho, escala, df) sólo en entrenamiento.

## Resultado (10 semillas por motor y año; AUC mediana, semillas que pasan ≤ 0,65)

| Año | A3 | B3 | A4 | B4 |
|---|---|---|---|---|
| 2022 | 0,842 (0/10) | 0,847 (0/10) | 0,784 (1/10) | 0,807 (0/10) |
| 2023 | 0,515 (10/10) | 0,515 (10/10) | 0,515 (10/10) | 0,523 (10/10) |
| 2024 | 0,561 (9/10) | 0,729 (2/10) | 0,610 (8/10) | 0,722 (0/10) |
| 2025 | 0,556 (10/10) | 0,608 (9/10) | 0,550 (10/10) | 0,667 (4/10) |

A4 mejora 2022 y empata el resto; B4 no mejora a B3. Fuentes: `runs/kreg4local/auc_v4.json`, `runs/kreg4local/auc_b4b.json`, `runs/kreg4local/diag.json`.

## Lo importante: el criterio por año choca con cualquier simulador causal

Cuantiles de q = rango del día / mediana de los 20 rangos previos (ES):

| | P50 | P95 | P99 |
|---|---|---|---|
| entrenamiento (3 años previos) | ≈1,0 | 2,0–2,4 | 2,4–3,6 |
| 2022 | 0,90 | 1,50 | 2,05 |
| 2023 | 1,11 | 1,85 | 2,09 |
| 2024 | 1,02 | 2,64 | 4,50 |
| 2025 | 0,95 | 3,19 | 4,40 |

La cola de "sorpresas" cambia mucho de año en año (P95 de 1,5 a 3,2). Un motor que sólo usa el pasado reproduce la cola media; por eso sobra cola en 2022 (P95 sintético ≈200 contra 141 real) y falta en 2025 (≈190 contra 362). La persistencia real también varía de 0,19 (2023) a 0,73 (2025). Ningún generador causal puede quedar a 20 % de ambos extremos sin adivinar el año.

En 2022 el discriminador separa por ancho de vela p99 y peso de la noche, no por el rango diario.

## Propuesta (para decidir; no aplicada)

1. Mantener los umbrales, pero medir cobertura: que el valor real caiga dentro de la banda 10–90 % de las semillas, por año, en vez de exigir la mediana sintética a 20 %.
2. Ofrecer el banco por régimen: mundos calmos, normales y de choque, con la cola de q de cada tipo; el descubridor se prueba en los tres.
3. A4 queda como motor de referencia; B necesita otro diseño de colas (choques de régimen de varios días), no más ajuste fino.
