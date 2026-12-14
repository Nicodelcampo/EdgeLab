# Pre-registro: réplica limpia pre-2006 (`1990–2005`) de `IBS` y `TEMPORADA_RESULTADOS` en 10 índices globales

Estado: PRE-REGISTRO
Fecha: 2026-12-12
Etapa del embudo: EF3 (réplica histórica limpia pre-2006 sobre datos diarios nunca mirados, estrictamente `< 2006-01-01`; `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado; reglas heredadas y congeladas de `IDEAS_BARATAS_T1`, sin grilla ni variantes nuevas, lectura única de ventana histórica `< 2006-01-01`.
Antecedentes: `tools/antecedentes.py`: `IDEAS_BARATAS_T1` (`IBS` positivo en DESC+REP en índices US y `HOLDOUT A5` `YM/RTY`; `TEMPORADA_RESULTADOS__RTY` única celda `GANA` en REP `LOTE7_REP.md`), `HOLDOUT_A6_IBS_DONCH`, y `NO_REPETIR` (`F-MOTOR-SWING-PROP`, `F-TEMPORADA-RESULTADOS-VARIANTES-NO`, `F-C2-VBB-DBO-P80`).
Potencia previa: `CONFIANZA_SIN_MAS_DATOS.md` señaló datos diarios previos a 2006 como la vía directa para multiplicar `N` limpio: ~192 meses por índice (1990–2005), ~250–350 operaciones `IBS` por índice y ~220–270 semanas de `TEMPORADA_RESULTADOS` por índice (`n > 1000` en canasta US-4 y `n > 2000` en Global-10; potencia `> 0,80` para detectar `+0,10 R` en canasta conjunta).
Cambio respecto a falla previa: `F-TEMPORADA-RESULTADOS-VARIANTES-NO` prohíbe insistir con variantes de horarios o stops en `DESC 2006–2026`; aquí se congelan sin cambios las dos reglas originales exactas de `IDEAS_BARATAS_T1` y se miden exclusivamente en 16 años nunca mirados (`1990–2005`, Yahoo Finance diario verificado con `High > Low` real), sin tocar `DESC` ni duplicar Carril 2 sobre `2006–2026`.

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  - `IBS`: provisión de liquidez al cierre diario tras una sesión vendedora extrema (`IBS < 0,10`) con salida al recuperarse el punto medio del rango (`IBS > 0,50`, tope `10` sesiones). Si es un mecanismo estructural de microestructura/flujo y no un artefacto posterior a 2006, debe aparecer también en `1990–2005` tanto en EE.UU. como en Europa y Asia-Pacífico.
  - `TEMPORADA_RESULTADOS`: prima estacional de anuncios corporativos (`10` a `45` días corridos tras el cierre de trimestre) por incertidumbre y flujos institucionales de rebalanceo durante la ventana de reportes.
- **Cómo podría refutarse:**
  - Si en `1990–2005` el `R neto` medio de la canasta `US-4` o `Global-10` cae `<= 0` con costos realistas (`5 bps` EE.UU. / `8 bps` Internacional) o se invierte bajo costo `adverso` (`10 bps` / `16 bps`), si `IBS` no supera al placebo de momento (`IBS >= 0,10`), o si `TEMPORADA_RESULTADOS` no supera a las semanas fuera de ventana de resultados (exceso `<= 0`).

## Reglas congeladas (`20` pruebas: `10` índices × `2` reglas)

- **Universo (`10` índices diarios Yahoo Finance v8, `1990-01-01` .. `2005-12-31`):**
  - `US-4`: `^GSPC` (S&P 500), `^NDX` (Nasdaq 100), `^DJI` (Dow Jones), `^RUT` (Russell 2000).
  - `Intl-6`: `^GDAXI` (DAX), `^FCHI` (CAC 40), `^FTSE` (FTSE 100), `^N225` (Nikkei 225), `^HSI` (Hang Seng), `^AXJO` (ASX 200).
  - Filtro de integridad previo al cálculo: se conservan únicamente barras con `Open, High, Low, Close` finitos y `High > Low > 0` (descarta barras sin rango intradiario real).
- **Unidad de riesgo `R` y costos:** `R = ATR20` diario previo (`rolling(20, min_periods=15)` estrictamente causal sobre barras válidas). Costo ida y vuelta escalado al nivel del índice (`precio[d] * bps / atr[d]`): `5 bps` base / `10 bps` adverso en `US-4`, y `8 bps` base / `16 bps` adverso en `Intl-6`.
- **`IBS`:** Compra al cierre del día `d` si `IBS = (C - L)/(H - L) < 0,10`; venta al cierre del primer día `e > d` con `IBS > 0,50` o tope `10` sesiones (`e <= d + 10`), sin superposición (`d = e + 1`).
- **`TEMPORADA_RESULTADOS`:** Compra apertura del primer día de la semana (`weekday <= 1`) y venta al cierre del último día de la semana (`weekday >= 3`) cuando el lunes cae `10` a `45` días corridos después del último cierre de trimestre; resto de semanas válidas como control pasivo de la misma duración.

Diagnóstico de mecanismo: no aplica búsqueda de grilla — se evalúan las `2` reglas congeladas de `IDEAS_BARATAS_T1` sin ajuste de parámetros (`n_efectivo = 1` por regla) sobre `10` índices diarios y se reportan episodios y consistencia mensual.
Pregunta 1: serie mensual neta (`R neto/op`, `R/mes`, `Sharpe anual` mensual con `IC90` bootstrap, `t` y `p_boot`) sobre los años nunca mirados `1990–2005` por índice y por canastas (`US-4`, `Intl-6`, `Global-10`), pagando `Benjamini-Hochberg (q = 0,10)` sobre las `20` pruebas (`PRE2006_IBS_TEMPORADA`) + Stouffer combinado.
Pregunta 2: exceso neto frente al placebo de momento (`IBS >= 0,10` del mismo índice) para `IBS`, exceso neto frente a semanas fuera de temporada + exposición pasiva semanal para `TEMPORADA_RESULTADOS`, y correlación/Sharpe/MDD de cartera combinada `IBS + TEMPORADA_RESULTADOS`.
Frecuencia: `~1,5–2,0` ops/mes por índice para `IBS` y `~1,6–1,8` ops/mes por índice para `TEMPORADA_RESULTADOS` (`~3–4` ops/mes combinadas por mercado); se reporta `R/mes` y porcentaje de meses positivos frente a `DESC+REP 2006–2026`.
