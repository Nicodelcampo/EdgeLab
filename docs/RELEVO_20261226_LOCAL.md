# Relevo de sesión local (2026-12-26) — Continuar en otra PC

Fecha: 2026-12-26
Estado: VIGENTE
Rama de este relevo: `research/flujos-ortogonales-y-datos-20261226` (base: `origin/claude/vibrant-clarke-s9z6e2` en `5b5b1848b`).

Guía autocontenida para que otro agente (en otra PC o en la nube) retome exactamente donde quedó esta sesión sin perder contexto.

---

## 1. Mapa de ramas y PRs vivos

| Rama | Estado | Qué contiene |
| :--- | :--- | :--- |
| `claude/vibrant-clarke-s9z6e2` | PR #240 (nube activa) | Línea principal de Claude (`5b5b1848b`: `historia_oculta_20261226`, `PEDIDO_DATOS_2026-12-26_nube_a_local.md`). |
| `research/descubrimientos-edge-20261226` | **PR #241 abierto** (`dfc77fc80`) | Todos los descubrimientos de edge y rentabilidad ya verificados (`RUPTURA_PREVIA`, Stack Anti-Copy V2, `P1`, `P2`, `P3`, `DIAGNOSTICO_Y_RUMBO.md` y [`docs/transferencias/DESCUBRIMIENTOS_EDGE_2026-12-26_local_a_nube.md`](transferencias/DESCUBRIMIENTOS_EDGE_2026-12-26_local_a_nube.md)). Verificado con `indices.py --check`, `docs_index.py --check` (`0` problemas) y `25 passed`. |
| `research/flujos-ortogonales-y-datos-20261226` | **Esta rama (PR nuevo)** | Scripts listos para **Hilo 1** (`tools/kaggle_flujo_60s_20261226/`) y **Hilo 2** (`tools/flujos_ortogonales_3patas_20261226.py`) + este relevo. |
| `research/ruptura-previa-anticopy-20261225` | `origin` (`e946fe4cc`) | Contiene `nt8/strategies/EdgeLabTRZV2_AntiCopy.cs` (WIP — pendiente depuración de paridad `NQ`/`MNQ`, **Hilo 3**). |

---

## 2. Hilo 1 — Dataset privado Kaggle `nicolasbuttaro/edgelab-flujo-60s-20261226`

Responde a [`docs/transferencias/PEDIDO_DATOS_2026-12-26_nube_a_local.md`](transferencias/PEDIDO_DATOS_2026-12-26_nube_a_local.md).

### Lo que YA está hecho
- **Contraste completo disco vs Kaggle (no hace falta re-descargar el núcleo en NT8):**
  - `YM, RTY, GC, 6E, 6J, 6B, ZB, MBT` (ticks reales con `aggressor`, `bid_ticks`, `ask_ticks`, `2025-08` — `RTY` desde `2025-10` — hasta `2026-09-25/30`, ya sin holdout) **ya están** en `nicolasbuttaro/edgelab-liquid-ticks-20261014`.
  - `6J_M1_nonadj_utc.parquet` (`82,4 MB`, `6.607.316` filas desde `2006-12-07`, índice `datetime64[us]`) **ya está** en `nicolasbuttaro/edgelab-nt8-m1-6j-nkd`.
  - **No existen ticks anteriores a julio de 2025** ni en disco ni en Kaggle.
  - **Sólo faltan ticks de `CL, SI, ZN`** (requieren descarga manual en NT8 hasta `2026-09-30` si se quieren sumar en v2).
  - **Dukascopy / JForex no sirve** para flujo agresivo (solo quotes `bid/ask`, sin `Last` ni `aggressor`).
  - **Opciones intradía (`SPX`/`SPY`/`QQQ`):** no existen ni en disco ni en Kaggle (sólo VIX diario).
