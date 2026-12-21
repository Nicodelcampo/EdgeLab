# Strike de mayor interés abierto que vence hoy en QQQ: no atrae a NQ entre las 14:00 y las 15:55 (resultado, 2026-12-21)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`PINNING_QQQ_NQ_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/pinning_qqq_nq_20261219.py`.

**Veredicto: NO_PASA_DESC: el movimiento hacia el strike no paga el costo (bruto 0,0061 R contra 0,0284 R) y no se distingue del mismo movimiento hacia un strike que no vence ese día.**

Lectura en dos preguntas: ¿gana? No. Neto −0,0223 R por operación, p 0,707. REP sin abrir. ¿De dónde? De ningún lado: el placebo con contratos que no vencen da −0,0318 R y la diferencia tiene p 0,382.

## DESC, en R por operación
| Regla | Ops | Bruto | Costo | Neto | Sharpe | p | p placebo |
|---|---|---|---|---|---|---|---|
| PINNING_NQ | 649 | 0,0061 | 0,0284 | −0,0223 | −0,18 | 0,707 | 0,382 |

## Por época
| Regla | Años | Ops | Bruto | Neto | t |
|---|---|---|---|---|---|
| PINNING_NQ | 2008-2014 | 13 | −0,2374 | −0,3644 | −1,6 |
| PINNING_NQ | 2015-2021 | 181 | −0,0209 | −0,0689 | −0,85 |
| PINNING_NQ | 2022-2026 | 455 | 0,0239 | 0,0061 | 0,12 |

## Qué se aprendió
- Con vencimientos diarios (2022–2026) el neto queda en 0,0061 R sobre 455 operaciones, t 0,12: tampoco aparece donde el mecanismo debería ser más fuerte.
- El placebo tiene el mismo signo que el evento, así que lo medido es ir hacia un strike cercano, no el vencimiento.

## Límites
- El interés abierto es la foto del día hábil anterior: no ve las posiciones abiertas en el día.
- La fecha exacta de publicación del interés abierto en la fuente no está documentada.
- Las opciones terminan el 2025-12-15.

## Sin medir
- Pinning con volumen de opciones del día en vez de interés abierto de la víspera.

Frecuencia: PINNING_NQ 6,3 operaciones por mes.
Diagnóstico de grilla: 1 reglas fijas, sin grilla: cero perillas elegidas.
Episodios: PINNING_NQ: media -0.022 (n 649); sin los 3 peores meses +0.020; sin los 3 mejores -0.054; peores {'202504': -12.81, '202412': -7.57, '202502': -5.87}; mejores {'202312': 5.13, '202305': 5.39, '202307': 7.1}.
K68: excluye — sesiones de NQ con empalme roll_nt8 afuera.
