# Resultado lectura única congelada `REP` A5 — `SCHERMAN S3_GLOBAL_EQ + S1_DIV_VOL`

Estado: VIGENTE
Frecuencia: swing diario/semanal (`~1–2` ops/año por activo en `REP` A5, `~3–7` ops/año total por activo; `swing_prop` / capital propio).
Lectura en dos preguntas:
- **Pregunta 1 (¿`S3_GLOBAL_EQ` y `S1_DIV_VOL` cumplen todos los criterios congelados de confirmación en `REP` A5 contra el retorno incondicional de cada activo?):** **NO.** Ninguna de las dos canastas alcanza `t_ex >= 1,65` en los meses `REP` A5 (`< 2026-09-30T22:00:00Z`, `0` días de `HOLDOUT` / `HOLDOUT_SELLADO`).
  - **`S3_GLOBAL_EQ` (`8` índices):** **`NO_CONFIRMA_REP` (`2/4` criterios)**. `n = 158` (`94` días), `5/8` activos positivos, `WR = 65,19 %`, `PF = 1,261`, `net = +16,33 pb` (`2× = +13,56 pb`, `t_net_day = +1,936`), pero el retorno incondicional de los meses `REP` fue `+21,97 pb` (`EX = -5,63 pb`, `t_ex = -0,348`).
  - **`S1_DIV_VOL` (`4` pares):** **`NO_CONFIRMA_REP` estrictamente (`3/4` criterios)**. `n = 47` (`46` días), `3/4` activos positivos, `WR = 65,96 %`, `PF = 1,678`, **`net = +60,39 pb`** (`2× = +57,64 pb`, `t_net_day = +1,783`, `ea/la = +51,25 / +70,77 pb`), `ctrl = +50,51 pb`, **`EX = +9,88 pb`, `t_ex = +0,228`**. Cumple signo, umbral neto (`> +25 pb`) y amplitud (`3/4`), pero **no** alcanza significancia estadística de exceso por baja potencia (`n = 47`) y una deriva incondicional altísima en los meses `REP` (`+50,51 pb`, `+82,95 pb` sólo en `XAUUSD+GVZ`).
- **Pregunta 2 (¿conviene gastar `HOLDOUT` A5 en `S3_GLOBAL_EQ` o `S1_DIV_VOL`?):** **NO para `S3_GLOBAL_EQ` ni para la canasta completa.** Sólo **`S3_JPNIDXJPY`** (`n=19, net=+86,64 pb, EX=+89,07 pb, t_ex=+1,732, PF=3,45`) y el bloque **`S1_DIV_VOL`** (`YM+VXD`, `XAU+GVZ`, `RTY+RVX`, `net2x=+57,64 pb`) sostienen un perfil positivo limpio en `REP`, pero sin confirmar exceso estadístico. Se recomienda **no abrir `HOLDOUT`** y mantener `S1_DIV_VOL` / núcleo `EQ5` únicamente en seguimiento forward en papel.

> **Nota de transparencia sobre solape `REP`:** Esta lectura comparte los mismos meses `REP` A5 ya mirados a nivel de cartera mark-to-market diaria (`GLOBAL_50S3_50S1_C3/C4` y `EQ5_REF`) en [cartera_global_scherman_20261230/RESULTADO_REP.md](../cartera_global_scherman_20261230/RESULTADO_REP.md). No constituye una segunda muestra `OOS` independiente; responde al endpoint congelado trade-level con exceso Welch incondicional de [PREREGISTRO_REP.md](PREREGISTRO_REP.md).

Autorización: Nico (`2026-12-31`, re-ejecución tras alinear paridad exacta `DESC` el `2027-01-01`).
Colab CPU estándar (`edgelab-scherman-rep`): `147,3 s`, `0` sesiones activas al finalizar.
Fuentes exactas: `nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228/cboe_11_volatility_daily_dev_ext2006.parquet`, `nicolasbuttaro/edgelab-nt8-m1-v2-20261222`, `nicolasbuttaro/edgelab-dukascopy-m1-20261222`.
Artefactos: [colab_scherman_rep.py](colab_scherman_rep.py), [RESULTADO_REP.json](RESULTADO_REP.json) (`REP_ABORTED_PARITY.json` se conserva como registro histórico del aborto previo).

---

## 1. Compuerta de paridad `DESC` (Paso A — obligatoria antes de leer `REP`)

Causa raíz del aborto previo (`0,155`): se había usado `VXD_daily.parquet`/`GVZ_daily.parquet` (que arrancan el `2009-09-18`) y una versión distinta de `load_daily`/`eval_s1`. Al alinear verbatim con `colab_ronda_e_desc.py` (`cboe_11_volatility_daily_dev_ext2006.parquet`, `edgelab-nt8-m1-v2-20261222`, `rolling(5).shift(1)`, `max_hold=45`), la paridad fue **exacta (`0,0000`)**:

