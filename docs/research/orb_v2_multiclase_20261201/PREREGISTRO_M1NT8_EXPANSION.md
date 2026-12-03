# Pre-registro — Expansión M1NT8 de ORB-V2-MC (8 Futuros Reales, 2026-12-01)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — aplican K1–K52 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL, NG, SI, HG, ZB y ZN, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF3` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`orb0100_20261021`, `orb_nq_20261108`, `orb_a5_20261118`, `externas_estructurales_a5_20261118`, `t_regimen_20261118`, `orb_v2_mc_20261201`). Sobre los primeros 5 activos de `ORB-V2-MC` (`DESC`), `V4_DRIVE30_NEUTRO` concentró la señal neta en `M1DK:LIGHTCMDUSD` (`t = +2,44`, `R neto = +0,107`, 4/5 bloques) y `M1NT8:NQ` (`t = +2,24`, `R neto = +0,074`, 5/5 bloques), aún por debajo del umbral de selección del nulo (`p95 = 2,75–3,05`). La incorporación de 8 futuros reales M1 de NinjaTrader 8 (`nicolasbuttaro/edgelab-nt8-m1-futuros`, subidos el 2026-12-02) reemplaza proxies CFD (`CL`, `6E`) y agrega cuatro clases ortogonales genuinas (energía gas natural, metales industriales/plata, libra esterlina y bonos del Tesoro CBOT).

Cambio respecto a falla previa:
1. Se conservan sin cambios las 6 definiciones causales estructurales de `ORB-V2-MC` (stop mínimo `>= 0,65 * ATR20_D1` y salida `fin_t` aritmética), evitando micro-stops (`F-ORB5-BRUTO-ESTABLE`, `[NO_REPETIR]`), pullbacks 15m (`F-ORB-EMA20-NQ-STOP-OPUESTO`, `[NO_REPETIR]`) y salidas técnicas tempranas (`F-SALIDA-TECNICA-REGALA-LA-GANANCIA`, `[NO_REPETIR]`).
2. Se agregan sesiones nativas exactas por clase: Metales COMEX `08:20–16:30 NY` (`SI`, `HG`, análogos a `GC`), Energía NYMEX `09:00–16:30 NY` (`CL`, `NG`), Divisas CME Londres+NY `03:00–16:30 NY` (`6E`, `6B`) y Bonos del Tesoro CBOT `BONO` `08:20–15:00 NY` (`ZB`, `ZN`, apertura cash 08:20 ET / 07:20 CT hasta liquidación 15:00 ET / 14:00 CT).
3. En `config/costos/costos_canonicos.json`, `6E` y `6B` tienen spread medido (`1,34` y `1,06` ticks); para `CL, NG, SI, HG, ZB, ZN` se declara explícitamente el uso de spread estimado K33 (`1` tick en `CL, ZB, ZN`; `2` ticks en `NG, SI, HG`). Ninguno entra a promoción real sin medición empírica de spread si la señal sobreviviera el embudo.

Potencia previa: Con 8 futuros M1 reales adicionales (`4.68M–6.97M` velas por contrato, spans `2006/2012–2025-07-31`), se agregan 8 corridas independientes en la familia `ORB-V2-MC` (las mismas 6 definiciones congeladas de `ORB-V2-MC`, sin ajustar parámetros por activo) con longitud comparable a 13–19 años por activo, cubriendo energía (`CL, NG`), metales (`SI, HG`), divisas (`6E, 6B`) y tasas (`ZB, ZN`) para aumentar el número efectivo de activos no correlacionados respecto a la renta variable US.

Diagnóstico de mecanismo:
- **Justificación económica:** La extensión de las mismas 6 reglas causales de rango/impulso inicial desde proxies CFD y 4 índices altamente correlacionados hacia futuros reales de energía, metales, divisas y bonos del Tesoro permite evaluar si el desequilibrio de apertura y la persistencia hasta el cierre nativo (`V4_DRIVE30_NEUTRO`, `V3_DUAL_THRUST_EOD`, etc.) existen en flujos físicos, macroeconómicos y de curva de tasas independientes del sesgo alcista de equities US. En bonos CBOT (`ZB`, `ZN`), la apertura de pit/macro de `08:20 NY` coincide con los comunicados macro de EE. UU. (08:30 ET) y el flujo institucional de renta fija hasta el settlement de las `15:00 NY`.
- **Cómo podría refutarse:** (a) Si `V4_DRIVE30_NEUTRO` o `V3_DUAL_THRUST_EOD` observados en `CL` Dukascopy no se sostienen en el futuro real `M1NT8:CL` ni en `NG/SI/HG/6E/6B/ZB/ZN` en `DESC` (`<= 2018-12-31`); (b) si las celdas elegibles (`fricción <= 0,08 R`) no superan el percentil 95 del nulo de búsqueda ni al control pareado de exposición (`V1_CTRL` / `V4_EXTREMO`); (c) si al pasar a `REP` (`2019–2025-07`) tras un congelamiento explícito el efecto colapsa o cae por debajo de la fricción bajo escenario `adverso`.

## Futuros M1NT8 incorporados (todos `<= 2025-07-31`)

| Fuente Kaggle | Activo costo | Clase / Sesión | Apertura NY | Cierre `fin_t` | Rango A5 (`DESC`+`REP`) | Spread K33 |
| --- | --- | --- | --- | --- | --- | --- |
| `M1NT8:CL` | `CL` | Energía NYMEX | `09:00` | `16:30` | `20080722–20250731` | estimado (1 tick) |
| `M1NT8:NG` | `NG` | Energía NYMEX | `09:00` | `16:30` | `20080602–20250731` | estimado (2 ticks) |
| `M1NT8:SI` | `SI` | Metal COMEX | `08:20` | `16:30` | `20080114–20250731` | estimado (2 ticks) |
| `M1NT8:HG` | `HG` | Metal COMEX | `08:20` | `16:30` | `20120130–20250731` | estimado (2 ticks) |
| `M1NT8:6E` | `6E` | FX CME | `03:00` | `16:30` | `20060110–20250731` | medido (1,34 ticks) |
| `M1NT8:6B` | `6B` | FX CME | `03:00` | `16:30` | `20060110–20250731` | estimado/medido (`1,06` ticks) |
| `M1NT8:ZB` | `ZB` | Bonos CBOT (`BONO`) | `08:20` | `15:00` | `20110104–20250731` | estimado (1 tick) |
| `M1NT8:ZN` | `ZN` | Bonos CBOT (`BONO`) | `08:20` | `15:00` | `20060110–20250731` | estimado (1 tick) |
