# Propuesta: Extractor de Mecanismos desde el Builder de SQX hacia EdgeLab (2026-12-01)

Estado: PROPUESTA
Complementa a: [`SQX_HERRAMIENTAS_PARA_EDGELAB.md`](../SQX_HERRAMIENTAS_PARA_EDGELAB.md), [`SQX_ROBUSTEZ_ESTANDAR.md`](../SQX_ROBUSTEZ_ESTANDAR.md) y `tools/sqx_builder_piloto.py`.
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

---

## 1. Propósito

Usar el **Builder** (y el **Validador / Embudo** y diagnóstico **SPP**) de StrategyQuant X como **motor de descubrimiento de mecanismos recurrentes** —no de selección de estrategias genéticas crudas—, aprovechando sus bloques y motores ya probados mientras EdgeLab mantiene el control de inferencia, partición A5 intercalada, costos canónicos y registro global de multiplicidad (`K51`).

---

## 2. Cuatro ajustes concretos al `BUILDER-PILOTO` actual

1. **Partición en 3 capas (evitar leer separación en Sharpe IS):**
   - **`2003-06-01 → 2008-12-31` (IS del Builder):** única ventana que ve y optimiza el algoritmo genético.
   - **`2009-01-01 → 2011-12-30` (OOS interno del Builder):** ventana cerrada para el genético; se usa exclusivamente para rankear el Top-200 OOS y medir la separación **Real vs Nulo**.
   - **`2012-01-01 → 2025-07-31` (EdgeLab A5 `DESC` + `REP`):** 100 % virgen para validar cualquier mecanismo destilado (holdout `>= 2026-10-01` sellado).
2. **Subir potencia de nulos (`5` nulos `barras` o `3` nulos × `2–3` activos ortogonales):**
   - Con `3` nulos en `1` activo, que el real supere a los 3 ocurre `25 %` por azar. Subir a `5` semillas (`b1..b5`) y/o replicar en `EURUSD`, `GC` y `CL` vuelve interpretable el *lift* real vs nulo.
3. ***Build template* «EdgeLab-Clean» (acotar el espacio antes de buscar):**
   - Máximo `2` condiciones de entrada por lado (árboles simples).
   - Piso estructural de riesgo `StopLoss >= 0,60 * ATR20_D1` y sin TPs micro (`>= 1,5 R` o salida por cierre/tiempo).
   - Costos canónicos reales por viaje redondo desde el Builder (`config/costos/costos_canonicos.json`), prohibición de lectura `D1 Shift0` (`Chart >= 1, Shift = Shift0`) y sólo bloques con paridad directa en Python/NT8.
4. **Prohibición de portar estrategias genéticas crudas:**
   - Jamás pasa a EdgeLab ni a NT8 una estrategia genética de 4–5 bloques y parámetros decimales finos. Sólo se extrae la **familia de mecanismo** y se reescribe como regla canónica de `1–2` parámetros redondos.

---

## 3. Qué va después del Builder: Validador (Embudo) vs Optimizador

| Herramienta SQX | ¿Se integra al flujo? | Rol exacto y reglas | Motivo (evidencia EdgeLab) |
| --- | --- | --- | --- |
| **Validador / Embudo (`Retester` + Cross-checks)** | **SÍ (selectivo)** | Corre **exclusivamente dentro de `<= 2011-12-30`** (nunca en `2012+`), aplicado **idénticamente** a `REAL` y a los `5 NULOS`, con **todos los filtros de `Rankings` apagados**: (1) *Higher backtest precision* M1/tick en `2009–2011`; (2) *Monte Carlo de retest* (spread ×2, slippage y ruido); (3) *Additional markets* en `2009–2011` sobre 1 mercado hermano (`GBPUSD` para `EURUSD`, `SI` para `GC`, `NG` para `CL`). | Elimina artefactos de resolución H1 y fragilidad micro sin introducir selección asimétrica, multiplicando la señal del *lift* antes de extraer XML. |
| **Optimizador clásico (Grid / Genético sobre salida del Builder)** | **NO** | Excluido del pipeline. | Re-optimizar una estrategia ya generada por un genético genera doble overfitting (`F-AJUSTE-FINO-NO-PAGA` y `F-SELECCION-EN-GRILLAS-GRANDES`). |
| **Optimizador modo *System Parameter Permutation (SPP)* / vecindad** | **SÍ (sólo diagnóstico en Etapa 4)** | Se ejecuta únicamente **después** de destilar la regla simple (`1–2` parámetros) y sólo en `DESC` (`K55/K56`), midiendo `N_eff` de variantes distintas y mediana de meseta (nunca eligiendo la mejor celda). | Sirve para confirmar que la regla simple destilada vive en una meseta amplia y no en un pico aislado. |
| **Walk-Forward Matrix / Optimization** | **NO** | Excluido de validación A5. | Sus ventanas contiguas pisan los bloques intercalados `REP` y `HOLDOUT` de A5; la estabilidad temporal se evalúa con A5 + meta-simulador. |

