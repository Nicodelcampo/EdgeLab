# Pre-registro: transferencia internacional moderna (`2006–2026`, sólo `DESC + REP` de A5) de `IBS` y `TEMPORADA_RESULTADOS`

Estado: PRE-REGISTRO
Fecha: 2026-12-12
Etapa del embudo: EF3 (réplica en `6` mercados internacionales fuera de EE.UU. sobre tramos `DESC` y `REP` de `edgelab.holdout.a5_bloque`; `HOLDOUT`, `EMBARGO` y `TERMINAL >= 2026-10-01` 100% sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado; se mantienen congeladas exactamente las dos reglas de `IDEAS_BARATAS_T1` sin grilla ni variantes nuevas, evaluadas por separado en `DESC` y `REP` (nunca `HOLDOUT`/`TERMINAL`).
Antecedentes: `tools/antecedentes.py`: `IDEAS_BARATAS_T1` (`IBS` positivo en DESC+REP en US y `HOLDOUT A5` `YM/RTY`; `TEMPORADA_RESULTADOS__RTY` única celda `GANA` en REP `LOTE7_REP.md`), `PRE2006_IBS_TEMPORADA` (confirmó `TEMPORADA_RESULTADOS` en `1990–2005` en `9/10` índices, `Stouffer p=0,0001`, y acotó `IBS` al régimen moderno), y `NO_REPETIR` (`F-MOTOR-SWING-PROP`, `F-TEMPORADA-RESULTADOS-VARIANTES-NO`, `F-C2-VBB-DBO-P80`).
Potencia previa: cada índice internacional tiene ~115 meses entre `DESC` (~76 meses) y `REP` (~39 meses), ~220 ops `IBS` y ~190 ops `TEMPORADA_RESULTADOS` en `DESC+REP` (~1.200 ops por familia en `Intl-6`; potencia `> 0,80` para detectar `+0,10 R` en canasta `Intl-6`).
Cambio respecto a falla previa: en cumplimiento estricto de `F-TEMPORADA-RESULTADOS-VARIANTES-NO`, no se optimizan horarios ni stops sobre índices US ni se reabre `DESC` US; se transfieren las 2 reglas originales sin tocar a 6 índices fuera de EE.UU. (`^GDAXI`, `^FCHI`, `^FTSE`, `^N225`, `^HSI`, `^AXJO`) y se contrastan contra `DEUIDXEUR` M1 real (`ask - bid`).

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  - `IBS`: en el régimen moderno (`2006–2026`) la provisión de liquidez al cierre tras sesiones vendedoras (`IBS < 0,10 -> > 0,50`) es fuerte en índices US (`YM`, `RTY`); si el mecanismo es global de flujos ETF/market-making al cierre, debe aparecer en Europa y Asia-Pacífico en `2006–2026`.
  - `TEMPORADA_RESULTADOS`: tras haber ganado en `1990–2005` en `9/10` índices (`Stouffer p = 0,0001`) y en `REP` `2006–2026` en `US`, los flujos institucionales en semanas de reportes trimestrales (`10–45` días post-trimestre) deben mantenerse en Europa y Asia-Pacífico en `2006–2026`.
- **Cómo podría refutarse:**
  - Si en `DESC+REP` (`2006–2026-09`) la canasta `Intl-6` rinde `<= 0` neto con `8 bps` o se anula bajo costo adverso (`16 bps`), si `IBS` no supera al placebo de momento (`IBS >= 0,10`), o si `TEMPORADA_RESULTADOS` no supera a las semanas fuera de ventana de resultados.

## Reglas congeladas (`12` pruebas: `6` índices × `2` reglas)

- **Universo:** `^GDAXI` (DAX), `^FCHI` (CAC 40), `^FTSE` (FTSE 100), `^N225` (Nikkei 225), `^HSI` (Hang Seng), `^AXJO` (ASX 200), Yahoo Finance v8 diario (`2006-01-01` .. `2026-09-30`), filtrando únicamente sesiones `a5_bloque(f) in ("DESC", "REP")`. Complemento de fricción real con `E:\dukascopy_parquet_dev\DEUIDXEUR\DEUIDXEUR_m1.parquet` (`ask - bid` medido).
- **Riesgo `R` y costos:** `R = ATR20` diario causal (`shift 1`); fricción `8 bps` base y `16 bps` adverso (escalada a `precio[d] * bps / atr[d]`).
- **Reglas:** `IBS` (< 0,10 al cierre -> > 0,50 al cierre, tope 10 sesiones) y `TEMPORADA_RESULTADOS` (lunes apertura a viernes cierre en ventana `10..45` días post-trimestre).

Diagnóstico de mecanismo: no aplica búsqueda de grilla — `2` reglas congeladas sin ajuste de perillas (`n_efectivo = 1` por celda) sobre `6` mercados nuevos fuera de EE.UU.; se reportan `DESC` y `REP` por separado, `DESC+REP` conjunto y episodios extremos.
Pregunta 1: serie mensual neta (`R neto/op`, `R/mes`, `Sharpe anual` mensual con `IC90`, `t`, `p_boot`) en `DESC` y `REP` por índice y canasta `Intl-6`, pagando `Benjamini-Hochberg (q = 0,10)` sobre `12` pruebas (`INTL_MODERNO_IBS_TEMP`) + Stouffer combinado.
Pregunta 2: exceso neto frente a placebo de momento (`IBS >= 0,10`) para `IBS` y frente a semanas control fuera de temporada para `TEMPORADA_RESULTADOS`.
Frecuencia: `~1,8` ops/mes por índice para `IBS` y `~1,7` ops/mes para `TEMPORADA_RESULTADOS` (`~20` ops/mes combinadas en `Intl-6`); se compara `R/mes` y consistencia contra `1990–2005` y `US`.
