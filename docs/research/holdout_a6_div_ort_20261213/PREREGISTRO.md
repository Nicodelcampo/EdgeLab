# Pre-registro: lectura única `HOLDOUT A5` bajo A6-2 para `DIVERSIFICACION_ORT_20261213` (`5` celdas BH)

Estado: PRE-REGISTRO
Fecha: 2026-12-13
Etapa del embudo: EF4 (lectura única `HOLDOUT A5` bajo protocolo A6-2 para las `5` celdas sobrevivientes BH `q <= 0,10` de `DIVERSIFICACION_ORT_20261213`; `TERMINAL >= 2026-10-01` 100% sellado).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 lectura única A6-2 sobre `HOLDOUT` de `edgelab.holdout.a5_bloque` con `TERMINAL >= 2026-10-01` 100% sellado; §3 costos canónicos `edgelab.costos` y K33 declarado para `GC` dentro de `costos.estimados_permitidos`, más spread real `ask - bid` medido en M1 Dukascopy; §4/#11 dos preguntas + `K61` rezago causal en VIX; §K68 `excluye` ventanas con empalme `roll_nt8`).
Antecedentes: `tools/antecedentes.py`: `DIVERSIFICACION_ORT_20261213` (`DESC+REP`: `FTQ_VIX__GC` `+0,408 R/op, q_BH=0,075, pm p=0,02`; `VOLCOMP_M1__DEUIDXEUR` `+0,158 R/op, q_BH=0,075`; `VOLCOMP_M1__FRAIDXEUR` `+0,142 R/op, q_BH=0,075`; `VOLCOMP_M1__JPNIDXJPY` `+0,150 R/op, q_BH=0,075`; `TT_M1__JPNIDXJPY` `+0,205 R/op, q_BH=0,090`), `INTL_MODERNO_IBS_TEMP` (`HOLDOUT A5`: `TEMPORADA_INTL4` `Sh=1,75, p=0,0032`), `IDEAS_BARATAS_T1` (`HOLDOUT A5`: `IBS__RTY +0,237 R`, `IBS__YM +0,219 R`), y `NO_REPETIR`: `F-DONCH-GC-HOLDOUT-NO`, `F-TRANSFER-TESOROS-FIN-MES-OTRAS-CLASES`, `F-CRASH-VIX-INVERTIDA-REFUTADO`, `F-FILTROS-CONTEXTO-SIN-FILTRO`, `F-MOTOR-SWING-PROP`, `F-TEMPORADA-RESULTADOS-VARIANTES-NO`.
Cambio respecto a falla previa: en cumplimiento de `NO_REPETIR`, no se reabren familias ya gastadas (`IDEAS_BARATAS_T1`, `ATH_PLANTILLAS`, `INTL_MODERNO_IBS_TEMP`), no se prueban variantes de grilla ni se transfieren reglas descartadas; se leen únicamente en una sola apertura A6-2 las `5` celdas congeladas que superaron `Benjamini-Hochberg (q <= 0,10)` en `auditoria_y_diversificacion_20261213`, manteniendo exactamente los parámetros, rezago causal K61 (`fecha_vix < fecha_sesion`) y exclusión K68 de empalme (`roll_nt8`) definidos en `DESC+REP`.
Potencia previa: cada celda `VOLCOMP_M1` dispone de ~`65–85` ops en `HOLDOUT A5` (`~32 meses` `2016–2026-09`), `TT_M1__JPNIDXJPY` dispone de ~`30–40` ops y `FTQ_VIX__GC` de ~`20–30` episodios en `~60 meses` `2008–2026-09` (potencia individual ~`0,18–0,40` para la mitad del efecto `DESC+REP`, `~0,55+` en la canasta `VOLCOMP_M1_3`); se declara explícitamente lectura informativa A6-2 (`informativa=True`) autorizada por Nico el 2026-12-13.

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  1. **`FTQ_VIX__GC` (Oro `GC` M1 NT8):** prima de *Flight-to-Quality* hacia oro refugio cuando la volatilidad implícita de renta variable (`VIX[d_prev] >= 20` y `VIX[d_prev] > 1,20 × SMA20(VIX)[d_prev]`) entra en pánico agudo; descorrelacionada/negativa frente al peor 20% de meses bursátiles.
  2. **`VOLCOMP_M1` (`DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`):** expansión tras compresión extrema de volatilidad implícita global (`z-score 6d(VIX)[d_prev] < -1,0`, rezago causal `K61`), medida con spread real M1 pre-cierre `ask - bid` en bolsas de Europa y Japón.
  3. **`TT_M1__JPNIDXJPY` (Nikkei 225 M1):** efecto *Turnaround Tuesday* de liquidez en Japón tras lunes bajista (`(p_ibs - o)/ATR20 < -0,25` con entrada `14:55 JST`), sumando frecuencia semanal ortogonal a `IBS US`.
