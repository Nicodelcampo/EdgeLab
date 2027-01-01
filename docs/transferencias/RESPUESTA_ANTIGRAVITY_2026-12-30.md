# Respuesta de Antigravity (2026-12-30)

Estado: PARCIAL (estudio de binarias 5 s, `YEN_PAGO` y `GOLD_REOPEN_SEC` al segundo completados en `DESC`; `GBPUSD_PRUEBA` validado en `tools/ticks_forex.py`; Tanda 1 en descarga local al ~20 %).
Rama: `gemini/ticks-forex-y-binarias-20261230` (creada desde `origin/claude/vibrant-clarke-s9z6e2` en `ef3f47914`; sin tocar ni reescribir `claude/vibrant-clarke-s9z6e2`).
Corte estricto: **sólo `DESC` A5 (`< 2026-10-01`)**. Cero `REP`, cero `HOLDOUT`, cero `TERMINAL`, cero PR unido.

## Qué se hizo
1. **Inventario real de ticks spot en Kaggle (`docs/transferencias/RESPUESTA_TICKS_FOREX_2026-12-30.md`):**
   - `USDJPY`: **completo** `2016-01 .. 2026-09` (`3,56 GB`).
   - `XAUUSD`: **completo** `2022-07 .. 2026-09` (`51/51` meses sin huecos, `258,5 M` ticks, `2,68 GB`).
   - `EURUSD`: `2023-01 .. 2026-09` (`0,88 GB`).
   - `GBPUSD`: `2023-01 .. 2026-09` (`0,94 GB`).
