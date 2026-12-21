# Resultado — `s2i_caida_previa_rep_20261220` (`S2I_CAIDA_PREVIA_REP`, lectura única en `REP`, `m = 2`)

Fecha: 2026-12-20
Estado: RESULTADO
North Star `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Etapa EF3 (`DESC` + **1 única lectura confirmatoria en `REP` de A5**, `m = 2` en `LibroLord`; `EMBARGO`, `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
Frecuencia: `~4,89` ops/mes en P1 (`704` ops `DESC`, `181` ops `REP`) + `~4,99` ops/mes en P2 (`257` Asia roja y `310` Asia verde en `REP`, `42` meses A5).
Veredicto: **PISTA_VIVA_REP_SIN_POTENCIA** (`LibroLord` `p_simes = 0,098`, `rechazo = false`: **P2 refutada** en `REP`, **P1 positiva y robusta a `2×` costos** con `p_mes = 0,049` y `p_placebo = 0,005`, aunque no supera a la entrada fija en `REP`).

> **AFECTADO por K73 (2026-12-21)**: las columnas FOMC de us_market_events_calendar_2006_2026.parquet traen reuniones no programadas (5 en is_fomc_day, 18 en is_fomc_statement_day), falta 2012-08-01 en is_fomc_day y 8 anuncios de 2011–2012 salieron a las 12:30, antes de la salida de 13:55; se conocía desde el 2026-11-28 y sólo se había corregido en tools/pre_fomc_limpio_20261127.py. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. Resuelto: 2026-12-21: fuente única edgelab/calendario_fomc.py; sdk.datos.cargar_calendario_eventos corrige las columnas; tests/test_calendario_fomc.py impide leer la columna cruda. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## Decisión `LibroLord` (`m = 2` pruebas primarias, sin grilla)

| Campo | Valor |
| --- | --- |
| Familia | `S2I_CAIDA_PREVIA_REP` |
| Reserva `t` | `1` (`s2i_caida_previa_rep_20261220`) |
| Nivel reservado | `0.010937333410740489` |
| `p_1` (`P1_IBS_CME_LIM025_ST15`, `p_mes` `REP`) | `0.049` |
| `p_2` (`P2_C2VZ_LON_ASIA_ROJA_VS_VERDE`, permutación `REP`) | `0.4286` |
| `p_simes` (`m = 2`) | `0.098` |
| Rechazo | `false` (`confirmadas = []`) |

## Lectura en dos preguntas:

Pregunta 1: en la lectura única de `REP` (`42` meses A5, `ES/NQ/YM/RTY` completos, roll ajustado `K68`, stop `1,5 ATR`), **P1 (`IBS_US CME_FULL` con límite `−0,25 ATR`)** rindió **`+0,1061 R/op`** (`2×: +0,0812 R`), **`Sharpe_d_1x = 0,838`** (**`2× = 0,646`**), **`p_mes = 0,049`**, **`p_placebo = 0,005`** (`3/4` activos positivos: `ES +0,172 R`, `NQ +0,145 R`, `YM +0,120 R`; `RTY −0,086 R`). Bajo `LibroLord` (`m = 2`, nivel `0,01094`) no alcanza rechazo formal (`p_simes = 0,098`). Además, en el contraste pareado `lim025 − fijo`, la entrada fija (`18:05–15:55`, `1,5 ATR`, `250` ops) rindió aún más en `REP` (`Sh_d_1x = 0,911`, `2× = 0,728`, `4/4` activos, `delta_R_total = −2,13 R`, `p = 0,77`), aunque `lim025` redujo casi a la mitad el drawdown en canasta (`MDD −2,59 R` vs `−4,67 R`).

Pregunta 2: **P2 (`C2_VZ LONDON` `03:00–08:20`, `1,0 ATR`, `Asia roja − Asia verde`) queda refutada en `REP`:** `Asia roja` (`−0,0117 R/op`, `Sh = −0,226`, `1/4` activos) y `Asia verde` (`−0,0114 R/op`, `Sh = −0,253`, `1/4` activos) fueron indistinguibles (`delta = +0,005 R`, `p_unilateral = 0,4286` sobre `110` vs `120` fechas independientes). En los diagnósticos secundarios (no entran a `LibroLord`), **`PRE_FOMC_CME` (`18:05–13:55`, `1,5 ATR`, `ES/NQ/YM`)** sostuvo signo positivo (`3/3` activos, `Sh_d_1x = 0,434`, `2× = 0,129`) con fuerte réplica del contraste **víspera roja (`+0,1975 R/op`, `Sh = 1,059`, `n = 29`) vs víspera verde (`−0,0811 R/op`, `Sh = −0,621`, `n = 34`)**, y la **canasta ortogonal `2P` (`IBS_CME + PRE_FOMC_CME`, flat `< 16:40 ET`)** mantuvo `Sh_d_1x = 0,937` (`2× = 0,641`, `p_mes = 0,039`, `MDD −2,59 R`, `corr = +0,014`) en `LIM025` y `Sh_d_1x = 1,000` (`2× = 0,731`, `p_mes = 0,056`, `MDD −4,67 R`, `14/21` años+) en `FIJO`.

