# Otras formas de usar el VIX, el hueco rechazado y el oro de Shanghái
Estado: EXPLORACION, sólo días DESC. Nada confirmado. 2026-12-26.

**Respuesta: ninguna de las tres pistas merece más trabajo, y las formas nuevas del VIX no dejan una regla.**

## Hueco rechazado: estaba inflado
| NQ desde 2020 | Días | Neto | t |
|---|---:|---:|---:|
| Publicado (`reglas_propias_huecos_20261225`) | 128 | +0,114 | 2,9 |
| Rehecho, historial entero | 172 | **+0,063** | 1,8 |
| Rehecho con el historial cortado de antes | 99 | +0,126 | 2,7 |
| Sólo los días que el corte escondía | 74 | −0,018 | −0,3 |

- El error ya corregido (`docs/incidents/HISTORIAL_CORTADO_SOLO_DESC_2026-12-26.md`) dejaba afuera el principio de cada racha. Esos días no participaron de la elección, y ahí no gana.
- EMD, que tampoco la eligió: +0,015 desde 2020 (t 0,4); en días sin señal de NQ, +0,001. YM pierde.
- Hasta 2019 pierde en NQ, ES, YM y EMD.

## Oro de Shanghái
Ya se midió cuatro veces y pierde neto (`F-METALES-PUBLICADAS-SESIONES-CALENDARIO-NO`, `F-METALES-HUECOS-REPO-NO`, `F-IDEAS-WEB-NEON-FUTUROS-NO`, `futuros_flujos_hora_fija_20261225`). Lo que sí vive es otra cosa, `ORO_MADRUGADA`: +0,093, 4 por mes, y no depende de ese horario. Las ventas dan +0,187 y las compras +0,010; es un corte visto después, no una regla.

## Rebote en índices con VIX arriba de 22
Es la misma apuesta que PÁNICO, que en REP y HOLDOUT no concluyó. Desde 2022, por día: REVERSION_DE_DIA +0,075 (t 0,6), DEVUELVE_CON_MIEDO +0,057 (t 0,4). El corte de 22 no está demostrado (`F-REVERSION-DE-DIA-SIN-VIX`).

## Formas del VIX que faltaban (`mapa.py`, `remate.py`)
14 formas (sube junto con el índice, cierra en su mínimo o máximo, pico que se desarma, tres subas, baja de 20, VIX del Nasdaq, Russell u oro caro contra el VIX…), 7 grupos de mercados, 3 ventanas.
- **Mitad contra mitad:** lo elegido en años impares deja +0,012 en pares; lo elegido en pares, −0,016 en impares.
- **Contra el azar:** la mejor celda tiene t 2,9 y el azar llega a eso el 15 % de las veces.
- **El VIX baja de 20:** comprar activos de riesgo da +0,122 (t 2,6, 79 días). Pero al bajar de 18 da −0,108, de 19 +0,011 y de 21 +0,022: es un pico, no una meseta. Descartada.
- **Tres subas seguidas del VIX:** índices +0,145 (t 2,9, 210 días). Donde ya avisaba otra compra de miedo, +0,208; donde no, +0,017. Es la misma apuesta con otro nombre.

**Para qué sirve el VIX acá:** decir cuándo hay miedo. Eso ya lo cobran PÁNICO, IBS_CON_MIEDO y NOCHE_ARRIBA_CON_MIEDO. Otro indicador hecho con el mismo VIX no agrega una apuesta.

Miradas: 315 celdas del mapa (21 de referencia), 23 cortes del remate y 17 del hueco. Reproducir: `mapa.py`, `remate.py`, `hueco.py`.
