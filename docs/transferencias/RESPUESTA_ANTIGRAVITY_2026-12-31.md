# Respuesta de Antigravity — Índice de investigación de binarias y estado FX (`2026-12-31`)

Estado: VIGENTE.
Responde al pedido de Nico del `31/12/2026` en [`TRASPASO_ANTIGRAVITY_2026-12-30.md`](TRASPASO_ANTIGRAVITY_2026-12-30.md).
Rama: `gemini/ticks-forex-y-binarias-20261230` (sin reescribir historia remota; rebase limpio sobre `2cfee1be9`).

> **Garantía de sellado y seguridad:** cero credenciales, cero tokens, cero datos crudos privados y **cero resultados de `REP` o `HOLDOUT`** en toda la línea de binarias. *(Nota: el commit `b373510b5` en esta rama corresponde a la lectura única `REP` separada de la cartera global Scherman `S3+S1`, no a binarias.)*

---

## 1. Pruebas históricas con datos Dukascopy (sólo `DESC` A5 `< 2026-09-30T22:00:00Z`)

Todas las corridas abajo están **separadas de las observaciones de plataformas**. Incluyen descartes (`NO_REPETIR`) e investigación en curso.

| Carpeta | Contenido (informes, código y tablas) | Commits | Veredicto / Factores |
|---|---|---|---|
| `docs/research/binarias_y_fuerza_de_monedas_20261230/` | Base previa de Claude (`IDEAS.md`, `EXPLORACION.md`, `examen.py`, `medir.py`, `segunda.py`, `*.csv`, `*.json`) | Base de rama | Fuerza de monedas y primeras pruebas binarias (`F-BINARIAS-JUSTO-EL-PEAJE`, `F-TOKIO-GOTOBI-AL-SEGUNDO`) |
| `docs/research/binarias_ticks_spot_20261230/` | `IDEAS.md`, `EXPLORACION.md`, `RESULTADOS.json`, `GOLD_REOPEN_8Y_RESULTADOS.json`, **`colab_fx_binary_5dec_desc.py`** *(agregado en este cierre)* | `9ece75937` + este commit | **Descartes (`NO_REPETIR`):** `F-BINARIAS-SPOT-CONTINUAS-NO` (operativa continua 5s–5m en ticks spot no paga el peaje) y `F-GOLD-REOPEN-SEC-NO` (reapertura oro 8,75 años al segundo no sobrevive) |
| `docs/research/binarias_eventos_y_brokers_20261230/` | `IDEAS.md`, `EXPLORACION.md`, `RESULTADOS.json`, `GBPUSD_EOM_SEC_RESULTADOS.json`, **`colab_binarias_eventos_y_cartera_desc.py`**, **`colab_gbpusd_london_eom_sec_desc.py`** *(scripts agregados en este cierre)* | `da65e14b4` + este commit | **`PISTA_VIVA`:** `F-GBPUSD-LONDON-EOM-TICK` (`GBPUSD` corto tras `16:00 UK` en `EOM`, 2018–2026 `DESC`, `EV_74 +20,9 %`) |
| `docs/research/binarias_solape_y_fixes_20261231/` | `IDEAS.md`, `EXPLORACION.md`, `RESULTADOS.json` (`716` filas), **`colab_binarias_solape_y_fixes_desc.py`** *(agregado en este cierre)* | `c8d274ae8`, `be50644b8` + este commit | **`PISTA_VIVA`:** `F-WMR1600-EOM-GBP-EUR-BIN` (`GBPUSD WMR_1600UK EOM SHORT_FIX_1600 lat=60s h=1800s`: `n=59, WR 69,5 %, EV80 +25,1 % [t=+2,31], EV90 +32,0 %` vs `NON_EOM 47,2 %`; `EURUSD EOM` eco `WR 65,0 %, EV90 +23,5 %`). **Descartes (`NO_REPETIR`):** `F-FIXES-ECB-LBMA-Y-SWEEP-CONT-NO` (`ECB_1415CET`, `LBMA_1030/1500UK`, `SWEEP_CONT 44,8 %`) |
| `docs/research/fx_pistas_vivas_profundizacion_20261231/` | `IDEAS.md`, `EXPLORACION.md`, `RESULTADOS.json`, **`colab_fx_pistas_vivas_desc.py`** *(agregado en este cierre)* | `464119e9b`, `40a4a0884` + este commit | **Bloque B (`WMR_1600UK EOM` en ticks/s1, `2018–2026-07`):** `F-WMR1600-EOM-TICKS-ANATOMIA` — subida pre-fix `15:55→16:00 UK` (`+1,47` GBP / `+1,05` EUR pb) y reversión post-fix (`-2,02` / `-1,55` pb a `+30m`), exclusivo de `EOM` (`T-1 EOM` GBPUSD `EV80 -7 %..-19 %`). Canasta `GBPUSD+EURUSD 16:01 1800s`: `n=120, WR 65,8 %, EV80 +18,5 % (t=+2,36), EV90 +25,1 %`. **Bloque A (FX spot/prop, no binarias):** `F-FX-DN-EURJPY-GBPJPY-AUDIT-K33` (`11/11` años positivos `K33_1X +14,52 pb, t=+3,09`, `08:00 UTC +12,31 pb, t=+2,70`, meseta `45/45` positiva) y `F-FX-DN-VECINAS-JPY-NO` |

