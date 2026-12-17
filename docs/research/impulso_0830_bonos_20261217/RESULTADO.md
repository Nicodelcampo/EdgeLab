# Seguir en ZN/ZB el impulso del dato de las 08:30 hasta la tarde: no hay continuación (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IMPULSO_0830_BONOS_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/impulso_0830_bonos_20261217.py`.

**Veredicto: NO_PASA_DESC: neto −0,1732 R por operación en DESC (t mensual −4,47). No se abre REP.**

Lectura en dos preguntas: ¿gana? No. Bruto −0,0007 R contra costo 0,1725 R, unas 9,03 operaciones por mes. ¿De dónde? De ningún lado: el bruto es cero y los días sin impulso grande dan lo mismo (−0,165 R neto, p de placebo 0,6833). Por época el bruto es −0,0165, −0,0195 y 0,0437 R.

## DESC A5, R por operación (1 R = desvío de 120 sesiones del tramo 08:45–15:00)
| Regla | Ops | Bruto | Costo | Neto | Neto adverso | t mensual | p placebo |
|---|---|---|---|---|---|---|---|
| IMPULSO_0830_BONOS | 1.237 | −0,0007 | 0,1725 | −0,1732 | −0,2833 | −4,47 | 0,6833 |

## Qué se aprendió
- El impulso de los primeros 15 minutos tras el dato no sigue en la sesión: el precio de las 08:45 ya incorpora el dato en ZN y ZB.
- Con esto la familia IMPULSO_POST_MACRO queda vacía también en bonos, el mercado donde el dato es la noticia principal.
- La idea ID28 (alivio 13:05–15:55) no se corrió: la puerta de movimiento dio 0,65 desvíos necesarios en ZN.

## Límites
- Sin stop (la ficha pedía 1,25 ATR20); con bruto cero un stop no cambia el signo.
- Umbral por cuartil en lugar de 0,40 ATR20; misma frecuencia esperada.

## Sin medir
- Sorpresa del dato contra el consenso (sólo se usó la reacción del precio).

Frecuencia: 9,03 operaciones por mes en dos mercados.
Diagnóstico de grilla: una regla fija, cero perillas.
Episodios: IMPULSO_0830_BONOS: media -0.173 (n 1237); sin los 3 peores meses -0.140; sin los 3 mejores -0.199; peores {'201801': -17.07, '202411': -16.3, '201309': -13.33}; mejores {'202506': 5.84, '202504': 7.37, '202310': 9.76}.
K68: excluye — sesiones con empalme de vencimiento afuera.
