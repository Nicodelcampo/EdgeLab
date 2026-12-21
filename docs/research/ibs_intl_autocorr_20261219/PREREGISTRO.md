# Pre-registro: ibs_intl_autocorr_20261219 (`IBS_INTL_AUTOCORR`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
Herramienta: `tools/ibs_intl_autocorr_20261219.py` (arma las operaciones; `edgelab.sdk.regla_fija.correr` mide, decide y guarda).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos: spread medido de Dukascopy como en la campaña base; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `ibs_rth_intl_motor_20261219` (NO_NOMINA): la misma operación IBS en estos 6 CFD, sin interruptor, se leyó en DESC (mejor
celda ASX t 1,72 contra corte 2,07) y **su REP no se leyó**. Esta prueba vuelve a leer DESC de esos mercados con un filtro nuevo:
DESC no es virgen (se conoce el resultado sin filtro), REP sí.
Cambio respecto a falla previa: el interruptor de autocorrelación negativa, fijado acá desde la literatura (doc 210: la reversión diaria del
S&P paga desde que su autocorrelación pasó a negativa; `docs/research/SSRN_COMBINACIONES_20261219.md` C5), no elegido mirando DESC.
Una sola prueba (la canasta), sin menú ni umbrales a elegir.
Potencia previa: con el t que dé DESC, `python -m edgelab potencia --t <t> --meses <meses DESC> --desde 2016-01`; REP se abre sólo si la
potencia es ≥ 0,5. Si no alcanza: TRIAJE, REP no se gasta.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** IBS bajo es reversión de corto plazo; paga donde el mercado revierte día a día (autocorrelación negativa,
  típicamente por provisión de liquidez y rebalanceo) y no donde tiene inercia. El nulo internacional puede venir de mezclar los dos regímenes.
- **Cómo podría refutarse:** neto ≤ 0 en DESC con el interruptor; no le gana a la misma operación con autocorrelación ≥ 0 (placebo `NADA`);
  se anula con costo adverso (3× spread); NO_GANA en REP.

## Regla (congelada)
- Mercados (6, Dukascopy M1 con spread medido, `INTL_6_CFG`): DAX, CAC, FTSE, Nikkei, ASX 200, Hang Seng; sesión local de la campaña base.
- Señal: IBS de la sesión local d = (cierre − mínimo)/(máximo − mínimo) < 0,10.
- Interruptor: autocorrelación de primer orden de los retornos diarios (cierre a cierre, log) de los 252 días hasta el cierre de d incluido
  (mínimo 126). **EVENTO** si es < 0; **NADA** (placebo) si es ≥ 0.
- Operación: comprar la sesión d+1 de apertura a 5 minutos antes del cierre local, como la campaña base. 1 R = desvío de 120 sesiones
  previas de ese tramo. Costo = spread medido; adverso = 3× spread.
- K68: pares no contiguos (otro bloque A5 o hueco > 4 días) afuera.

K68: excluye — pares no contiguos fuera (bloque A5 distinto o hueco > 4 días).
Diagnóstico de mecanismo: no aplica — interruptor y umbral fijados acá, sin grilla.
Pregunta 1: serie neta mensual de la canasta en DESC (`regla_fija`, bootstrap mensual); REP sólo si nomina y la potencia ≥ 0,5, con LECTURA-A1.
Pregunta 2: exceso frente a la misma operación IBS con autocorrelación ≥ 0 (`NADA`, 400 sorteos) y por época.
Encaje: cuenta=intradia_prop; ops_mes=5.4; ops_rep=120; potencia_rep=0.5; bruto_sd=0.079

Nota de encaje: conteo previo sin ganancias (`--contar`, DESC 68 meses): 368 eventos de 731 operaciones IBS (5,41/mes; JPN 103, FRA 77,
AUS 71, HKG 43, DEU 42, GBR 32). `ops_rep` ≈ 5,4 × 22 meses REP. `potencia_rep` = 0,5 es la condición para abrir REP, no una estimación.
`bruto_sd` 0,079 de la campaña base (costo medio frente al desvío de la sesión).
Frecuencia: ≈ 5,4 operaciones por mes en la canasta; una sesión local cada una, plana de noche. Reporte en R neto por mes.