---

## 4. Arquitectura en 5 pasos (de SQX a EdgeLab A5)

```
[1. Builder SQX "EdgeLab-Clean"]  (IS 2003–2008 | OOS 2009–2011 | REAL vs NULO b1..b5)
               │
               ▼
[2. Validador / Embudo SQX <= 2011-12-30]  (idéntico en REAL y NULOS; sin filtros Rankings)
    • Higher precision M1/tick (2009–2011)
    • Monte Carlo retest (spread ×2 + ruido)
    • Additional market hermano (2009–2011)
               │
               ▼  Exporta Top-200 OOS (.sqx XML + retornos diarios 2009–2011)
[3. tools/sqx_extraer_mecanismos.py]
    • Normaliza XML → firma canónica (orden | indicadores | salida | simetría)
    • Descarta estrategias con D1 Shift0 (lookahead)
    • Agrupa clones por correlación diaria OOS (rho > 0,60 → 1 clúster)
    • Calcula Lift Real vs max(Nulos) + delta Sharpe OOS → PROMOVER / REVISAR / DESCARTAR
               │
               ▼
[4. Destilación humana + chequeo EdgeLab]
    • Verifica contra FACTORES.jsonl / tools/antecedentes.py (NO_REPETIR)
    • Reescribe a regla simple de 1–2 parámetros redondos + justificación económica
    • Diagnóstico opcional SPP de meseta en DESC (K55/K56, sin elegir pico)
               │
               ▼
[5. Validación ciega en EdgeLab A5 (2012-01-01 → 2025-07-31)]
    • Pre-registro + registro K51 antes de mirar P&L
    • Corrida en tools/tablas.py sobre los 14 futuros M1 reales (`edgelab-nt8-m1-futuros`)
    • Evaluación contra nulo de timing (`edgelab/metasimu/nulo_timing.py`, 100 desplazamientos)
```

---

## 5. Criterio mecánico de extracción (`tools/sqx_extraer_mecanismos.py`)

Un mecanismo `m` recibe estado **`PROMOVER`** únicamente cuando cumple simultáneamente:
1. **`lee_d1_shift0 == False`** (ninguna estrategia del clúster lee la vela D1 en formación).
2. **`clusters_real >= 2`** (aparece en al menos `2` clústeres independientes `rho <= 0,60` dentro del Top-200 OOS real).
3. **`lift_vs_max >= 2,0`** (`freq_real(m) / max_k(freq_nulo_k(m)) >= 2,0`, acotando frecuencia nula con suavizado de Laplace cuando es `0`).
4. **`delta_oos > 0`** (la mediana de Sharpe OOS `2009–2011` de los clústeres con `m` en `REAL` supera al máximo de las medianas OOS de `m` en los `NULOS`).

---

## 6. Checklist operativo para conectar con `tools/sqx_builder_piloto.py`

1. Ajustar `DESDE / HASTA` en `preparar()` de `sqx_builder_piloto.py` para usar `2003.6.1 → 2011.12.30` con OOS interno `2009.1.1 → 2011.12.30` y extender `CORRIDAS` a `b1..b5`.
2. Correr las tareas `Build` y el Validador acotado `<= 2011-12-30` con el mismo presupuesto sobre `REAL` y `NULO_b1..b5`.
3. Exportar los `.sqx` del Top-200 OOS (`user/mcp-work/builder_piloto/<corrida>/`) y las series de trades/retornos diarios `2009–2011`.
4. Correr:
   ```powershell
   python tools/sqx_extraer_mecanismos.py `
     --real user/mcp-work/builder_piloto/REAL `
     --nulos user/mcp-work/builder_piloto/NULO_b1 user/mcp-work/builder_piloto/NULO_b2 user/mcp-work/builder_piloto/NULO_b3 `
     --metricas docs/research/builder_piloto_20261201/metricas_oos.csv `
     --retornos docs/research/builder_piloto_20261201/retornos_oos.csv `
     --out docs/research/builder_piloto_20261201/MECANISMOS_CANDIDATOS.md
   ```
5. Pre-registrar cada mecanismo `PROMOVER` destilado antes de tocar `2012–2025-07` en EdgeLab (`edgelab-nt8-m1-futuros`: `NQ, ES, YM, GC, RTY, EMD, CL, NG, SI, HG, 6E, 6B, ZB, ZN`).
