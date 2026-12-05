# Diseño unificado del Motor, Generador Viable y Fábrica SQX (2026-12-01)

Estado: PROPUESTA DE ARQUITECTURA Y OPERACIÓN (auditoría Antigravity, basada en leyes empíricas del Meta-Simulador V2/V3).

## 1. El diagnóstico: el eslabón roto entre los tres motores de EdgeLab
Hasta hoy coexistían tres piezas separadas sin retroalimentación real:
1. **Meta-Simulador histórico (`edgelab/metasimu`):** demostró en el pasado (`2010..2025` en `DESC+REP` y en `HOLDOUT A5`, `Sharpe = 0,84`, `t = 1,73`) qué hace que un motor funcione fuera de muestra y cuándo decae.
2. **Generador Viable (`edgelab/research/generador_viable.py`):** genera reglas filtradas sin signo (`G0–G7`), pero se probó sólo en 4 clones muy correlacionados (`NQ, ES, YM, RTY`, `ρ = 0,87`) y **no pasa por el simulador en el pasado** antes de lanzarse.
3. **Fábrica SQX (`tools/fabrica_sqx.py`, `ADENDA_V3`):** evalúa estrategias de forma estática en un bloque `DESC` único exigiendo `Sharpe_DESC ≥ 2,5` para confirmar de una vez — llevando al cuello de botella `SIN_POTENCIA_PREVIA` y mezclando reglas viables con familias contaminadas por costos (`6J`) o por `V2 = 3,0`.

La premisa operativa que unifica el sistema es simple:
> **El edge no es una estrategia aislada ni un umbral fijo en `DESC`: el edge es el proceso (generador + selector diversificado + regeneración). El simulador de EdgeLab en el pasado determina si podemos confiar en lanzar hoy lo que ese proceso selecciona.**

---

## 2. Qué leyes empíricas estableció el Meta-Simulador (y sus límites)
Los experimentos `V2`, `V2-Holdout (K66)` y `V3-T` (con corrección `6J` verificada) dejan 7 reglas de ingeniería obligatorias:

1. **La ventaja está en regenerar el proceso, no en congelar reglas:** una cartera congelada decae a `Sharpe ≈ 0` hacia el año `9–11`; regenerada cada `12 meses` sostiene `Sharpe ≈ 0,55–0,84` en `DESC+REP/HOLDOUT` (aunque bajando de `0,66` a `0,45` en `DESC+REP` tras corregir el bug `6J`).
2. **Simplicidad en la selección (`P1/P2` > `P5`):** ordenar por `t` con topes de diversificación (`≤ 2` por activo, `≤ 4` por arquetipo) mejora la cobertura de activos (`5,4 → 8,2` activos) y el exceso OOS sin sobreajuste.
3. **La cantidad óptima `K*` es acotada (`K ≈ 8–12`):** subir de `K = 10` a `K = 25` con estrategias del mismo universo correlacionado no sube el timing ni la razón de información; sólo diluye concentración.
4. **La palanca dominante de `N_eff` es `N_clases_independientes`, no `N_estrategias`:** en 4 índices (`ρ = 0,87`), `4` mercados colapsan a `N_eff ≈ 1,11` mercados. Pasar a `8–10` futuros multi-clase (`ES/NQ + ZN/ZB + 6E/6J/6B + CL/GC`, `ρ ≈ 0,15`) multiplica `N_eff` por `3,4×–4,8×`.
5. **Tenencia compatible con fricción real (`edge_requerido ≤ 0,07`):** las reglas intradía cortas (H1 con alta rotación) mueren por fricción salvo anomalías de flujo muy focalizadas (`F15` Gotobi con costo real sigue positivo). Las tenencias de **sesión completa** (prop-safe `≤ 16:40 NY`) y **swing D1/multi-día** (broker propio) mantienen el costo debajo del `7%` del movimiento típico.
6. **Exceso de caja nativo (`K66`) y `timing_neto`:** nunca evaluar retornos totales apalancados en ETFs ni rankear por `r_timing` bruto (que cancela 100% de la rotación `C`). Toda decisión de proceso debe mirar `RX` (exceso de caja) y `RT_NET = r_timing - C_1x` medidos de forma estrictamente causal (`< origen`).
7. **Custodia y paridad de instrumentos:** Dukascopy `USDJPY` es recíproco (`1/6J`) de CME `6J`, con relojes `UTC` vs `EST+07` y huecos históricos (p. ej. petróleo `2013`). Para índices EE. UU. preferir futuros NT8 (`FUT_*_EST7`).

---

## 3. Arquitectura unificada en 3 capas

