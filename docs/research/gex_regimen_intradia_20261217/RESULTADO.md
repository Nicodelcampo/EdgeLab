# Régimen de gamma de los dealers como regla intradía propia (seguir con GEX bajo, revertir con GEX alto): no paga (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`GEX_REGIMEN_INTRADIA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/gex_regimen_intradia_20261217.py`.

**Veredicto: NO_PASA_DESC: GEX_BAJO_SIGUE neto −0,1608 R (t mensual −1,31); GEX_ALTO_REVIERTE neto −0,1181 R (t −2,49). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto −0,1085 y −0,0596 R contra costos de micros 0,0523 y 0,0585 R. ¿De dónde? El régimen empeora la operación en lugar de mejorarla: con otro GEX la misma operación deja −0,0192 y −0,0312 R (p de placebo 1,0 y 0,9401). Por época GEX_BAJO_SIGUE da 0,2521, −0,2623 y −0,0117 R de bruto.

## DESC A5 2011–2026, R por operación (1 R = desvío de 120 sesiones del tramo 10:30–15:55)
| Regla | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| GEX_BAJO_SIGUE | 756 | −0,1085 | 0,0523 | −0,1608 | −0,1784 | −1,31 | 1,0 |
| GEX_ALTO_REVIERTE | 411 | −0,0596 | 0,0585 | −0,1181 | −0,1375 | −2,49 | 0,9401 |

## Qué se aprendió
- Con GEX bajo seguir una primera hora grande pierde en bruto: la gamma negativa agranda el día (F-GEX-DIA-TENDENCIA-REV) pero no le da la dirección de la mañana.
- Con GEX alto revertir la primera hora tampoco paga: el amortiguamiento no alcanza para devolver el movimiento de la mañana.
- Invertir GEX_BAJO_SIGUE sería una regla elegida mirando el resultado (t −1,31, débil); no se hace.

## Límites
- Sin stop (la ficha pedía 1,5 ATR20); umbral de primera hora por tercio superior en lugar de 0,35 ATR20.
- GEX diario de SqueezeMetrics desde 2011; los meses REP ya se habían usado con GEX en otra pregunta.

## Sin medir
- GEX como filtro de tamaño o de stop (magnitud del día) en una regla ya viva.

Frecuencia: 7,41 y 4,03 operaciones por mes en cuatro índices.
Diagnóstico de grilla: dos reglas fijas, cero perillas.
Episodios: GEX_BAJO_SIGUE: media -0.161 (n 756); sin los 3 peores meses +0.006; sin los 3 mejores -0.278; peores {'202003': -62.61, '202201': -34.43, '201812': -28.33}; mejores {'201410': 15.1, '202202': 18.19, '202504': 30.74}.
K68: excluye — sesiones con empalme de vencimiento afuera.
