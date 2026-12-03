# Pre-registro — EUROPE-BREAK Apertura Europea DST-Aware (@hooper.algo.fxx) en EdgeLab (2026-12-02)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — aplican K1–K56 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF2` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`ASIA_NQ`, `IB-MADONNA`, `ORB-V2-MC`, `F-ORB5-BRUTO-ESTABLE`, `F-REELS-20261108`, `F-STOP-GRANDE-FRENTE-A-FRICCION`).

Cambio respecto a falla previa:
1. Contra `F-REELS-20261108` (`[NO_REPETIR]`: ruptura del rango de Londres en oro con parámetros rígidos de reel): aquí se adapta el reloj con cambio de horario europeo estricto (`Europe/London` GMT/BST = `08:00 Londres` / `09:00 CET` todo el año, `08:00 UTC` invierno y `07:00 UTC` verano), se mide el tramo quieto pre-Europa `01:00–08:00 Londres`, se exige vela M15 **cerrada claramente** por encima/debajo (mechas no cuentan), stop por volatilidad con piso estructural (`0,75 * ATR20_D1`) y objetivos fijos `1.5 R` / `2.0 R`.
2. Se contrasta directamente contra el control pareado `EUR_BRK_CTRL` y se evalúa la sensibilidad de tamaño de rango (`rango_chico`, `rango_medio`, `rango_acotado`, `ventana_2h` + VWAP).

Potencia previa: Evaluación agregada sobre 5 futuros M1NT8 con historia desde 2006/2008 (`6E, 6B, NQ, ES, GC`, hasta `2025-07-31`; `conteo = 45` celdas totales <= 500 de K4). Criterio mínimo: `n >= 30`, fricción `<= 0,08 R`, superación de `EUR_BRK_CTRL` y p95 del nulo de búsqueda. *(Nota de alcance: BTC/ETH de crypto no están aún en `edgelab-nt8-m1-futuros`, por lo que esta corrida prueba la transferencia estructural del horario europeo sobre divisas, índices y oro reales).*

Diagnóstico de mecanismo: `tablas.py explorar` compara `EUR_BRK_M15_RR15`, `EUR_BRK_M15_BUF01` (buffer `0,10 ATR20`) y `EUR_BRK_M15_RR20` frente a `EUR_BRK_CTRL` y filtros causales en `edgelab.metasimu.confianza_v3` (`M = 45`) en `DESC`.

- **Justificación económica:** El tramo previo a la apertura europea (`01:00–08:00 Europe/London`) concentra compresión de liquidez nocturna; la apertura institucional de Londres/Frankfurt (`08:00 Londres / 09:00 CET`) inyecta flujo real de órdenes institucionales capaz de sostener expansión tendencial cuando la vela M15 confirma cierre fuera del rango quieto y no es una simple barrida de mecha.
- **Cómo podría refutarse:** (a) Si el breakout europeo M15 por cierre no supera al control invertido `EUR_BRK_CTRL` ni al p95 del nulo en `6E/6B/NQ/ES/GC` `DESC`; (b) si queda en `C4` bajo costos `1x/2x`.

## Definiciones a explorar (`45` celdas totales)
1. `EUR_BRK_M15_RR15` (cierre M15 fuera, SL `0,75 ATR20_D1`, TP `1.5 R`).
2. `EUR_BRK_M15_BUF01` (cierre M15 fuera + `0,10 ATR20` de confirmación clara, SL `0,75 ATR20_D1`, TP `1.5 R`).
3. `EUR_BRK_M15_RR20` (cierre M15 fuera, SL `0,75 ATR20_D1`, TP `2.0 R`).
4. `EUR_BRK_CTRL` (control pareado opuesto).
