# Auditoría forense en DESC: `SPY_SKEW25`, `SPY_PCR30`, Canasta Fed Unificada y Canasta Intradía 4P

Estado: EXPLORACION (`PISTA_VIVA` auditada en DESC; **`REP` y `HOLDOUT` 100% vírgenes** para las 4 señales nuevas).

Antes de proponer ninguna lectura de `REP` a Nico, auditamos los hallazgos nuevos de `spy_gex_local_20261221` y `descubrimiento_flujos_oro_volsurface_20261221` con 5 controles duros: (1) **spread real medido a las `18:30 ET`** (`ES +0,09t`, `NQ +3,665t`, `YM +1,579t`, `RTY +1,80t`), (2) **días 100% nuevos sin `IBS10` ni `C2_VZ`**, (3) **meseta de umbrales vecinos (`p75/p80/p85`)**, (4) **Sharpe sin los 3 mejores meses (`no3`)**, y (5) **estabilidad `2008–2013` y `2022–2026`**.

## 1. Señales individuales auditadas (4 índices CME, sólo DESC)

| Ficha | Días/m | Neto base | Neto spread 18:30 | Sh base | Sh 18:30 | Sh sin top-3 | p | 2008–13 | 2022+ | Solap. IBS10 | Días nuevos (sin IBS/C2) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`SKEW25_SES_P80_S15`** | 2,91 | +0,066 | **+0,061** | **+0,79** | **+0,74** | **+0,59** | 0,010 | +0,120 | **+0,049** | 16,3% | **218** |
| `SKEW25_SES_P75_S15` (vecino) | 3,80 | +0,062 | +0,058 | **+0,84** | **+0,78** | **+0,63** | 0,007 | +0,046 | +0,029 | — | — |
| `SKEW25_SES_P85_S15` (vecino) | 2,21 | +0,041 | +0,037 | +0,42 | +0,38 | +0,18 | 0,095 | +0,097 | +0,034 | — | — |
| **`SKEW25_SES_SIN_IBS`** | 2,70 | +0,045 | +0,041 | +0,50 | +0,46 | +0,23 | 0,063 | +0,059 | **+0,046** | **0%** | — |
| **`SKEW25_SES_REENT10`** (`stop 1,0`) | 2,91 | +0,095 | **+0,087** | **+0,76** | **+0,69** | **+0,55** | 0,011 | +0,169 | **+0,057** | — | — |
| **`PCR30_SES_P80_S15`** | 3,44 | +0,056 | **+0,050** | **+0,66** | **+0,58** | **+0,46** | 0,019 | +0,047 | +0,028 | 14,4% | **277** |
| `PCR30_SES_P75/P85` (vecinos) | 4,34/2,52 | +0,056/+0,071 | +0,050/+0,065 | +0,63/+0,64 | +0,56/+0,58 | +0,45/+0,43 | 0,020 | +0,038/+0,055 | +0,026/+0,099 | — | — |
| **`PCR30_SES_SIN_IBS`** | 3,20 | +0,047 | +0,040 | +0,54 | +0,46 | +0,32 | 0,047 | +0,053 | +0,006 | **0%** | — |
| **`FOMC_MIN_RTH_S10`** (`09:30–13:55`) | 0,60 | +0,096 | **+0,096** | +0,43 | +0,43 | +0,14 | 0,076 | −0,077 | **+0,120** | 18,6% | **63** |
| **`FED_TEST_SES_S15`** (`18:30–16:35`) | 0,31 | +0,098 | **+0,092** | +0,57 | +0,54 | +0,33 | 0,028 | +0,034 | **+0,110** | 8,9% | **35** |

*Nota sobre RTH puro:* `SKEW25_RTH` y `PCR30_RTH` (`09:30–15:55`) caen a `Sh 0,12–0,19` — la prima de cobertura en opciones SPY se cobra en la **sesión CME entera (`18:30–16:35`)**, no en un tramo suelto. `GIRO` empeora a `SKEW25` (`Sh 0,15`), mientras `REENT_0m` con `stop 1,0` lo conserva intacto (`Sh 0,76`, `2022+ +0,057 R`).

## 2. Canastas intradía consolidadas (tope estricto `1 R/día`, planas `< 16:40 ET`, DESC)

| Canasta | Días/mes | R/mes | Sharpe | Sh sin top-3 | p | 2022+ Sh | Peor mes |
|---|---:|---:|---:|---:|---:|---:|---:|
| `IBS10_SOLO` (`18:30–16:35`, stop 1,5) | 2,22 | +0,090 | +0,62 | +0,45 | 0,015 | −0,03 | −2,33 |
| **`FED_NUEVAS_SOLO`** (`FOMC_MIN + FED_TEST`) | 0,90 | +0,071 | **+0,58** | +0,36 | 0,030 | **+0,71** | −1,24 |
| **`FED_UNIFICADA`** (`PRE_FOMC + FOMC_MIN + FED_TEST`) | 1,49 | +0,095 | **+0,71** | **+0,53** | 0,009 | **+1,04** | **−1,41** |
| **`SPY_OPCIONES`** (`SKEW25 + PCR30`) | 4,51 | +0,185 | **+0,68** | **+0,50** | 0,011 | +0,30 | −2,82 |
| **`INTRADIA_4P_SIN_C2VZ`** (`IBS10 + FED_UNIF + SKEW25`) | **5,22** | **+0,222** | **+0,93** | **+0,79** | **0,000** | **+0,55** | −3,36 |
| `INTRADIA_COMPLETA_5P` (`+ C2_VZ + PCR30`) | 9,60 | +0,261 | +0,69 | +0,54 | 0,008 | +0,23 | −5,00 |

- **Correlación mensual con `IBS10_SES_S15`:** `SKEW25` `+0,170`, `PCR30` `+0,169`, `FOMC_MIN` `+0,130`, `FED_TEST` `−0,021`, `PRE_FOMC` `−0,080`.

## 3. Advertencias honestas antes de decidir `REP`

1. **Dependencia de feed en vivo:** `SPY_options.parquet` llega hasta `2025-12-12`. Antes de operar `SPY_SKEW25` o `SPY_PCR30` en vivo hace falta conectar un feed diario de opciones SPY (o verificar si CBOE `SKEW` / cadena del broker replica `put25 − call25`).
2. **Misma dirección larga de índices US:** mejoran fuerte la frecuencia (`2,22 → 5,22 d/m`), el Sharpe (`0,62 → 0,93`, `2022+` `−0,03 → +0,55`) y la baja correlación mensual (`−0,02` a `+0,17`), pero siguen siendo compras de índices US (no cubren un crash sostenido).
3. **Camino recomendado (decide Nico):** pre-registrar **una sola lectura congelada en `REP`** de las **3 patas 100% vírgenes** juntas como canasta (`SPY_SKEW25_P80` + `SPY_PCR30_P80` + `FED_NUEVAS` [`FOMC_MINUTES 09:30–13:55` + `FED_CHAIR_TESTIMONY 18:30–16:35`]), con el spread real de `18:30 ET` ya descontado y sin tocar `IBS10` ni `PRE_FOMC` (que ya gastaron su `REP`).

Detalle numérico completo en [AUDITORIA.json](AUDITORIA.json).

Aporte al referente: entrega la primera canasta intradía nueva y auditable con `REP` 100% virgen (`SPY_SKEW25`, `SPY_PCR30`, `FOMC_MINUTES`, `FED_CHAIR_TESTIMONY`) que resiste spread real `18:30 ET`, mesetas de umbrales, eliminación de días `IBS10` y eliminación de los 3 mejores meses.