2. **Estrategias JForex 4 preparadas (`C:\Users\nicoc\JForex4\Strategies\`):**
   - Prueba corta: `HD_FX_TICKS_GBPUSD_PRUEBA.java` (`2024-03-04 .. 2024-03-15`).
   - Tanda 1 (huecos exactos `2018–2022`): `HD_FX_TICKS_EURUSD_1822.java`, `HD_FX_TICKS_GBPUSD_1822.java`, `HD_FX_TICKS_XAUUSD_1822.java` (`.. 2022-06-30`).
   - Tandas 2 y 3 (ya generadas): `AUDUSD, USDCHF, USDCAD, NZDUSD, EURJPY, GBPJPY, EURGBP` (`2023–2026-09`). *(Los duplicados obsoletos `EURUSD_1922` y `GBPUSD_1922` fueron eliminados.)*
3. **Plan pre-medición subido antes de correr (`222872eea`):** `docs/research/binarias_ticks_spot_20261230/IDEAS.md`.
4. **Corrida en Colab CPU High-RAM (`453,7 s`, `0,03` CU, `0` sesiones activas al cerrar) — `docs/research/binarias_ticks_spot_20261230/EXPLORACION.md` + `RESULTADOS.json`:**
   - **Paso 2a:** perfil empírico horario de spread (pips y pb) y ticks/min (`00..23 NY`) para `EURUSD, GBPUSD, USDJPY, XAUUSD`.
   - **Paso 2b:** `YEN_PAGO` (`USDJPY 00:55:00 UTC`, `10,75` años `DESC`) con demora `0, 1, 5, 60 s`. Gotobi `h=300 s, lat=1 s`: bruto `+1,53 pb`, neto `+1,12 pb` (`t=+5,53`); no-Gotobi: neto `-0,08 pb` (`t=-0,79`). Entrar `60 s` tarde recorta `-43 %` del neto (`+0,64 pb`).
   - **Paso 2b (`GOLD_REOPEN_SEC`, `XAUUSD 18:05 NY → 02:00 NY`, `579` sesiones `DESC` `2022-07..2026-07`, Colab `194 s`, `0,02 CU`):** corregido el cruce de medianoche UTC e incluidos domingos (`114`). En `60–900 s` el spread (`2,4–2,8 pb`) come el movimiento (`neto -2,44` a `-4,46 pb`). En `TO_0200NY` (`lat=1 s`): `0,2 %` neto `+3,80 pb (t=+0,70)`, `0,3 %` neto `+7,86 pb (t=+0,96)`, pero ambos cambian de signo entre meses pares/impares (`-9,57/+14,68` y `-6,62/+21,04 pb`); en binarias `90 %` ninguna celda llega a `t >= 2,5` (máximo `0,2 % h=3600 s lat=60 s`: `WR 59,43 %`, `EV +12,93 %`, `t=+2,01`).
   - **Paso 2c:** `1.442` celdas (`514` en `lat=1 s`) de 8 familias micro para binarias (`90 %`, equilibrio `52,63 %`, K85 por operación). Los empates bajan de `57–77 %` (CME) a `17–19 %` en `5 s` (`2–4 %` en `30–60 s`). **Todas las continuas mueren** (`EUR/GBP/XAU` bajo `52,63 %`; `M5_LEAD_LAG` pasa de `+4,52 %` en `0 s` a `-0,28 %` en `1 s`; `USDJPY` continuas mueren bajo `0,25 × spread`). **Única superviviente que pasa todos los filtros (`6/6` celdas con `pen025 > 0`):** `M7_TOKYO_FIX USDJPY SHORT_GOTOBI 00:55:00 UTC` (`h=300 s, lat=1 s`: `n=444`, `WR=65,45 %`, `EV_ref=+24,14 %`, `EV_lt=+23,24 %`, `EV_pen025=+21,53 %`, `2016–22 +23,16 %` / `2023–26 +26,07 %`).
5. **Factores registrados:** `F-BINARIAS-SPOT-CONTINUAS-NO` (`NO_REPETIR`) y `F-TOKIO-GOTOBI-AL-SEGUNDO` (`PISTA_VIVA`).
6. **Espacio en disco:** esta máquina no tiene `E:\` (sólo `C:\`, `236,94 GB`). Se ejecutó limpieza segura aprobada por Nico de los grupos A y B + cachés de Chrome (protegiendo `HOLDOUT_SELLADO`, `worktree_cloud`, `JForex4\Strategies`, `NinjaTrader.sqlite` y perfil de Chrome; se salteó `OneDrive\...\db\minute` para evitar hidratación de nube): **`C:` pasó de `14,60 GB` a `40,06 GB` libres**.

## Qué sigue (orden sugerido)
1. Terminar la descarga en curso de Tanda 1 (control `+60 min`: `GBPUSD_PRUEBA` validado end-to-end en `tools/ticks_forex.py` con `0` `sin_datos`/`desordenados`/`puntas_invalidas`, `21,38 MB` `.bin` → `7,90 MB` `ticks` + `4,89 MB` `s1`; activos en paralelo `EURUSD_1822 0,79 GB` hasta `2019-01-06`, `GBPUSD_1822 0,97 GB`, `XAUUSD_1822 1,11 GB` hasta `2019-01-20`; `C:` `33,54 GB` libres; proyección `~13–14,5 GB` crudos / `~3,5–4 h` restantes). Al finalizar cada símbolo, empaquetar con `tools/ticks_forex.py`, subir privado a `edgelab-forex-s1-20261230` y `edgelab-forex-ticks-20261230`, y borrar `.bin` tras confirmar `ready`.
2. Remedir `GOLD_REOPEN_SEC` y `Paso 2a` sobre `2018–2026-09` (`DESC`) apenas suban `XAUUSD/EURUSD/GBPUSD 2018–2022`.
3. No bajar más pares **sólo** para binarias micro continuas (`M1..M6, M8` ya cerradas). Si se quiere probar `USDJPY SHORT_GOTOBI` en binarias reales, validar antes en vivo la cotización, payout real y regla de empates del broker a las `00:55:00 UTC` en días Gotobi (y comparar contra ejecutar `USDJPY/6J` lineal).
4. Pendiente de Nico: unir PRs 239–243, boleta diaria, recálculo de Primas con 6 fondos, y decidir si abrir `TERMINAL`.