## Comparativa `DESC` (`144` m) vs `REP` (`42` m)

| Prueba / Diagnóstico | `DESC` ops | `DESC` `1×` / `2×` (`Sh 1×` / `2×`) | `REP` ops | `REP` `1×` / `2×` (`Sh 1×` / `2×`) | `REP` `p` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **P1: `IBS_CME_LIM025` (`4` índ.)** | `704` | `+0,0855` / `+0,0594` (`0,72` / `0,50`) | `181` | **`+0,1061` / `+0,0812`** (**`0,84` / `0,65`**) | `p_m=0,049`, `p_pl=0,005` |
| P1 ref: `IBS_CME_FIJO` (`4` índ.) | `932` | `+0,0605` / `+0,0341` (`0,55` / `0,31`) | `250` | **`+0,1110` / `+0,0884`** (**`0,91` / `0,73`**) | `p_m=0,074`, `4/4` act. |
| P1 pareado (`lim025 − fijo`) | `144 m` | `+0,97 R` (`p = 0,401`) | `42 m` | `−2,13 R` (`Sh_Δ = −0,44`) | `p = 0,770` |
| **P2: `C2_VZ` `Asia roja − verde`** | `302/358 d` | `delta = +0,0269 R` (`p = 0,076`) | `110/120 d` | **`delta = +0,0050 R`** (ambas `< 0`) | **`p = 0,4286`** (refutada) |
| Sec: `PRE_FOMC_CME` (`3` índ.) | `285` | `+0,0849` / `+0,0509` (`0,59` / `0,36`) | `72` | `+0,0450` / `+0,0134` (`0,43` / `0,13`) | `p_m=0,205`, `3/3` act. |
| Sec: `PRE_FOMC` roja vs verde | `107/175` | `+0,1139` vs `+0,0379` | `29/34` | **`+0,1975`** vs **`−0,0811`** (`Sh 1,06` vs `−0,62`) | descriptivo |
| **Sec: Canasta `2P` (`LIM025+FOMC`)** | `144 m` | `+23,12 R` / `+15,29 R` (`0,92` / `0,62`) | `42 m` | **`+5,88 R` / `+4,00 R`** (**`0,94` / `0,64`**) | **`p_m = 0,039`**, `MDD −2,59 R` |
| **Sec: Canasta `2P` (`FIJO+FOMC`)** | `144 m` | `+22,15 R` / `+12,79 R` (`0,76` / `0,44`) | `42 m` | **`+8,02 R` / `+5,85 R`** (**`1,00` / `0,73`**) | `p_m = 0,056`, `MDD −4,67 R` |

## Cierre

- **`C2_VZ LONDON` tras Asia roja (`F-S2I-C2VZ-LONDON-ASIA-ROJA-NO`):** **refutada en `REP` (`NO_REPETIR`)**.
- **`IBS_US CME_FULL` (`18:05–15:55`, `1,5 ATR`) + `PRE_FOMC_CME` (`18:05–13:55`, `1,5 ATR`) (`F-S2I-IBS-PREFOMC-CME-ST15-REP`):** **`PISTA_VIVA`** — es la conversión `S2I` intradía más limpia y robusta medida hasta hoy (`Sh 1× = 0,94–1,00`, `Sh 2× = 0,64–0,73` en `42` meses `REP`, `corr ≈ 0,01`, flat `< 16:40 ET`, universo completo sin podar). Como las señales madre `IBS` y `PRE_FOMC` ya tenían fechas leídas en `REP` y `LibroLord` quedó en `p_simes = 0,098`, no se promueve automáticamente: pasa a **seguimiento en forward en papel** (con las dos versiones `FIJO` y `LIM025` congeladas en paralelo, más seguimiento descriptivo de `PRE_FOMC` víspera roja).
