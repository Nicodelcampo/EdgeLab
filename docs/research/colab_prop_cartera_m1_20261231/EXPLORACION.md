# Exploración — Opción A: Simulador Prop minuto a minuto (`M1`) sobre estrategias vivas (`DESC` A5)

Pre-registro: [IDEAS.md](IDEAS.md) (commit `ecdbdc481`).
Resultados crudos: [RESULTADOS.json](RESULTADOS.json) (`111,407 B`, `283.6 s` en Colab CPU, `25.000` caminos Monte Carlo, `0` sesiones activas, `199.84 CU`).
Ámbito estricto: **SÓLO `DESC` A5 (`2006–2026-09`, `< 2026-09-30T22:00:00Z`, sin K76 `2020-10-19..23`)**. **CERO `REP`, CERO `HOLDOUT`.**

> **Nota consultiva (`guia_prop`):** los veredictos `APTA_PROP` / `RENTABLE_NO_DESCARTAR` son **estrictamente orientativos**; ninguna estrategia con ventaja neta propia positiva se descarta por no encajar sola en una simulación prop específica.

---

## 1. Hallazgo principal: **ninguna estrategia sola pasa `APTA_PROP` (`0,5×`), pero las canastas ortogonales SÍ (`P12 = 59–66 %`)**

Con media **contraída a la mitad (`0,5×`)** y mínimo intradía real **`lo_real_m1`** reconstruido barra a barra sobre los `14` futuros CME (`2006–2026-09`):

| Estrategia / Canasta | `Sh 1×` | `THE5ERS_100K` (`0,5×` / `1×`) | `FUNDEDNEXT_100K` (`0,5×` / `1×`) | `FTMO_2STEP_100K` (`0,5×` / `1×`) | `LUCID_FLEX_50K` (`0,5×` / `1×`) |
|---|---:|---|---|---|---|
| **`B2_INTRADIA_5`** *(5 intradía)* | **`+1,83`** | **`+\$7.380` `P12=66%`** / `90%` (`APTA_PROP`) | **`+\$6.981` `P12=64%`** / `89%` (`APTA_PROP`) | **`+\$6.084` `P12=59%`** / `86%` (`APTA_PROP`) | `+\$606` `P12=36%` / `71%` |
| **`B4_MULTIFRENTE_ALL`** *(13)* | **`+2,26`** | **`+\$5.854` `P12=66%`** / `93%` (`APTA_PROP`) | **`+\$5.315` `P12=64%`** / `92%` (`APTA_PROP`) | **`+\$4.417` `P12=58%`** / `89%` (`APTA_PROP`) | **`+\$851` `P12=49%`** / `88%` |
| `B1_ORB_RUP` *(ORB+RUP)* | `+1,23` | `+\$4.225` `P12=46%` / `68%` | `+\$3.985` `P12=45%` / `66%` | `+\$3.323` `P12=40%` / `62%` | `-\$2` `P12=8%` / `22%` |
| `ORB_NQ` *(sola)* | `+1,27` | `+\$4.143` `P12=48%` / `71%` | `+\$3.869` `P12=47%` / `68%` | `+\$3.179` `P12=41%` / `65%` | `+\$104` `P12=16%` / `37%` |
| `ORO_MADRUGADA` *(sola)* | `+0,73` | `+\$3.080` `P12=44%` / `56%` | `+\$2.794` `P12=42%` / `52%` | `+\$2.128` `P12=37%` / `48%` | `-\$38` `P12=9%` / `17%` |
| `RUPTURA_PREVIA` *(sola)* | `+0,84` | `+\$2.951` `P12=37%` / `48%` | `+\$2.729` `P12=36%` / `45%` | `+\$2.179` `P12=31%` / `42%` | `-\$86` `P12=4%` / `9%` |
| `YEN_PAGO` *(sola)* | `+1,05` | `+\$2.086` `P12=33%` / `48%` | `+\$1.891` `P12=32%` / `35%` | `+\$1.345` `P12=28%` / `38%` | `-\$59` `P12=6%` / `19%` |

*(Todas las demás individuales también quedaron como `RENTABLE_NO_DESCARTAR`: `PRIMA_QQQ`, `METALES_03`, `SKEW25`, `BCE_SIGUE`, `TERCER_VIERNES`, `PANICO`, `NOCHE_ARRIBA_CON_MIEDO`, `TESOROS_FIN_MES`, `IBS_CON_MIEDO`, y `B3_SWING_MIEDO_5`.)*

---

## 2. Medición exacta del sesgo intradía (`lo_real_m1` vs `close_only` vs `sum_mae_pesimista`)

En `B4_MULTIFRENTE_ALL` (`0,5×`, `vol = 20 %` en `100K` y `12 %` en `50K`):
- **`FTMO_DOS_PASOS`:** `close_only` **`0,66`** (`+8 pp` optimista) vs **`lo_real_m1` `0,58`** vs `sum_mae_pesimista` **`0,44`** (`-14 pp` pesimista).
- **`THE5ERS_HIGH_STAKES_100K`:** `close_only` **`0,72`** (`+6 pp`) vs **`lo_real_m1` `0,66`** vs `sum_mae_pesimista` **`0,53`** (`-13 pp`).
- **`FUNDEDNEXT_STELLAR_2STEP_100K`:** `close_only` **`0,71`** (`+7 pp`) vs **`lo_real_m1` `0,64`** vs `sum_mae_pesimista` **`0,50`** (`-14 pp`).
- **`LUCID_FLEX_50K` (`vol = 12 %`):** `close_only` `0,55` (`+6 pp`) vs **`lo_real_m1` `0,49`** vs `sum_mae_pesimista` `0,45` (`-4 pp`).

En cambio, en **`B2_INTRADIA_5`** (operaciones en **horarios separados**), la brecha entre `close_only` y `lo_real_m1` cae a **`<= 1–2 pp`** (`0,67` vs `0,66` en The5ers; `0,60` vs `0,59` en FTMO).

---

## 3. Cautelas operativas antes de escalar a vivo
1. **Reglas `16:45 ET` en LucidFlex:** `B2_INTRADIA_5` incluye `YEN_PAGO` (`19:55→02:00 NY`) y `ORO_MADRUGADA` (`15:05→16:30 NY`); verificar la restricción exacta de cierre diario/overnight en LucidFlex (en `FTMO Swing` / `The5ers` / `FundedNext` sí se permiten cierres en otros husos, pero hay que mapear las 5 patas a CFDs equivalentes con costo real).
2. **`DESC` ≠ `REP` / `HOLDOUT`:** estos números usan series `DESC` de `docs/estrategias/` (`0,5×` ya aplica contracción conservadora, pero no sustituye validar la canasta `B2_INTRADIA_5` con sus lecturas `REP`/`HOLDOUT` ya conocidas y reglas reales de broker).