*(No se suben `run_colab_*.py` locales porque sólo envuelven rutas locales de Windows y manejo de credenciales de Kaggle/Colab.)*

---

## 2. Observaciones de plataformas y brokers (separadas de Dukascopy)

| Ruta | Tipo | Commit | Hallazgos principales |
|---|---|---|---|
| `docs/research/binarias_eventos_y_brokers_20261230/BROKER_AUDIT_LIVE.json` | Snapshot API en vivo (`03:00 UTC`) | Anterior en rama | Payouts reales y restricciones de Deriv / Kalshi en sesión Asia |
| `docs/research/binarias_eventos_y_brokers_20261230/BROKER_AUDIT_LIVE_PRELONDON.json` | Snapshot API en vivo (`05:31 UTC`) | `ba4c9e742` | Comparativa pre-Londres vs `03:00 UTC` (Deriv/Kalshi) |
| `docs/research/binarias_eventos_y_brokers_20261230/auditar_binarias_brokers.py` | Script público de sondeo (sin credenciales) | Este commit | Auditoría reproducible de endpoints públicos Deriv / Kalshi |
| `docs/research/binarias_eventos_y_brokers_20261230/brokers_manual_quotex_iq_pocket.csv` | Tabla comparativa manual | Este commit | Quotex, IQ Option (Binary = reembolso en empate; Digital = pérdida `100 %` en empate + cierre 30s antes) y Pocket Option (compresión payouts Asia `50–70 %`); los 3 prohíben bots en ToS |
| `docs/research/binarias_solape_y_fixes_20261231/EXPLORACION.md` (§1) e `IDEAS.md` | Snapshot UI Quotex Demo (`2026-12-31 14:30 UTC`) | `c8d274ae8`, `be50644b8` | Pares reales (no-OTC) en solape LDN–NY: `EUR/JPY 92%/92%`, `AUD/JPY 92%/90%`, `EUR/AUD 87%/90%`, `EUR/GBP 86%/90%`, `GBP/USD 86%/90%` (`1+m / 5+m`). Función nativa `OPERACIÓN PENDIENTE` (sin bots). `5 s` sólo OTC en Quotex |

---

## 3. Pendientes, trabajos en curso y contexto FX relacionado

- **Binarias — verificación pendiente en cuenta real:** comprobar en **cuenta real** de Quotex / IQ Option (Binary, nunca Digital) / Pocket Option el payout exacto y que no congelen entradas en `15:59–16:01 UK` del último día hábil del mes (`EOM`).
- **Binarias — `REP` y `HOLDOUT`:** permanecen **sellados** (`0` lecturas).
- **Trabajo en curso — datos ticks FX (no binarias):**
  - `EURJPY` (`2023-01-02..2026-09-30`): descarga JForex completa (`189.085.702` ticks, `45` `ticks` + `45` `s1`, `0` días sin datos, `0` desordenados, `0` puntas inválidas, corte `< 2026-09-30T22:00:00Z`). Subida **privada completada** en Kaggle (`nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231`, `2,51 GB` zip); manifiesto en `docs/transferencias/manifiestos_tanda1/EURJPY_2326_MANIFIESTO.json`. *(Archivos locales intactos; ~`12 GB` liberables cuando Nico confirme borrar `.bin`, `.cache\EURJPY` y staging.)*
  - `GBPJPY` y `EURGBP` ticks: pendientes de descarga en JForex.
- **Otros cierres FX relacionados ya publicados en esta rama (mismo día):**
  - `6f688f9ee`: Tanda 1 ticks FX/oro `2018–2022` completos y privados en Kaggle (`EURUSD`, `GBPUSD`, `XAUUSD`, `505,57M` ticks, `0` errores).
  - `acb741da6`, `a43cb404c`, `f3798c509`: Puntos 1–4 Forex Props (`forex_cross_asset_y_rebal_eom_20261231`, `forex_rupturas_regimen_macro_20261231`, `forex_limite_ticks_fillthrough_20261231`).
  - `71304579a`: 6 mejoras de herramientas FX/cloud + `guia_prop` consultiva no-descartante en `edgelab cuenta` (`68` datasets vivos, `32` símbolos en `config/kaggle_catalog.json`).