- **Cómo podría refutarse:**
  - Si en `HOLDOUT A5` una celda o `VOLCOMP_M1_3` rinde `R neto <= 0`, se anula bajo costo adverso (`adverso` / `2x spread`), no supera su placebo de momento (`REPS=400`), o no aporta mejora marginal / estabilidad sobre la Super-Cartera Limpia en `HOLDOUT A5` usando pesos ex-ante de `DESC+REP`.

## Reglas congeladas (`5` celdas A6-2)

1. `FTQ_VIX__GC`: futuro `GC` M1 NT8 (`costos.estimados_permitidos` K33 declarado), `VIX[d_prev] >= 20` y `> 1,20 × SMA20`, apertura a `c16` sesión `d+4`, sin solapamiento (`d = e+1`), excluyendo empalmes K68.
2. `VOLCOMP_M1__DEUIDXEUR`: Dukascopy M1 (`Europe/Berlin`, `09:00–17:30`, cierre `17:25`), `z6(VIX)[d_prev] < -1,0`, compra `o[d]` a `c[d+2]`, spread real `ask - bid`.
3. `VOLCOMP_M1__FRAIDXEUR`: Dukascopy M1 (`Europe/Paris`, `09:00–17:30`, cierre `17:25`), misma regla congelada.
4. `VOLCOMP_M1__JPNIDXJPY`: Dukascopy M1 (`Asia/Tokyo`, `09:00–15:00`, cierre `14:55`, `min_velas=220`), misma regla congelada.
5. `TT_M1__JPNIDXJPY`: Dukascopy M1 (`Asia/Tokyo`, `09:00–15:00`, `14:55 JST`), lunes (o martes tras feriado `days > 2`) con `(p_ibs - o)/ATR20 < -0,25` hasta primer `p_ibs[j] > p_ibs[d]` (tope `4` sesiones), spread real `ask - bid`.

K68: excluye — en `GC` M1 NT8 se excluyen todas las ventanas de operación y placebo que cruzan un empalme de contrato vía `edgelab.metasimu.roll_nt8`; los índices M1 de Dukascopy son continuos sin empalme de contrato.
Diagnóstico de mecanismo: no aplica búsqueda de grilla — se leen `5` celdas congeladas (`n_efectivo = 1` por celda) únicamente en `HOLDOUT` de `edgelab.holdout.a5_bloque` con `TERMINAL >= 2026-10-01` 100% sellado y registro previo en `HOLDOUT_VENTANAS.jsonl` vía `registrar_apertura_a6`.
Pregunta 1: serie mensual neta (`R neto/op`, `R/mes`, `Sharpe` con `IC90`, `p_boot`) y `BH (q = 0,10)` sobre las `5` celdas + canasta `VOLCOMP_M1_3` + evaluación incremental sobre la Super-Cartera Limpia en `HOLDOUT A5` con pesos `1/SD` ex-ante de `DESC+REP`.
Pregunta 2: exceso frente a placebo de momento (`B = 400`, mismo horizonte y sin solapamiento/empalme dentro de `HOLDOUT A5`) para cada una de las `5` celdas.
Frecuencia: ~`2,5` ops/mes por celda en `VOLCOMP_M1`, ~`1,0` op/mes en `TT_M1__JPNIDXJPY`, y ~`0,4` ops/mes episódicas en `FTQ_VIX__GC` (`~9` ops/mes combinadas en la fase M1 común); se reportan frecuencias exactas, `R/mes` y contribución a la Super-Cartera.
