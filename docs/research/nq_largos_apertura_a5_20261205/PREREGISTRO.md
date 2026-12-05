# NQ_LARGOS_APERTURA: confirmar en el HOLDOUT A5 las compras de la apertura de NQ (SOM_L + FRANKLIN_L) (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO CONGELADO (2026-12-05) — opción 2 de §6 con K27 levantado por Nico («Dale levanta k27»); la lectura vigente es la de §8. Etapa EF5 (confirmación) en los meses HOLDOUT de A5 de NQ (2008-01 → 2025-07), nunca leídos para esta
regla.
- Familia nueva `NQ_LARGOS_APERTURA` (padres `SOM`, `FRANKLIN`, `MOTOR_MINI_BUILDER_INTRADIA`). **Pruebas: 1.**
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «Dale, prepará el pre-registro» de la confirmación regla por regla propuesta tras
  `motor_mini_builder_intradia_20261205/RESULTADO.md`.

Cambio respecto a falla previa:
- El builder intradía refutó (p_Fisher 0,88): elegir entre 350 reglas con efectos de ≈ 0,04 R/op es elegir ruido.
- Acá no se elige nada. Se congelan **dos reglas fijadas por su evidencia previa** y una sola salida.
- La canasta amplia que propuse (SOM y Franklin en los dos lados en NQ y ES, NYO en ES/YM) se descartó **antes de abrir nada**: en DESC
  da +0,013 R/op porque las ventas, ES e YM están en ≈ 0 (tabla de §2).

Antecedentes: F-SOM-QUANTLAB-NQ, F-FRANKLIN-NY-LONDRES-VWAP, F-SALIDA-TECNICA-REGALA-LA-GANANCIA, F-STOP-GRANDE-FRENTE-A-FRICCION,
F-MOTOR-MINI-BUILDER-INTRADIA-REFUTA, F-AJUSTE-FINO-NO-PAGA. Aperturas previas (HOLDOUT_VENTANAS.jsonl): SOM y FRANKLIN abrieron sólo el
**terminal** (desde 2026-10-01, `n_fijo` 0); su HOLDOUT A5 está intacto. RQ5 ya gastó el suyo, así que queda fuera.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K69:
- K27: plan de potencia antes de abrir (§5).
- K28: el simulador es `motor_intradia._simular`, calibrado contra la Fase 2.
- K34: fricción canónica de NQ (1,5455 pts).
- K58: el M1 de NT8 viene sellado en la apertura de la vela.
- Sesgo declarado: SOM_L, FRANKLIN_L y la salida se eligieron mirando DESC y el REP de este mes. Por eso el HOLDOUT A5 es la única
  muestra limpia.

## 1. Reglas congeladas (implementación `tools/kaggle_mini_builder/motor_intradia.py`, commit de este pre-registro)
- **SOM_L:** al cierre de la vela 09:30–09:35 (5 min, NY), cierre > EMA12 de 5 min → compra a la apertura de las 09:35.
- **FRANKLIN_L:** al cierre de las 10:00, cierre > máximo de Londres (03:00–09:30) y > VWAP de la sesión CME → compra a las 10:00.
- **Salida única (CIERRE_RTH_s1):** stop 0,5 × ATR14 diario previo; si no toca, cierre de la vela que abre a las 15:55. Sin filtro de
  contexto.
- **Ejecución:** si las dos señales disparan el mismo día, son dos operaciones (un micro cada una). R neto = (salida − entrada −
  fricción) / (0,5 ATR14).

## 2. Evidencia de desarrollo (DESC, misma salida; descriptivo, ya visto)
| Regla | n | R/op | t | <2020 | 2020+ |
|---|---:|---:|---:|---:|---:|
| NQ SOM_L | 1.348 | +0,039 | 1,54 | +0,015 | +0,089 |
| NQ FRANKLIN_L | 631 | +0,071 | 2,08 | +0,027 | +0,159 |
| (descartadas) NQ SOM_S, NQ FRANKLIN_S, ES FRANKLIN L/S, ES NYO_L, YM NYO_L | — | −0,035 a +0,010 | — | — | — |

En REP (MOTOR_MINI_BUILDER_INTRADIA, descriptivo), NQ SOM_L dio +0,071 con un exceso de +0,059 sobre comprar a las 09:35.

## 3. Prueba
- **Una sola apertura** del HOLDOUT A5 de la familia, a N fijo: todas las sesiones HOLDOUT de A5 de NQ (≈ 53 meses, ≈ 850 operaciones).
- Estadístico: media del R neto por operación de la canasta, con IC del 90 % agrupado por día.
- **CONFIRMA** si el límite inferior es > 0. **EN_CONTRA** si el superior es < 0. **NO_CONCLUYENTE** en el resto.
- **Control de exposición (descriptivo):** contra comprar a la misma hora todos los días HOLDOUT con la misma salida. Si el exceso no es
  > 0, la lectura es «deriva de la apertura», no mecanismo.

## 4. Justificación económica y cómo podría refutarse
- **Justificación:** la apertura de Nueva York concentra el flujo institucional. Cuando la primera vela cierra sobre su media corta, o el
  precio se acepta por encima de Londres y del VWAP, la continuación del día es más probable. En NQ, el sesgo comprador de la prima del
  índice se suma.
- **Refutación:**
  - (a) EN_CONTRA en el HOLDOUT A5;
  - (b) exceso sobre la exposición ≤ 0, que lo deja como deriva;
  - (c) R/op ≤ 0 en 2020+ dentro del HOLDOUT, el régimen donde está todo el efecto de desarrollo.

