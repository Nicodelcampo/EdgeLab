# CRIPTO_DEADBAND_V2: banda muerta de rebalanceo sobre la cartera V2 (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO. Se commitea antes de correr.
- **Autor:** Claude (pauta 2.1 de `cripto_hibrido_v31d_v24h_20261206/PAUTAS_AUDITORIA_Y_APLICACION_CLAUDE.md`).
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `CRIPTO_BUILDER_V2`, regla de EJECUCIÓN; la señal no cambia. **Etapa:** EF2 (exploratorio, sólo DESC).
- **Herramienta:** `tools/cripto_deadband_v2.py`.

Antecedentes:
- **Cartera:** V2_COMBO_UNIT (50 % V2 1D + 50 % V2 4H limpio), la que confirmó el HOLDOUT A5.
- **Costos:** la pata 4H rota 6,96× por mes y la 1D ~2×; los costos se comen ~20 % del bruto.
- **Auditoría del 2026-12-06 (este mismo día):** el HÍBRIDO (V3) no le gana a V2 en DESC (ΔSharpe −0,07, IC95 [−0,24; +0,09]). Por eso
  se mejora V2, no V3.

Cambio respecto a falla previa:
- **Regla:** no ejecutar cambios de peso chicos. El peso ejecutado de cada moneda se queda en el anterior si |objetivo − anterior| < banda.
  Si el objetivo es 0 (la moneda salió de la selección o del universo), se cierra siempre.
- **Causalidad:** usa sólo el peso ejecutado anterior y el objetivo actual. El simulador sigue desplazando los pesos un período (`shift(1)`).
- **Variantes, fijadas antes de mirar:** banda 0 (base), 0,01 y 0,015. Se aplica igual a las dos patas.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: selección. Son 2 variantes y no se elige por P&L máximo: hay regla de decisión previa.
- K60: muestra fija (DESC de A5, perps PIT 2021–2026).

Potencia previa:
- DESC tiene ~1.150 días. El efecto esperado es un ahorro de costo de ~0,1–0,3 de Sharpe, del orden del error estándar de una diferencia
  de Sharpe con correlación ~0,99 entre variantes (IC95 de ±0,15 medido hoy entre V2 y HÍBRIDO).
- Se lee con bootstrap apareado por bloques de 21 días (2.000 réplicas).

Diagnóstico de mecanismo:
- Se reportan rotación por mes, costo total, P&L de precio, P&L de funding y exposición neta máxima por pata.
- La exposición neta no debe pasar de 0,05; si pasa, la banda rompe la neutralidad y la variante se descarta.

## 1. Justificación económica
- **Momentum de 14 días con escalonado (S5/S10):** cambia de a poco cada día. Muchas órdenes chicas pagan costo completo y aportan poca
  señal; recortarlas debería subir el neto sin tocar el bruto.

## 2. Cómo podría refutarse
- **Regla de decisión, fijada antes:** una banda se ADOPTA sólo si cumple las tres:
  - en DESC, el Sharpe neto taker es ≥ al de la base;
  - el P&L neto USD/mes es mayor;
  - el bootstrap apareado da `P(ΔSharpe ≤ 0) ≤ 0,30`.
- **Si ninguna cumple, se queda la base.** Entre las que cumplen, se adopta la de menor banda (menos cambio), no la de mayor P&L.
- **REP no se usa para elegir.** Se reporta después, como réplica de la banda adoptada.
- **Sin cambios:** el HOLDOUT A5 y el terminal no se tocan.

## 3. Contador
- 2 pruebas (bandas 0,01 y 0,015) en `TRIAL_REGISTRY_GLOBAL.jsonl`, campaña `cripto_deadband_v2_20261206`.