| Target `DESC` | `n` obj. | `n` obt. | Error rel. | `net_bps` obj. | `net_bps` obt. | `EX_bps` obj. | `EX_bps` obt. | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `S3_ES_FUT` | `123` | `123` | `0,0000` | `+40,02` | `+40,02` | `+31,35` | `+31,35` | **PASS** |
| `S3_JPNIDXJPY` | `57` | `57` | `0,0000` | `+67,88` | `+67,88` | `+61,18` | `+61,18` | **PASS** |
| `S1_YM_FUT+VXD` | `78` | `78` | `0,0000` | `+110,82` | `+110,82` | `+102,15` | `+102,15` | **PASS** |
| `S1_XAUUSD+GVZ` | `71` | `71` | `0,0000` | `+82,63` | `+82,63` | `+62,74` | `+62,74` | **PASS** |

*(`max_rel_err = 0,0000 <= 0,05`.)*

---

## 2. Resumen de canastas congeladas (`DESC` → `REP` A5)

| Canasta | Partición | `n` (`días`) | Activos `+` | `WR` | `PF` | `net_bps` (`2×`) | `t_net_day` | `ctrl` | **`EX_bps`** | **`t_ex`** | `ex5` | `ea / la` | Veredicto |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`S3_GLOBAL_EQ`** | `DESC` | `701` (`396`) | `8/8` | `70,90 %` | `1,910` | `+38,73` (`+35,99`) | `+2,440` | `+5,30` | `+33,43` | `+3,605` | `+35,30` | `+31,94 / +47,74` | Ref. `DESC` |
| **`S3_GLOBAL_EQ`** | **`REP`** | `158` (`94`) | **`5/8`** | `65,19 %` | `1,261` | **`+16,33`** (`+13,56`) | `+1,936` | `+21,97` | **`-5,63`** | **`-0,348`** | `+5,31` | `-21,09 / +80,85` | **`NO_CONFIRMA_REP`** (`2/4`) |
| **`S1_DIV_VOL`** | `DESC` | `251` (`226`) | `4/4` | `66,93 %` | `2,042` | `+90,23` (`+87,58`) | `+3,912` | `+16,50` | `+73,73` | `+3,040` | `+62,29` | `+102,82 / +77,95` | Ref. `DESC` |
| **`S1_DIV_VOL`** | **`REP`** | `47` (`46`) | **`3/4`** | `65,96 %` | `1,678` | **`+60,39`** (`+57,64`) | `+1,783` | `+50,51` | **`+9,88`** | **`+0,228`** | `+5,54` | `+51,25 / +70,77` | **`NO_CONFIRMA_REP`** (`3/4`) |

*Aislamiento verificado: `max_ymd_out = 20260907` (`S3`) y `20260910` (`S1`); `holdout_touched = 0`.*

### Cumplimiento de criterios pre-registrados (`PREREGISTRO_REP.md`)

- **`S3_GLOBAL_EQ` (`2/4`):** `EX > 0` (**NO**, `-5,63`), `net > +15 pb` (**SÍ**, `+16,33`), `>= 5/8` activos `+` (**SÍ**, `5/8`), `t_ex >= 1,65` (**NO**, `-0,348`).
- **`S1_DIV_VOL` (`3/4`):** `EX > 0` (**SÍ**, `+9,88`), `net > +25 pb` (**SÍ**, `+60,39`), `>= 3/4` activos `+` (**SÍ**, `3/4`), `t_ex >= 1,65` (**NO**, `+0,228`).

---

## 3. Desglose por activo en `REP` A5

### 3.1 `S3_GLOBAL_EQ` (`8` índices, `lat = 1`, tope `60 d`)

