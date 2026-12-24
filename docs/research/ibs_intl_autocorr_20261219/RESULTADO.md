# El interruptor de autocorrelación negativa no rescata IBS en índices internacionales: neto ≈ 0 en DESC, ganaba hasta 2021 y pierde desde 2022 (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_INTL_AUTOCORR_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_intl_autocorr_20261219.py`.

**Veredicto: NO_PASA_DESC: la canasta de 6 CFD con autocorrelación negativa deja −0,0051 R por operación en DESC (bruto 0,025, costo 0,0301; t mensual −0,09). REP queda sin leer.**

Lectura en dos preguntas: ¿gana? No. Neto prácticamente cero y negativo con costo adverso. ¿De dónde? El interruptor no separa: la misma operación con autocorrelación ≥ 0 rinde parecido (p placebo 0,3915). Por época, 2015–2021 ganaba (+0,15 R, t 1,36) y 2022–2026 pierde (−0,08 R): el nulo internacional parece de régimen reciente, no de mezclar regímenes de autocorrelación.

## DESC (R por operación; 1 R = desvío de 120 sesiones del tramo)
| Ops | Ops/mes | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| 368 | 5,41 | 0,025 | 0,0301 | −0,0051 | −0,0653 | −0,09 | 0,3915 |

## Qué se aprendió
- La autocorrelación diaria de 252 días no ordena dónde paga IBS fuera de EE. UU.
- IBS en índices internacionales dejó de pagar desde 2022 en DESC.

## Límites
- DESC no virgen: ya se conocía el resultado sin interruptor (ibs_rth_intl_motor_20261219).
- Spread de Dukascopy como costo; entrada a la apertura, no retroceso.

## Sin medir
- Entrada de retroceso en los CFD internacionales.
- Interruptor sobre IBS de EE. UU. (ya confirmado sin él).

Frecuencia: 5,41 operaciones por mes en la canasta.
Diagnóstico de grilla: interruptor y umbral fijados en el pre-registro; una sola prueba.
Episodios: No aplica: no nominada.
K68: excluye — pares no contiguos fuera.