- **Kernel privado ya empujado y corriendo en Kaggle:**
  - ID: **`nicolasbuttaro/edgelab-flujo-60s-20261226-build`** (versión 1, estado **`KernelWorkerStatus.RUNNING`** al 2026-12-26 11:49 -03:00).
  - Código: `tools/kaggle_flujo_60s_20261226/run.py` + `kernel-metadata.json`.
  - Qué hace (100% preparación de datos, **cero P&L**):
    - Aplica firewall por metadatos `< 2026-09-30 17:00 America/Chicago` y `trade_date < 20261001` sin abrir row groups del holdout.
    - Filtra `outside_regular == False`, mapea `aggressor int8 (1,-1,0) -> (buy,sell,unknown)`, convierte sentinel `-1` en quotes a `NaN`, reordena establemente dentro de cada row group si hiciera falta (registrando el conteo), y verifica conservación 100% (`trades`, `volume`, `buy+sell+unknown == volume`).
    - Genera `<INST>__60s.parquet` para `YM, RTY, GC, 6E, 6J, 6B, ZB, MBT`, `MANIFIESTO.json`, `INVENTARIO_LIQUID_TICKS.json` (incluyendo fechas de `ES`/`NQ` sin agregarlos) y `AUDIT_6J_M1.json` (auditoría de `6J_M1_nonadj_utc.parquet` vs `6E_M1_nonadj_utc.parquet` v2).

### Pasos exactos para cerrar el Hilo 1 (5 min)
1. Verificar fin del kernel:
   `kaggle kernels status nicolasbuttaro/edgelab-flujo-60s-20261226-build`
2. Descargar salida:
   `kaggle kernels output nicolasbuttaro/edgelab-flujo-60s-20261226-build -p <tmp_out>`
3. Revisar `MANIFIESTO.json` (`hasta <= 2026-09-30`, conservación OK, `saltos_atras_entre_row_groups`) y `AUDIT_6J_M1.json`.
4. Armar una carpeta limpia `<upload_dir>` con los `*.parquet`, `MANIFIESTO.json`, `INVENTARIO_LIQUID_TICKS.json`, `AUDIT_6J_M1.json` y `dataset-metadata.json`:
   ```json
   {
     "title": "EdgeLab Flujo 60s 20261226",
     "id": "nicolasbuttaro/edgelab-flujo-60s-20261226",
     "licenses": [{"name": "other"}],
     "isPrivate": true
   }
   ```
   Publicar **PRIVADO** (nunca `--public`):
   `kaggle datasets create -p <upload_dir>`
   y confirmar con `kaggle datasets status nicolasbuttaro/edgelab-flujo-60s-20261226`.
5. Crear `docs/transferencias/RESPUESTA_DATOS_2026-12-26_local_a_nube.md` (`Estado: RESPUESTA_COMPLETA`, `Fecha: 2026-12-26`) pegando la tabla de inventario, el slug privado y `MANIFIESTO.json` + `AUDIT_6J_M1.json`.

---

## 3. Hilo 2 — Explotación de los 3 flujos ortogonales a `NQ` (`MGC 0.30`, `SIL 0.30`, `6J/M6J Fix Tokio`)

- Script listo: **`tools/flujos_ortogonales_3patas_20261226.py`** (no alcanzó a terminar antes del cambio de PC; quedó interrumpido sin escribir `RESULTADO.md`).
- Qué mide (estrictamente `DESC < 2026-10-01`):
  - **Costos reales en ticks (`P3` `263 M` ticks + `LOTE2`):**
    - `MGC`: `sp_ent=3.88t`, `sp_ext=2.70t`, ½ spread RT `3.29t` + fee `$1.64` = **`USD 4.93/rt`**.
    - `SIL`: `sp_ent=2.95t`, `sp_ext=1.95t`, ½ spread RT `2.45t` + fee `$2.44` = **`USD 14.69/rt`**.
    - `6J`: `sp_ent=1.07t`, `sp_ext=1.06t`, ½ spread RT `1.065t` + fee `$4.30` = **`USD 10.96/rt`**.
    - `M6J`: 1/10 de `6J` (`USD 1.91/rt`, estresado `1.5x` y `2x`).
  - **Dos modos de `ATR20`:** `HIST_COMPLETO_DESC` (causal sobre historia continua pre-holdout evaluando **sólo días `DESC`**, alineado con `historia_oculta_20261226` / `5b5b1848b`) vs `SOLO_DESC_CONTIGUO` (paridad `P1`).
  - **Grilla de stops protectores:** `sin_stop, 0.40, 0.60, 0.80, 1.00 ATR` (chequeo intrabar M1 `H/L`).
  - **Reloj exacto `Asia/Tokyo` `09:55 JST` → `America/New_York`** (maneja DST de EE.UU. correctamente) y estrés de latencia `+1m / +5m / +10m` en `6J`.
  - **Simulación combinada con `TRZV V2` (`2020–2026 DESC`, 800 bootstrap bloques `5d`):** correlación diaria USD, Cuenta Cash, Lucid Flex `50K` (`$500` presupuesto, `$2k` EOD DD) y Lucid Flex `150K` (`$1.500` presupuesto, `$4.5k` EOD DD), columnas `MITAD / ENTERA / 1/4 / CERO`.

