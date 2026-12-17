# Deriva de índices US en la apertura europea tras una venta: el efecto existe pero se apagó y no paga el micro (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`DERIVA_APERTURA_EUROPEA_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/deriva_apertura_europea_20261217.py`.

**Veredicto: NO_PASA_DESC: las dos reglas dan neto negativo en DESC (VENTA_DIA −0,0961 R, t mensual −2,41; VENTA_ULTIMA_HORA −0,0921 R, t −2,7). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto 0,1304 R contra costo de micros 0,2265 R por operación, unas 21,95 operaciones por mes. ¿De dónde? La condición sí informa: los días sin venta el mismo tramo deja −0,1819 R neto y la regla le gana con p de placebo 0,0025. Pero el bruto cae por época: 2008–2014 0,2784, 2015–2021 0,1121, 2022–2026 −0,0217 R.

## DESC A5, R por operación (1 R = desvío de 120 sesiones del tramo 01:30–03:30)
| Regla | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| VENTA_DIA | 3.007 | 0,1304 | 0,2265 | −0,0961 | −0,171 | −2,41 | 0,0025 |
| VENTA_ULTIMA_HORA | 2.977 | 0,1348 | 0,2269 | −0,0921 | −0,167 | −2,7 | 0,0025 |

## Qué se aprendió
- El mecanismo de Boyarchenko y otros aparece en nuestros datos: tras una venta, el tramo de la apertura europea rinde más que los otros días.
- Se fue apagando: en 2022–2026 el bruto es ≈ 0, así que ni con el costo del mini alcanzaría hoy.
- Con micros (lo que entra en una prop chica) el costo es ≈ 0,23 desvíos por operación: casi el doble del mejor bruto histórico promedio.

## Límites
- Spread nocturno de ES, NQ e YM no medido (se usó el canónico); el resultado es negativo también con el costo base.
- Ventana 01:30–03:30 fija; no se buscaron otras horas para no convertir un nulo en grilla.

## Sin medir
- Spread nocturno real de ES, NQ e YM a las 01:30–03:30 NY.

Frecuencia: 21,95 operaciones por mes en cuatro mercados.
Diagnóstico de grilla: dos reglas fijas, cero perillas.
Episodios: VENTA_DIA: media -0.096 (n 3007); sin los 3 peores meses -0.069; sin los 3 mejores -0.137; peores {'202603': -36.28, '201706': -29.08, '202407': -21.21}; mejores {'201803': 25.56, '202003': 26.25, '201108': 57.71}.
K68: excluye — sesiones con empalme de vencimiento afuera.
