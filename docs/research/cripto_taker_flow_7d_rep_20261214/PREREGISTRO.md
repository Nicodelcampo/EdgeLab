# Pre-registro: cripto_taker_flow_7d_rep_20261214 (`CRIPTO_MN_BAJA_ROTACION_20261214`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF3 (`REP` única congelada A5 autorizada por Nico el 2026-12-14; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición `REP` de A5 sin tocar `HOLDOUT` ni `TERMINAL`; §3 costos `0/10/40 bps` sobre turnover real; §4/#11 lectura en dos preguntas).
Antecedentes: `PISTA_VIVA`: `F-CRIPTO-TAKER-FLOW-7D-DB-PISTA`; `NO_REPETIR`: `F-CRIPTO-MN-4H1D-DESC-NO`, `F-CRIPTO-MN-14D-LVOL-DESC`.
Cambio respecto a falla previa: En `cripto_mn_baja_rotacion_20261214` la única prueba que combinó Sharpe positivo neto hasta `40 bps`, rotación comprimida (`7,7×`, `0.161/día`) y `p_plac = 0.0025` en `DESC` (`Sh 0 bps +1.061 q_BH=0.0809`, `Sh 10 bps +0.933 p=0.0450`) quedó fuera de `REP` solo por el ajuste BH entre 3 hipótesis a `10 bps` (`q=0.1350`). Aquí se realiza **una sola lectura congelada en `REP`** (`1` prueba, sin ajustar parámetros) bajo `Lighter 0 bps` y `10 bps` fallback + estrés `40 bps`.
Potencia previa: En `REP` A5 (`~13–14` meses / ~`360–400` días con `1` sola hipótesis, alfa `0,05` unilateral), lectura única confirmatoria de signo, placebo permutado y combinación con `CRIPTO_COMBO`.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** El flujo agresivo comprador (`taker_qvol / qvol`) acumulado durante `7d` captura presión institucional persistente entre perpetuos líquidos (`top-30` causal de `221` pares), mientras que la banda muerta (`entrada top-6 / retención <= 12`) preserva la exposición sin quemar fricción diaria.
- **Cómo podría refutarse:** Si en `REP` rinde Sharpe `<= 0` bajo `10 bps` o `0 bps`, cae frente al placebo permutado con idéntica banda muerta (`B = 400`, `p >= 0,10`), o no mejora el combo frente a `CRIPTO_COMBO`.

K68: no aplica (perpetuos USDT continuos PIT `< 2026-10-01` sin empalmes CME).
Diagnóstico de mecanismo: no aplica — lectura única en `REP` de regla congelada en `DESC`.
Pregunta 1: Serie neta mensual en `REP` (`0 bps` Lighter Post-Only, `10 bps` fallback, `40 bps` estrés; `1` prueba sin multiplicidad interna).
Pregunta 2: Exceso frente a placebo permutado con banda muerta (`B = 400`) y correlación + combinación `50/50` frente a `CRIPTO_COMBO` en `REP`.
Frecuencia: Rebalanceo diario condicional con banda muerta (`~28` pasos/mes, rotación esperada `~0,16/día`); se reportará turnover real, Sharpe `[IC90]`, `MDD`, episodios y correlación con `CRIPTO_COMBO`.