```
  [Capa 1: Generadores Viables]
   ├─ Carril A (Prop Firms, flat <= 16:40 NY):
   │    generador_viable v3 (`plantillas_multiclase_v3.json`) + SQX T5 (J01..J06)
   │    Compuertas sin signo: G0 causalidad, G1 <= 0.08 R, G2 edge_req <= 0.07, G3 N >= 30, G5 prop, G6 sin NO_REPETIR
   └─ Carril B (Broker Propio / Swing D1+):
        SQX T5 (J07, J08) + V3-T mapeado a futuros (ZT/ZF/ZN/6J/6E/CL/GC/ES/NQ) + Cripto CM4/OFI
             │
             ▼
  [Capa 2: Selector Estandarizado Causal (P_sel)]
   Por origen anual y = 2012..2026, usando SOLO datos < y-01-01:
   - Filtra edge_requerido <= 0.07 y n_IS >= 160 días
   - Ordena por t(RX_IS) o t(neto_IS)
   - Aplica topes: <= 2 por instrumento, <= 4 por arquetipo, |corr_IS| <= 0.50, K = 8..12
   - Pesos 1 / vol_IS (paridad de riesgo entre puntos/ticks distintos)
             │
             ▼
  [Capa 3: Compuerta Histórica de Lanzamiento (`edgelab/metasimu/validador_proceso.py`)]
   Evalúa el MISMO proceso en orígenes históricos OOS + placebos (10 semillas):
   - Exceso OOS (`Sh_oos`, `t`, `IC95%`, `% orígenes positivos`)
   - `timing_neto` OOS (`> 0` obligatorio)
   - Concentración ex ante (`<= 35%` en un activo) y curva de decaimiento por antigüedad
   - Posterior bayesiano `P(Sh_proc > 0)` (prior conservador N(0, 0.35²))
   - Percentil contra procesos placebo idénticos (>= P90 para aprobar)
             │
             ▼
  Veredicto de lanzamiento presente:
   ├─ APROBADO_LANZAR : Sh_oos >= 0.40, t >= 1.645, origenes_pos >= 65%, timing_neto > 0, placebo >= P90
   ├─ PILOTO_CHICO    : Sh_oos >= 0.25, t >= 1.00, origenes_pos >= 55%, timing_neto > 0, placebo >= P75
   └─ NO_LANZAR       : bloqueado (informa qué falta: N independiente, costo, timing o placebo)
```

---

## 4. Cómo operan los dos carriles concretos hoy

### Carril A — Cuentas Prop (Lucid / Topstep / Tradeify / MFFU)
- **Restricción física:** cierre obligatorio antes de `16:40–16:45 NY`, sin overnight ni hold de fin de semana; swaps CFDs eliminan a Carril 2 en FTMO.
- **Qué entra al motor:** reglas intradía de sesión completa (`18:01/03:00/09:31 -> 16:40 NY`), flujos diarios con ventana horaria fija (`F15`/`J01` Gotobi `03:00->09:55 JST`, `J02` Post-Gotobi, `J03` WMR fixing FX), y falsos quiebres multi-vela corregidos (`MC_AFS` / `J05`), expandidos a `8–9` futuros líquidos (`ES, NQ, ZN, ZB, 6E, 6J, 6B, CL`) para que `ρ̄` baje de `0,87` a `≈ 0,15`.
- **Compuerta antes de arriesgar evaluación:** `python tools/generador_viable.py generar config/generador/plantillas_multiclase_v3.json ...` + ingesta de SQX T5 → ejecutar `python tools/validar_proceso_pasado.py sqx`. Sólo si la compuerta histórica alcanza `APROBADO_LANZAR` o `PILOTO_CHICO` con `prop_todos = True` pasa a simulación de cuenta K28 (`cartera_operativa`).

### Carril B — Broker Propio / Futuros Reales Swing (multi-día)
- **Ventaja estructural:** permite retener noches, fines de semana y horizontes `D1–D10`, donde el Meta-Simulador (`V3-T`) concentra el exceso más limpio (`EMA20/100`, `DONCH50`, `TOM_L` fin de mes en tasas, `IBS/RSI2` en índices).
- **Mapeo directo a futuros reales:** reemplazar `SHY/IEI/IEF/TLT` por `ZT/ZF/ZN/ZB` (financiación implícita en el futuro, eliminando la ilusión `K66` y el riesgo de apalancamiento `2,5×–3×` sobre ETFs) y complementar con `CM4` cripto diario y las familias `J07–J08` de SQX T5.
- **Regeneración:** anual (`12 meses`) mediante el selector con topes `V3-T` (`≤ 2` activo, `≤ 4` arquetipo) y foto mensual congelada en `tools/forward_mensual.py`.

---

## 5. Qué se reemplaza respecto de propuestas previas
1. **Se descarta `MOTOR_V4` ("señal desmediada"):** el Sharpe de `timing = 1,29` de `V3-M` era `89%` fricción cancelada por el desplazamiento circular (`RT = +2,97%/año`, `COST1 = +2,63%/año`, `RT_NET = +0,34%/año`, `Sh = 0,15`). Seleccionar causalmente por `r_alpha` o `r_timing_neto` da `Sh = +0,14..+0,19` en 16 orígenes, inferior a `V3-T` (`+0,45`, `t = 1,57`).
2. **En `tools/fabrica_sqx.py` se agrega `edge_requerido` y `V2_honesta` (`≤ 0,07`):** se mantiene `V2_mov_friccion ≥ 3,0` por trazabilidad de `ADENDA_V3`, pero ningún generador o tanda nueva (T5+) debe admitir estrategias con `edge_requerido > 0,07`.
3. **La decisión de lanzar deja de depender de alcanzar `Sharpe DESC ≥ 2,5` en una sola foto estática:** la valida el comportamiento causal del proceso entero en orígenes rolling (`validador_proceso.py`), exigiendo placebo `≥ P90` y `timing_neto > 0`.