| Activo | Costo pb | `n` | `hold_d` | `WR` | `PF` | `net_bps` (`2×`) | `ctrl` | **`EX_bps`** | `t_ex` | `DD` | `ea / la` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ES_FUT` | `2,0` | `26` | `2,58` | `73,1 %` | `1,369` | `+21,71` (`+19,71`) | `+18,71` | `+3,00` | `+0,078` | `-8,58 %` | `-10,22 / +93,55` |
| `NQ_FUT` | `2,0` | `29` | `2,90` | `51,7 %` | `1,272` | `+18,18` (`+16,18`) | `+19,16` | `-0,98` | `-0,026` | `-10,57 %` | `-11,52 / +84,17` |
| `YM_FUT` | `2,0` | `24` | `2,54` | `70,8 %` | `1,506` | `+21,98` (`+19,98`) | `+22,46` | `-0,48` | `-0,015` | `-5,00 %` | `+11,31 / +47,89` |
| `EMD_FUT` | `2,5` | `24` | `2,67` | `70,8 %` | `1,508` | `+31,00` (`+28,50`) | `+33,00` | `-2,00` | `-0,048` | `-9,77 %` | `+0,80 / +104,34` |
| **`JPNIDXJPY`** | `4,0` | `19` | `2,74` | `73,7 %` | **`3,450`** | **`+86,64`** (`+82,64`) | `-2,42` | **`+89,07`** | **`+1,732`** | `-4,27 %` | `-2,87 / +186,10` |
| `FRAIDXEUR` | `4,0` | `15` | `3,47` | `66,7 %` | `0,793` | `-17,66` (`-21,66`) | `+28,18` | `-45,83` | `-0,787` | `-5,28 %` | `-52,83 / +13,12` |
| `ESPIDXEUR` | `4,0` | `9` | `3,22` | `66,7 %` | `0,326` | `-68,31` (`-72,31`) | `+38,22` | `-106,52` | `-1,359` | `-8,39 %` | `-278,78 / +36,93` |
| `AUSIDXAUD` | `4,0` | `12` | `2,83` | `41,7 %` | `0,476` | `-45,77` (`-49,77`) | `+14,26` | `-60,03` | `-0,987` | `-7,18 %` | `-83,23 / +29,17` |

### 3.2 `S1_DIV_VOL` (`4` pares, `L5`, `BB30`, `lat = 1`, tope `45 d`)

| Par | Costo pb | `n` | `hold_d` | `WR` | `PF` | `net_bps` (`2×`) | `ctrl` | **`EX_bps`** | `t_ex` | `DD` | `ea / la` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`YM_FUT+VXD`** | `2,0` | `12` | `6,58` | `66,7 %` | **`2,212`** | **`+97,99`** (`+95,99`) | `+60,36` | `+37,63` | `+0,419` | `-4,72 %` | `+129,17 / -57,93` |
| `NQ_FUT+VXN` | `2,0` | `13` | `6,77` | `46,2 %` | `0,768` | `-28,27` (`-30,27`) | `+42,21` | `-70,48` | `-0,888` | `-6,51 %` | `-52,92 / +11,17` |
| **`XAUUSD+GVZ`** | `4,0` | `16` | `6,62` | **`81,3 %`** | **`2,776`** | **`+77,83`** (`+73,83`) | `+82,95` | `-5,12` | `-0,084` | `-4,24 %` | `+59,00 / +92,47` |
| **`RTY_FUT+RVX`** | `2,5` | `6` | `4,83` | `66,7 %` | `1,839` | **`+130,77`** (`+128,27`) | `+19,23` | `+111,54` | `+0,540` | `-6,73 %` | `n/a / +130,77` |

---

## 4. Lectura y decisión posterior

1. **Qué explica el colapso de `S3` en exceso (`+33,43` → `-5,63 pb`):**
   - Los `4` futuros US (`ES/NQ/YM/EMD`) cerraron todos positivos (`+18` a `+31 pb`), pero **empataron exactamente a su deriva alcista incondicional** en esos meses `REP` (`+18,7` a `+33,0 pb`).
   - Europa/Australia (`FRA/ESP/AUS`) cayeron con cola izquierda severa (`PF 0,33–0,79`, `-18` a `-68 pb`).
   - Sólo **`JPNIDXJPY`** batió claramente su incondicional (`+86,64` vs `-2,42 pb`, `t_ex = +1,732`), aunque con `n = 19`.
2. **Qué explica `S1_DIV_VOL` (`+90,23` → `+60,39 pb`, `EX +73,73` → `+9,88 pb`):**
   - La estrategia conserva buena expectativa absoluta neta (`2× = +57,64 pb`, `PF = 1,68`, `WR = 66 %`, ambos tramos `<=2020` y `>=2021` sobre `+51 pb`).
   - Sin embargo, la duración media saltó de `3,7–4,4 d` (`DESC`) a `6,6–6,8 d` (`REP`), elevando el control incondicional a **`+50,51 pb`** (`+82,95 pb` en oro). Con sólo `n = 47` trades, la potencia es insuficiente para separar prima real de deriva secular de los meses `REP`.
3. **Decisión operativa:**
   - **No abrir `HOLDOUT` A5** para `S3_GLOBAL_EQ` ni para `S1_DIV_VOL` (mantener `HOLDOUT` intacto y sellado).
   - **No re-optimizar ni seleccionar `JPNIDXJPY` o `XAU+GVZ` sobre `REP`.** Si se evalúan a futuro, es únicamente mediante seguimiento **forward en papel** (e-proceso) con expectativa prudente (`net2x ~ +50 pb` en `S1`, beta/deriva en `S3_US`).
