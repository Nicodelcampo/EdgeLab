# ¿Tamaño fijo o variable en la ruptura del Nasdaq con contexto?

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta: tamaño fijo en ATR.** Es decir, contratos = riesgo en USD / (stop en ATR × ATR de 20 sesiones en USD). Eso ya es tamaño inverso a la volatilidad en dólares. Ninguna de las 8 reglas probadas encima mejora de forma que se repita. Operar siempre la misma cantidad de contratos salió peor desde 2020.

**Qué se midió:** la familia entera (56 variantes, mismo peso, 0 si no opera), neta de costo de MNQ, desde 2020: 718 sesiones, 429 con operación. El Sharpe no cambia con la escala, así que compara a igual riesgo; el neto por operación está a igual tamaño medio. Todo dato de tamaño se conoce antes de abrir (ATR de sesiones previas, VIX de la víspera).

| Tamaño (relativo a la base) | Mecanismo | Neto/op | t | Sharpe 2020-22 | Sharpe 2023+ | Dif. desde 2020 (IC 90 %) | p azar |
|---|---|---:|---:|---:|---:|---:|---:|
| **Base: fijo en ATR** | cada operación arriesga lo mismo | **+0,046** | **2,9** | 1,35 | 2,01 | | |
| Contratos fijos | no ajustar nada | +0,034 | 2,2 | 0,86 | 1,67 | −0,40 (−0,77 a −0,06) | 0,93 |
| Nominal fijo | ídem, sin el nivel de precio | +0,033 | 2,1 | 0,86 | 1,76 | −0,47 (−0,94 a −0,05) | 0,90 |
| Menos si la vol. es alta (1/vol, sobre la base) | con volatilidad alta, menos ventaja por riesgo | +0,056 | 3,0 | 1,39 | 2,07 | +0,06 (−0,20 a +0,34) | 0,14 |
| VIX en vez de ATR | el VIX reacciona antes | +0,039 | 2,5 | 1,06 | 1,86 | −0,23 (−0,40 a −0,05) | 0,95 |
| ATR de 5 en vez de 20 | volatilidad más fresca | +0,045 | 2,9 | 1,33 | 2,03 | −0,02 (−0,17 a +0,14) | 0,40 |
| 1,5 con vol. propia alta, 0,5 el resto | más recorrido contra el costo | +0,045 | 2,6 | 1,07 | 1,94 | −0,21 (−0,68 a +0,17) | 0,47 |
| Mitad con VIX > 22 | cuidarse del miedo | +0,045 | 2,6 | 0,92 | 1,96 | −0,17 (−0,39 a +0,06) | 0,78 |
| 1,5 con VIX > 22, 0,5 el resto | el miedo da recorrido | +0,049 | 2,9 | 1,67 | 1,89 | −0,03 (−0,45 a +0,38) | 0,17 |

«p azar»: veces que los mismos tamaños, permutados en bloques de 20 sesiones, mejoran igual o más (2.000 sorteos). Corregido por haber mirado 8 reglas: 0,57.

## Elegir en una mitad y leer en la otra
- **Elige 2020-22, lee 2023+:** gana «más con VIX > 22» (+0,31 de Sharpe) y afuera **resta 0,12**.
- **Elige 2023+, lee 2020-22:** gana «menos si la volatilidad es alta» (+0,06) y afuera da +0,03, nada.
- **Ruptura sin contexto (716 días):** las dos elecciones restan afuera (−0,21 y −0,11).

## Por qué
El resultado ya está medido en ATR y su magnitud no crece con el VIX ni con el rango propio (correlación −0,06 y −0,12). No queda volatilidad por corregir, y variar el tamaño sólo concentra la ganancia en menos días.

## Contratos enteros (desde 2023)
1 MNQ arriesga unos 86, 144, 230 y 345 USD con stop de 0,15, 0,25, 0,40 y 0,60 ATR (mediana). Redondear casi no cuesta: Sharpe 1,97 a 2,13 contra 2,01 exacto, con 200 a 1.600 USD por operación. Con 200 USD, el 14 % de las operaciones queda en 0 contratos. El 2,13 es ruido, no una mejora.

## En contra
- **Poca potencia:** con 718 sesiones no se distingue una mejora de Sharpe menor a unos 0,3. Se descarta un efecto grande, no uno chico. «Menos si la vol. es alta» es la única que suma en las dos mitades, pero casi nada, y en la ruptura sin contexto resta (−0,12).
- **Antes de 2020 variar sí ayudaba** (más con volatilidad propia alta: +0,82, p < 0,001; contratos fijos: +0,48), pero la regla perdía neto (−0,015): buena parte es que el costo pesaba más con poca volatilidad. En bruto quedaba +0,35. Desde 2020 no se repite.
- **La base depende de pocos días:** sin los 10 mejores, su Sharpe baja de 1,73 a 0,86; en 2020-22 queda negativo.
- 2020-2026 ya se había mirado al elegir la familia.

**Cuántas variantes:** 8 reglas, en 2 familias, más 4 riesgos en USD con redondeo. Coincide con lo ya medido: `F-ORB-CONTEXTO-GESTION-NO-MEJORA`, `F-VOL-RUGOSA-PRONOSTICO`, `F-VENTAJA-EN-PUNTOS-NO-ESCALA`.

**Sigue:** nada más de tamaño en esta regla. Usar riesgo fijo en USD con ATR de 20 y redondear al MNQ más cercano.

**Línea de factor propuesta:** `F-RUPTURA-NQ-TAMANO-FIJO-ATR` · NO_REPETIR · «Tamaño según VIX, volatilidad propia o ATR corto sobre la ruptura de NQ con contexto: 8 reglas, mejor diferencia de Sharpe desde 2020 +0,06 (p corregido 0,57); elegida en una mitad, afuera −0,12 y +0,03. Contratos fijos −0,40.»

Reproducir: `PYTHONPATH=. python docs/research/tamano_regimen_20261226/tamano.py <nq.pkl>` (el pkl sale de `miedo_y_meseta_20261225/nq.py`).
