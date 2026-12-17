# Revertir en la apertura de Londres una sesión asiática grande en euro y libra: se apagó y hoy pierde (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`LONDRES_REVIERTE_ASIA_FX_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/londres_revierte_asia_fx_20261217.py`.

**Veredicto: NO_PASA_DESC: neto −0,0349 R por operación en DESC (t mensual −1,23). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto 0,0286 R contra costo 0,0635 R, unas 13,05 operaciones por mes. ¿De dónde? No es la extensión asiática: los días con Asia chica la misma operación deja −0,0368 R (p de placebo 0,4389). El bruto cae por época: 0,0995, 0,0099 y −0,0746 R.

## DESC A5, R por operación (1 R = desvío de 120 sesiones del tramo 03:05–09:30)
| Regla | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| LONDRES_REVIERTE_ASIA | 1.788 | 0,0286 | 0,0635 | −0,0349 | −0,0666 | −1,23 | 0,4389 |

## Qué se aprendió
- Hubo algo en 2008–2014 (bruto 0,0995 R) que desapareció; en 2022–2026 revertir Asia pierde.
- El tamaño de Asia no agrega nada: la regla rinde igual que la misma operación los días tranquilos.

## Límites
- Sin stop (la ficha pedía 1,25 ATR20); umbral por tercio superior en lugar de 0,50 ATR20.
- No se distinguió Asia con o sin noticias (la ficha lo supone sin medirlo).

## Sin medir
- Asia con noticias frente a Asia sin noticias.

Frecuencia: 13,05 operaciones por mes en dos mercados.
Diagnóstico de grilla: una regla fija, cero perillas.
Episodios: LONDRES_REVIERTE_ASIA: media -0.035 (n 1788); sin los 3 peores meses -0.018; sin los 3 mejores -0.055; peores {'202211': -10.78, '201501': -10.07, '201410': -9.98}; mejores {'200811': 9.85, '200708': 11.71, '200903': 11.78}.
K68: excluye — sesiones con empalme de vencimiento afuera.