Diagnóstico de mecanismo: sin grilla (2 reglas, 1 salida, sin perillas libres). Se reporta operaciones por regla y por año del HOLDOUT
(episodios), solapamiento de días entre las dos reglas y su correlación diaria.

## 5. Potencia previa (bloquea)
Potencia previa: pot_nq_largos.csv: 9.4 ops/mes, R/op +0.049, sd 0.90, n para decidir 2096, 222.1 meses → NO: tarda 222.1 meses en decidir
(> 60): opera demasiado poco para su efecto (información por mes 0.0279) … | lectura de N 850 con la mitad del efecto: potencia 0.197 (NO
se abre)

Con N 850 y sd 0,9, la potencia de la lectura fija es:

| Efecto | Potencia |
|---|---:|
| +0,05 | 0,49 |
| +0,08 | 0,83 |
| +0,10 | 0,95 |

- El efecto de desarrollo de todo el período (+0,049) no se confirmaría con potencia.
- El de 2020+ (+0,09 a +0,16) sí, pero sólo ≈ 30 % del HOLDOUT A5 cae en 2020+.
- El forward secuencial tardaría ≈ 222 meses con el efecto completo.

## 6. Decisión que queda para Nico (K27 es una compuerta humana)
1. **Levantar K27 para esta apertura**, como se hizo con RQ5 el 2026-11-20.
   - Se gasta la única lectura del HOLDOUT A5 de SOM y de FRANKLIN con potencia ≈ 0,5 para el efecto de todo el período.
   - Un NO_CONCLUYENTE no mataría nada, pero la apertura queda gastada.
2. **Declarar la hipótesis de régimen** («desde 2020») y leer sólo los meses HOLDOUT de A5 desde 2020-01 (≈ 17 meses, ≈ 270 operaciones).
   - La potencia para +0,12 R/op es ≈ 0,8.
   - Es coherente con la regla «edges actuales» (ATJ-24), pero la ventana se eligió mirando desarrollo y hay que declararlo.
3. **No abrir:** las dos reglas van al forward mensual (`docs/forward/`) y al terminal, que ya vigilan SOM y FRANKLIN, sin tamaño real.
   - **Mi recomendación es esta, junto con preparar la opción 2 para cuando haya N.** Con +0,05 R/op y ≈ 9 operaciones por mes, ni el
     holdout ni el forward deciden pronto. Gastar la apertura ahora tiene más costo que valor.

Hasta la decisión: sin registro en `TRIAL_REGISTRY_GLOBAL.jsonl`, sin `registrar_apertura` y sin runner de holdout.

## 7. Adenda 2026-12-05: Nico elige la opción 2 y el plan de potencia la frena
Recalculé la opción 2 con las operaciones de desarrollo desde 2020 (las 651 de DESC/REP 2020+ del CSV adjunto):
- R/op +0,112 (SOM_L +0,089, FRANKLIN_L +0,159), sd 0,924.
- Frecuencia: 16,3 operaciones por mes, no 9,4.
- Meses HOLDOUT de A5 desde 2020-01 con datos (el M1 llega a 2026-11): 21. Son los 15 de 2020–2024, más 2025-09, 2025-10, 2025-12,
  2026-01, 2026-04 y 2026-09. Eso da N ≈ 342.

| Efecto supuesto | Potencia a α 0,05 |
|---|---:|
| +0,112 (completo) | 0,725 |
| +0,10 | 0,64 |
| +0,056 (mitad, encogido por selección) | 0,30 |

A α 0,10 sería 0,83, pero cambiar α es cambiar la semántica de validación, así que no lo toco.

**El §6.2 estaba mal calculado:** decía 270 operaciones y 0,8 con +0,12. Lo corrijo acá. `registrar_apertura` rechaza la apertura
(potencia < 0,8, K27) y no hay vía legítima de abrirla sin que Nico levante K27 de forma explícita. Además, la ventana 2020+ se eligió
mirando desarrollo; un levantamiento debería declarar el efecto completo como supuesto optimista.

En ese momento seguía en borrador, sin registro ni apertura (superado por §8).

## 8. Lectura congelada (vigente; reemplaza §3 donde difieran)
- **Autorización:** Nico, 2026-12-05, en el chat de la sesión: «Dale levanta k27». La compuerta K27 queda levantada **sólo para esta
  apertura**, con potencia 0,725 en el supuesto optimista (+0,112 R/op) y 0,30 con la mitad del efecto. Queda registrada en
  `plan.problemas_levantados_por_humano` de `HOLDOUT_VENTANAS.jsonl`.
- **Ventana:** las sesiones NQ en meses HOLDOUT de A5 entre 2020-01-01 y 2026-09-30 (21 meses). Embargo y TERMINAL no se leen. DESC,
  REP y EMBARGO se cargan sólo como historia causal: ATR14 de días previos y EMA de velas previas.
- **N fijo:** todas las operaciones de la ventana (plan ≈ 342). Una sola lectura; no se reintenta ni se ajusta nada.
- **Runner:** `python tools/nq_largos_apertura_a5.py leer`. Registra la apertura antes de cargar datos; `cargar_5m` gana el parámetro
  `bloques`, y por omisión sigue leyendo sólo DESC y REP.
- **Prueba (1, α 0,05 unilateral):** R neto medio por operación, con el desvío agrupado por día (suma de R por sesión).
  - CONFIRMA: el límite inferior del IC 90 % es > 0.
  - EN_CONTRA: el límite superior es < 0.
  - NO_CONCLUYENTE: el resto.
- **Descriptivo:**
  - por regla;
  - exceso sobre la exposición (comprar a la misma hora todos los días HOLDOUT, misma salida);
  - episodios por año y meses positivos;
  - días con las dos reglas.
- Refutación (a)–(c) como en §4.