### Pasos exactos para correrlo en la otra PC
1. Disponer de los 3 parquets M1 (`< 2026-10-01`):
   - `GC_M1_nonadj_utc.parquet` (en `data/m1nt8/` o `nicolasbuttaro/edgelab-nt8-m1-futuros`)
   - `SI_M1_nonadj_utc.parquet` (`nicolasbuttaro/edgelab-nt8-m1-futuros`)
   - `6J_M1_nonadj_utc.parquet` (`nicolasbuttaro/edgelab-nt8-m1-6j-nkd`)
2. Extraer `DAILY_R.json` de `TRZV V2` desde `origin/research/descubrimientos-edge-20261226`:
   - `docs/research/fundedsync_anticopy_r2_trwn_20261225/DAILY_R.json` → `trwn_daily_r.json`
   - `docs/research/fundedsync_anticopy_r2_zvs_20261225/DAILY_R.json` → `zvs_daily_r.json`
   (y actualizar `STAGE_M1` / `DAILY_R_DIR` en `tools/flujos_ortogonales_3patas_20261226.py`).
3. **Nota de rendimiento:** en `_load_preholdout_m1` ya se quitó `.strftime` (ahora usa aritmética vectorizada). Si sigue lento (~2+ min), el cuello de botella es `detectar_rolls` o el `groupby("ses")` sobre 19 M de filas: filtrar primero por `ny_min` de la ventana operativa para las simulaciones intradía después de calcular `hi/lo/op/cl` diarios en una sola pasada, o liberar `D_gc`/`D_si`/`D_6j` de memoria tras cada activo.
4. Ejecutar `python tools/flujos_ortogonales_3patas_20261226.py` → genera `docs/research/flujos_ortogonales_3patas_20261226/RESULTADO.md` y `RESULTADO.json`.

---

## 4. Hilo 3 — Depurar paridad `NQ` vs `MNQ` en `nt8/strategies/EdgeLabTRZV2_AntiCopy.cs`

- Rama: **`origin/research/ruptura-previa-anticopy-20261225`** (HEAD `e946fe4cc`).
- Síntoma reportado por Nico: tras `e946fe4cc` (que puso `DailyMaxLossUsd=0`, `AllowOppositeReversal=false`, `V_V2 0955/Q65` y `Z_V2 VWAP2D/REV5`), **`NQ` dio peor curva que antes y `MNQ` pierde**.
- **Pista forense crítica ya encontrada** en el CSV de la PC anterior (`C:\Users\nicoc\Downloads\NinjaTrader Grid 2026-12-26 01-14 a. m..csv`; el previo es `01-09 a. m..csv`):
  - **Al parsear CSVs de NT8 en español**, quitar espacios con `.str.replace(r'\s+', '', regex=True)` porque los negativos vienen como **`'- 7680.00'`**.
  - **Ese `-$7.680` en 1 sola operación (`-384 pts` en `NQ`!) delata que el stop-loss NO protegió la posición.**
  - Filtrar **siempre `Entry time < 2026-10-01`** antes de calcular cualquier estadística.
