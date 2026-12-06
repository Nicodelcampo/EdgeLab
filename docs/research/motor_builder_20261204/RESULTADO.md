# MOTOR_BUILDER: Lectura Única `REP` (`2012-01 → 2026-09`, `EURUSD` + `USDJPY`, resultado 2026-12-06)

Estado: RESULTADO — EF4 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba combinada de Fisher, veredicto **`NO_CONFIRMA`**). **`HOLDOUT A5` (`18m`), `DESC` y `>= 2026-10-01` sellados (`0` aperturas en sábado NY K58).**

- Días hábiles `REP` evaluados: `635` (`8.400` estrategias `.sqx` + CSVs en `110.1s`).
- **Prueba única primaria (Fisher sobre medianas Sharpe neto):** `p_EURUSD = 0.28571`, `p_USDJPY = 0.7619` → **`p_Fisher = 0.54959`**.
- **Descriptivo Canastas Clúster (`09–11`) + Diversificación:** `p_Fisher_canasta = 0.74198` | `corr_diaria(EURUSD, USDJPY) = 0.229` | `corr_mensual = 0.093` | **`50/50 EURUSD+USDJPY` `REP` Sharpe `1.353` (`t_nw = 1.96`)**.

## 1. Prueba Primaria por Símbolo (`200` estrategias por corrida, `20` nulas por símbolo)

| Símbolo | Real Med Sh Neto | Nulas Med [rango] Neto | Δ Real−Nulo Neto | `p` símbolo | Real Med Bruto | Nulas Med Bruto | Real Ops/mes | `% Real > 0` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`EURUSD`** | **`0.4282`** | `0.3078` `[-0.1783..0.6256]` | `+0.1204` | **`0.28571`** | `0.6752` | `0.5114` | `4.53` | `81.0%` |
| **`USDJPY`** | **`0.543`** | `0.6492` `[0.0203..1.0261]` | `-0.1061` | **`0.7619`** | `0.7926` | `0.9459` | `2.74` | `78.5%` |

## 2. Descriptivo: Canasta de Clústeres (`2009–2011`) en `REP` (`2012–2026`)

| Símbolo | Clústeres Real | Canasta Real `REP` Sh (`t_nw`) | Canastas Nulas Med Sh | `p` Canasta |
| :--- | :---: | :---: | :---: | :---: |
| **`EURUSD`** | `121` | **`0.685` (`1.1`)** | `0.813` | `0.71429` |
| **`USDJPY`** | `170` | **`1.436` (`1.92`)** | `1.439` | `0.52381` |

## 3. Anatomía Diagnóstica de Firmas `.sqx` (Top 8 más frecuentes en `REAL` vs `NULOS`)

### `EURUSD`
| Firma estructural | `N Real` | `Media Nulos` | `Lift` | `Med Sh Neto REP` | `Med Sh Bruto REP` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `STOP|ATR+MACD|EOD_TIME|SIMETRICA` | `15` | `1.15` | `13.04x` | `0.884` | `1.239` |
| `STOP|ATR+BB_BAND+BREAKOUT_HL|TP_AMPLIO|SIMETRICA` | `14` | `0.1` | `140.0x` | `0.388` | `0.575` |
| `STOP|ATR+KC_CHANNEL|EOD_TIME|SIMETRICA` | `10` | `2.35` | `4.26x` | `0.917` | `1.261` |
| `STOP|ATR+KC_CHANNEL|TRAILING|SIMETRICA` | `10` | `1.7` | `5.88x` | `0.42` | `0.778` |
| `STOP|ATR+BREAKOUT_HL+KC_CHANNEL|EOD_TIME|SIMETRICA` | `9` | `0.65` | `13.85x` | `0.554` | `0.86` |
| `STOP|BB_BAND|EOD_TIME|SIMETRICA` | `9` | `5.45` | `1.65x` | `0.734` | `1.047` |
| `STOP|ATR+BREAKOUT_HL+MACD|TP_AMPLIO|SIMETRICA` | `7` | `0.1` | `70.0x` | `0.533` | `0.752` |
| `STOP|ATR+BREAKOUT_HL+KC_CHANNEL|TRAILING|SIMETRICA` | `6` | `0.15` | `40.0x` | `0.376` | `0.587` |

### `USDJPY`
| Firma estructural | `N Real` | `Media Nulos` | `Lift` | `Med Sh Neto REP` | `Med Sh Bruto REP` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `STOP|BREAKOUT_HL+RANGE_EXP|TP_AMPLIO|SIMETRICA` | `27` | `1.2` | `22.5x` | `0.557` | `0.829` |
| `STOP|BB_BAND|TP_AMPLIO|SIMETRICA` | `13` | `6.55` | `1.98x` | `0.463` | `0.652` |
| `STOP|BB_BAND+MACD|TP_AMPLIO|SIMETRICA` | `12` | `1.35` | `8.89x` | `0.783` | `0.953` |
| `STOP|RANGE_EXP|TP_AMPLIO|SIMETRICA` | `8` | `3.05` | `2.62x` | `0.358` | `0.54` |
| `STOP|ATR+MA_TREND|EOD_TIME|SIMETRICA` | `7` | `2.3` | `3.04x` | `0.426` | `0.792` |
| `STOP|BREAKOUT_HL+RANGE_EXP|TRAILING|SIMETRICA` | `7` | `1.0` | `7.0x` | `0.937` | `1.178` |
| `STOP|BB_BAND|EOD_TIME|SIMETRICA` | `6` | `13.8` | `0.43x` | `-0.184` | `0.114` |
| `STOP|ATR|TP_AMPLIO|SIMETRICA` | `6` | `4.45` | `1.35x` | `0.179` | `0.36` |

Diagnóstico de mecanismo: motor congelado `BUILDER_V2` (`IS 2003–2008`, `OOS 2009–2011`), `0` ajuste posterior.
Episodios anuales canastas reales (`REP` puntos estandarizados): EURUSD={'2012': -1.24, '2013': 1.96, '2014': -3.02, '2015': 5.51, '2016': -0.6, '2017': 5.4, '2018': -0.12, '2019': -0.76, '2020': 2.11, '2021': 0.79, '2022': 0.91, '2023': 1.88, '2024': 0.48, '2025': -3.36, '2026': 2.4}; USDJPY={'2012': 5.38, '2013': 5.08, '2014': -4.21, '2015': 1.37, '2016': 5.26, '2017': 3.68, '2018': 0.51, '2019': 0.82, '2020': 5.92, '2021': 1.08, '2022': 2.49, '2023': 0.08, '2024': 1.57, '2025': -2.87, '2026': -4.27}.

**Aporte al referente:** lectura única y limpia de `8.400` estrategias del Builder SQX (`EURUSD` + `USDJPY`) en `REP` (`2012–2026`) contra `20` nulas sintéticas por símbolo (`veredicto=NO_CONFIRMA`, `p_Fisher=0.54959`).
