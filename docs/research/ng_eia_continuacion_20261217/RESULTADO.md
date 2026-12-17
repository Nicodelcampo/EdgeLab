# Gas natural a favor del movimiento tras el informe de inventarios, con spread medido (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`NG_EIA_CONTINUACION_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ng_eia_continuacion_20261217.py`.

**Veredicto: NO_PASA_DESC: ninguna de las dos reglas paga el costo con claridad. REP queda sin leer**

Lectura en dos preguntas: ¿gana? No. Cualquier movimiento: −0,0252 R por operación (p 0,77). Sólo movimientos grandes: 0,0344 R (p 0,22). ¿De dónde? Con movimiento grande el informe sí rinde más que los demás días a la misma hora (p de placebo 0,0025), pero el bruto (0,0907 R) no llega al doble del costo (0,0563 R).

## DESC, en R por operación (1 R = 0,5·ATR20)
| Regla | Ops | Bruto | Costo | Neto | Sharpe | p | p placebo |
|---|---|---|---|---|---|---|---|
| Cualquier movimiento | 501 | 0,0298 | 0,055 | −0,0252 | −0,23 | 0,773 | 0,220 |
| Movimiento > 0,15·ATR | 305 | 0,0907 | 0,0563 | 0,0344 | 0,24 | 0,217 | 0,003 |

## Movimiento > 0,15·ATR por época
| Época | Ops | Bruto | Neto | t |
|---|---|---|---|---|
| 2008–2014 | 130 | 0,0939 | 0,0463 | 0,58 |
| 2015–2021 | 110 | 0,0812 | 0,0047 | 0,06 |
| 2022–2026 | 65 | 0,1005 | 0,0609 | 0,58 |

## Qué se aprendió
- Hay algo de continuación después de una sorpresa grande y es parejo en las tres épocas, pero es del tamaño del costo.
- Bajar el spread estimado de 2 ticks al medido no alcanzó: la comisión y el deslizamiento pesan más que el spread.

## Límites
- Las semanas con feriado no se siguen.
- No se usó la sorpresa contra el consenso (no hay serie): el movimiento de 15 minutos hace de aproximación.
- El umbral de 0,15 se tomó de F14, no se buscó otro.

## Sin medir
- Gas natural con la sorpresa del informe contra el consenso (falta la serie).

Frecuencia: 3,94 operaciones por mes; 2,46 con movimiento grande.
Diagnóstico de grilla: una regla fija y su versión con umbral ya usado; cero perillas elegidas.
Episodios: media +0.034 (n 305); sin los 3 peores meses +0.059; sin los 3 mejores -0.002; peores {'201410': -2.54, '201101': -2.15, '201911': -2.14}; mejores {'201411': 3.59, '202206': 3.68, '200909': 3.76}.
K68: excluye sesiones con empalme.
