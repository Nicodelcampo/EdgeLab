# Pre-registro: cripto_mn_ortogonal_db_20261214 (`CRIPTO_MN_ORTOGONAL_DB_20261214`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC < 2026-04-01` primero; lectura única congelada en `REP` SÓLO para pruebas que superen `BH q=0,10` + placebo `p<0,05` en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos `0/10/40 bps` sobre turnover real; §4/#11 causalidad estricta sin look-ahead `D+1` sobre `ret_fwd`).
Antecedentes: `EN_SEGUIMIENTO`: `F-CRIPTO-TAKER-FLOW-7D-DB-HOLDOUT`; `NO_REPETIR`: `F-CRIPTO-MN-4H1D-DESC-NO`, `F-CRIPTO-MN-14D-LVOL-DESC`.
Cambio respecto a falla previa: Se evita momentum `14d` (`corr +0,713` con `CRIPTO_COMBO`) y baja volatilidad bajista aislada (`F-CRIPTO-MN-14D-LVOL-DESC`), así como el sesgo `0,427%` `ret_fwd` ya corregido en `AUDITORIA_SESGOS.md`. Se evalúan **2 factores microestructurales ortogonales** con idéntica compresión de turnover (`top-6 / retención <= 12` sobre `top-30` líquido causal de `221` pares PIT): (1) `XS_TICKET_SIZE_7D_DB` (expansión de tamaño medio por operación `(qvol_7d/count_7d) / (qvol_30d/count_30d)` — huella institucional de órdenes grandes), y (2) `XS_NEG_SKEW_14D_DB` (`-skew_14d` de retornos 4H logarítmicos — corto en monedas con cola positiva tipo lotería, largo en distribución negativa/estable).
Potencia previa: En `DESC` (`40` meses `A5 DESC`, `1.151` días sobre `221` pares PIT), potencia >`0,85` para detectar `Sharpe >= 0,90` neto tras `10 bps` con baja rotación.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** (1) Cuando el ticket promedio de órdenes crece respecto a su propia historia `30d` sin depender del signo del precio reciente, refleja entrada institucional concentrada distinta del momentum `1D/4H`; (2) En cripto perpetuos los inversores minoristas sobrepagan altcoins con asimetría positiva extrema («tickets de lotería»), generando prima negativa futura frente a pares con asimetría negativa o neutra.
- **Cómo podría refutarse:** Si en `DESC` alguno no supera `BH (q = 0,10)` bajo `10 bps` fallback, cae bajo `40 bps`, no supera su placebo con banda muerta (`B = 400`, `p < 0,05`), o correlaciona `> 0,55` con `CRIPTO_COMBO`.

K68: no aplica (perpetuos USDT continuos PIT `< 2026-10-01` sin empalmes CME).
Diagnóstico de mecanismo: no aplica — 2 hipótesis prespecificadas con parámetros congelados.
Pregunta 1: Serie mensual neta en `DESC` (`10 bps` fallback + `0 bps` Lighter Post-Only y `40 bps` estrés) con BH (`q = 0,10`) sobre 2 pruebas; lectura única en `REP` sólo para ganadoras.
Pregunta 2: Exceso frente a placebo permutado con banda muerta (`B = 400`) y correlación mensual frente a `CRIPTO_COMBO` y `XS_TAKER_FLOW_7D_DB`.
Frecuencia: Rebalanceo diario condicional por banda muerta (`top-6 / hold <= 12`, ~`28` pasos/mes); se declarará turnover diario, retorno anualizado, Sharpe `[IC90]`, `MDD` y episodios.
