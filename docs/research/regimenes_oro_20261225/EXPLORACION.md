# ¿Lo que ganó sólo en 2025-26 puede seguir ganando?
Estado: EXPLORACION, sólo días DESC.

> **Corrección del 2026-12-25 (tarde).** El rango medio cruzaba los huecos entre tramos DESC. Rehecho con sesiones seguidas y el spread nocturno medido de SIL y MHG (`regimenes_oro_20261225/CORREGIDO.txt`): a precio de hoy y sin 2025-26, base +0,046 (t 3,2, 12 de 17 años, costo doble +0,029); 0,3 ATR sin filtro +0,090 (t 3,2, 13 de 17); V1 +0,086 (t 1,9). El fallo «puede seguir» se mantiene para la base y pasa de la V1 a 0,3 ATR sin filtro. Sólo en oro la base da t 1,2: hacen falta los tres metales. Las tablas de abajo son las anteriores. Ver `docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md`.
2026-12-25. Tres reglas ya congeladas, sin variantes nuevas. Detalle en `SALIDA.txt` y `REGIMEN.csv`.

## Respuesta
Hay que separar dos cosas que se movieron juntas en 2025-26:
1. **El precio.** El costo en dólares es casi fijo. Con el oro a 4.163 USD pesa mucho menos que con el oro a 1.300. Esto dura mientras el precio siga alto.
2. **La agitación.** El rango diario fue 2,9 % en 2026, contra 1,0 a 1,5 % de casi todos los años desde 2014. Esto se apaga.

Rehice la historia con el costo de hoy: cada operación vieja, con su propio rango relativo, pero a precio actual.

| Regla | Neto real 2008-24 | **Neto 2008-24 a precio de hoy** | Años + | Neto 2025-26 | Fallo |
|---|---|---|---|---|---|
| Reapertura base (0,2 ATR) | +0,017 (t 1,3) | **+0,048 (t 3,7)** | 14/17 | +0,129 (t 2,5) | puede seguir |
| Reapertura V1 (0,3 ATR y víspera movida) | +0,097 (t 2,5) | **+0,124 (t 3,2)** | 14/17 | +0,281 (t 2,4) | puede seguir |
| Subasta de Londres, 6 minutos | −0,031 | **−0,004 (t −4,7)** | 7/17 | +0,006 (t 2,1) | depende de la agitación |

- **Reapertura:** no es un hallazgo de 2025-26. El bruto existía antes (+0,066, t 5,0) y lo tapaba el costo. Esperar el valor de 2008-24 a precio de hoy, no el de 2025-26, que es más del doble.
- **Subasta:** sólo gana en el tercio de días más agitados (+0,004). En oro tranquilo pierde aun al precio de hoy: de 2022 a 2024 los tres años dan negativo.

## Cuánto dura la agitación
La subasta necesita un rango medio de 75 USD con MGC (1,8 % del precio) o de 58 con GC (1,4 %). Antes de 2025 hubo 1,8 % o más en el 21 % de las sesiones.

| Si hoy está arriba, sigue arriba a | 1 mes | 3 meses | 6 meses | 12 meses | 24 meses |
|---|---|---|---|---|---|
| 75 USD (MGC) | 62 % | 51 % | 43 % | 25 % | 19 % |
| 58 USD (GC) | 77 % | 65 % | 59 % | 59 % | 46 % |

A 24 meses la agitación de hoy no dice nada (correlación −0,02). Coincide con el World Gold Council: un sobresalto de volatilidad pierde la mitad en [1,6 meses](https://www.gold.org/goldhub/gold-focus/2026/04/you-asked-we-answered-has-golds-performance-structurally-changed), y la de principios de 2026 estaba en el 5 % más alto desde 1971. Los [quiebres de volatilidad de 1975 a 2025](https://doi.org/10.1145/3813822.3813883) muestran períodos agitados de 2 a 3 años y calmos de más de 10.

El precio tampoco está asegurado: cinco años después de los máximos de 1980 y 2011 el oro había caído [55 % y 28 %](https://www.tandfonline.com/doi/full/10.1080/0015198X.2020.1817698).

## ¿Depende la reapertura del régimen?
| Sin 2025-26, bruto | Bajo | Medio | Alto |
|---|---|---|---|
| Base por rango relativo | +0,068 | +0,025 | +0,095 |
| V1 por rango relativo | +0,169 | +0,092 | +0,201 |
| Base por tendencia de 120 sesiones | +0,054 | +0,086 | +0,079 |
| V1 por tendencia | +0,118 | +0,160 | +0,217 |

Los 12 casilleros son positivos y no hay un orden claro. **No conviene filtrar por régimen.** La V1 rinde algo más en tendencia alcista, sin prueba suficiente (58 noches).

## Controles de la reapertura (2008-24, a precio de hoy)
| | 1 min | 5 min tarde | 15 min tarde | Sin 10 mejores | Costo doble |
|---|---|---|---|---|---|
| Base | +0,048 | +0,040 | +0,029 | +0,034 | +0,030 (t 2,3) |
| V1 | +0,124 | +0,115 | +0,104 | +0,066 | +0,108 (t 2,8) |

Por metal, V1: oro +0,165 (t 2,9), plata +0,170 (t 3,6), cobre +0,071 (t 0,7).

## En contra
- La V1 se eligió entre 167 variantes con estos mismos años; su t está inflado. La base también nació acá, aunque pasó en platino y paladio.
- «A precio de hoy» supone que la ganancia en ATR no cambia con el precio y que el spread en ticks es el de 2025-26.
- 2024 fue malo para la base (−0,056) y bueno para la V1 con muy pocas noches.
- Son días DESC: faltan meses en cada año, así que las duraciones son aproximadas.

## Regla práctica
- **Regla que gana por precio y ya tenía bruto antes:** candidata, y se planea con el promedio viejo a precio de hoy.
- **Regla que gana sólo con agitación:** se enciende y se apaga con el rango en dólares conocido la víspera. Nunca se proyecta el resultado de 2026.
- **Regla sin bruto antes de 2025:** no se opera.

## Qué sigue
Papel con la reapertura en MGC, anotando base y V1. Apagarla si el rango medio en dólares cae tanto que el costo supera un tercio del bruto esperado.