- **Lista priorizada de bugs a auditar en `EdgeLabTRZV2_AntiCopy.cs`:**
  1. **Stop-loss / EOD huérfano:** `EnterMod` manda `EnterLong` + `ExitLongStopMarket` en la misma barra antes del fill; además `CheckStopFill` limpia `pos.Side = 0` si toca el stop aunque la posición real en NT8 siga abierta (sin stop ni cierre EOD). Arreglar el ciclo de vida de stops usando `SetStopLoss` o gestionando las órdenes dentro de `OnExecutionUpdate` y cerrando incondicionalmente si `Position.MarketPosition != MarketPosition.Flat` al `HardExitTimeET`.
  2. **Reloj NT8 (`Time[0]` = cierre de barra `1m`):** la barra `09:30:00` es `09:29–09:30` (premarket). Revisar `inRth`, `_rthOpen` y buckets de los agregadores.
  3. **Caché de UI de Strategy Analyzer:** NT8 recuerda el valor viejo `DailyMaxLossUsd = 900` aunque el código cambie el default a `0` — resetear defaults o verificar en UI.
  4. **Paridad exacta con Python Ronda 2:** `Z_V2` (`ExitLongLimit`/`ExitShortLimit` real a `VWAP2D` + chequeo `stillValid`), `T_V2_ORB20` (racha VWAP en `7m` y sizing `3/3` `1.5x`), y confirmar `Trading Hours: CME US Index Futures ETH` + `VixCsvPath` apuntando a un CSV pre-holdout (`vix_daily_preholdout.csv`).
- **Compilación local:** sintaxis estricta **C# 5** (sin `=>`, sin `$""`, sin `?.`), verificar con `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe` contra `NinjaTrader.Core.dll`, `NinjaTrader.Gui.dll` y `NinjaTrader.Custom.dll`, copiar a `...\NinjaTrader 8\bin\Custom\Strategies\EdgeLabTRZV2_AntiCopy.cs` y compilar con `F5` en NinjaScript Editor.

---

## 5. Frente cerrado (NO repetir)

- **Auditoría `ninjaorb.tradexlabs.io` (`Quant ORB X` / TradeX Labs):** veredicto **NO comprar**.
  - Las curvas de `ninjaorb.tradexlabs.io` cortan entre el **16 y el 28 de octubre de 2026** (`tradexlabs.io/orb`: `14/02/2026`; `orb.tradexlabs.io`: `09/07/2026` — y `V3.1` cayó `-16,5%` entre jul y oct 2026).
  - `$599–$1.200/año`, sin licencia vitalicia ni reembolsos, DLL cerrada, 0 live auditados, panel de configuración recortado (sin instrumento/comisiones/slippage) en el 100% de las capturas, 5 de 7 sistemas con `WR 80–87%` / `PF 1,12–1,33` (`AvgL/AvgW = 3,3x–5,2x`), `V1.1` NT arranca justo en `7/29/2025` (inflexión alcista de `TV V1.1`), y **telemetría obligatoria (`TradeX Collector`)** que envía órdenes y nombres de estrategia de **todas** las cuentas visibles en NT8 (incluyendo Sim).

---

## 6. Reglas innegociables
- **Cero lecturas de P&L `>= 2026-10-01`** (`HOLDOUT`/`TERMINAL`) ni `docs/research/HOLDOUT_VENTANAS.jsonl`. En cualquier CSV de NT8 filtrar `Entry time < 2026-10-01`.
- **Dataset `nicolasbuttaro/edgelab-flujo-60s-20261226` SIEMPRE privado.** Nunca subir parquets/ticks al repo.
- **No editar `nt8/strategies/instaladas_nt8/EdgeLabTRZ.cs` ni `edgelab/research/fundedsyncstack/*.py`**, y cero copia de código fuente comercial.
- **Windows PowerShell 5.1:** usar `;` (nunca `&&`).
- **Pendiente de verificación al mergear:** correr `python tools/indices.py --write` completo (en este push urgente sólo se corrió `docs_index.py --write` para ahorrar tiempo).
