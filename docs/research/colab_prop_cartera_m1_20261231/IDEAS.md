# Pre-registro — Opción A: Simulador Prop minuto a minuto (`M1`) sobre estrategias vivas (`DESC` A5)

Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`
Estado: `PRE-REGISTRADO` (antes de correr en Colab CPU).
Ámbito estricto: **SÓLO `DESC` A5 (`2006–2026-09`, `< 2026-09-30T22:00:00Z`)**. **CERO `REP`, CERO `HOLDOUT`.**

## 1. Motivación
- En `F-SIM-PROP-SOLO-CIERRE-SESGADA` vimos que simular cuentas prop usando únicamente el resultado de **cierre diario** subestima las rupturas de piso intradía (y sumar los `MAE` individuales de varias estrategias sobreestima porque no ocurren al mismo minuto).
- En Colab CPU reconstruimos la **curva de patrimonio minuto a minuto simultánea (`lo_real[d]`)** usando las barras `M1` de `20` años de futuros CME (`edgelab-nt8-m1-futuros` + `edgelab-nt8-m1-6j-nkd`, excluyendo `2020-10-19..23` por K76) para todas las operaciones auditadas en `docs/estrategias/*.csv.gz`.

## 2. Estrategias y canastas (`DESC`, costos canónicos de hoy)
- **Individuales (13):** `ORB_NQ`, `RUPTURA_PREVIA`, `YEN_PAGO`, `ORO_MADRUGADA`, `TERCER_VIERNES`, `BCE_SIGUE`, `NOCHE_ARRIBA_CON_MIEDO`, `PANICO`, `PRIMA_QQQ`, `SKEW25`, `IBS_CON_MIEDO`, `METALES_03`, `TESOROS_FIN_MES`.
- **Canastas ortogonales (4):**
  - `B1_ORB_RUP`: `ORB_NQ + RUPTURA_PREVIA` (intradía `NQ`).
  - `B2_INTRADIA_5`: `ORB_NQ + RUPTURA_PREVIA + YEN_PAGO + ORO_MADRUGADA + TERCER_VIERNES` *(sólo intradía, apta para cuentas sin overnight)*.
  - `B3_SWING_MIEDO_5`: `NOCHE_ARRIBA_CON_MIEDO + PANICO + PRIMA_QQQ + SKEW25 + IBS_CON_MIEDO`.
  - `B4_MULTIFRENTE_ALL`: las `13` estrategias combinadas (ponderación `1/vol` ex-ante por estrategia o `1` contrato micro).

## 3. Simulación Monte Carlo (`25.000` caminos, bloques `B = 10` días, Numba JIT)
- **Planes evaluados:**
  - `LUCID_FLEX_50K` (saldo `50K`, target `$3.000`, trailing EOD `$2.000`, consistencia eval `50 %`, fee `$97,6`, retiro `90 %` reparto, min `2` días).
  - `FTMO_DOS_PASOS` (`100K`), `THE5ERS_HIGH_STAKES_100K` (`100K`), `FUNDEDNEXT_STELLAR_2STEP_100K` (`100K`) desde `config/propfirms/cuentas_saldo_fijo.json`.
- **Regímenes de media:** `medida (1,0×)`, `contraida (0,5×)`, `dura (0,3×)`, `cero (0,0× control nulo)`.
- **Tamaños:** `vol ∈ {6 %, 8 %, 10 %, 12 %, 15 %, 20 %}` anualizada.
- **Diagnóstico de sesgo intradía (obligatorio):** comparar `lo_real` (minuto a minuto simultáneo) vs `close_only` (optimista) vs `sum_mae_pesimista` (pesimista) en `P(retiro 12m)`, `P(pos 24m)` y `neto12`.

## 4. Regla consultiva (`guia_prop`)
- **Explicitamente consultivo:** ningún resultado prop descarta una estrategia con ventaja neta propia positiva (`RENTABLE_NO_DESCARTAR` — guía para elegir sizing/plan, no veredicto de rechazo).
