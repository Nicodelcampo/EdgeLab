# Filtro de gamma: vale la pena, y cómo aplicarlo

> **Leído después en REP y HOLDOUT: en contra.** En ORB_NQ y RUPTURA_PREVIA los días que el filtro saca rindieron más (0,247 R) que los que deja (0,191 R). Lo de abajo vale sólo como descripción de DESC; el filtro no se usa. Ver [`rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md`](../rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md).

Estado: EXPLORACION, sólo DESC. No se aplicó todavía a ninguna estrategia: esto define si conviene y el método.
Frecuencia: sacando el tercio malo queda cerca de dos tercios de las operaciones de cada estrategia.
Lectura en dos preguntas: ¿gana neto? No es una estrategia, es un filtro: en el tercio malo las que siguen el movimiento tienen bruto cero y pierden el costo. ¿De dónde sale? De si el índice viene débil o fuerte: débil, el día sigue; fuerte, va y vuelve.

**En una línea:** el filtro vale la pena para las estrategias de índices que siguen el movimiento, pero **la mayor parte se consigue sin opciones, con el precio contra su media de 20 días**. La gamma agrega poco encima.

## 1. ¿El filtro estaba bien?
Se comparó cada versión por cuánto anticipa si el día sigue o revierte en ES, NQ, YM y RTY, sin mirar la ganancia de ninguna estrategia (3.475 días, 2011–2025). Más negativo es mejor.

| Medida, al cierre de la víspera | Correlación | Quitando todo lo simple |
|---|---|---|
| Gamma de SPY, todos los vencimientos | −0,105 | −0,040 (p 0,05) |
| La misma con la gamma del proveedor | −0,110 | −0,053 (p 0,02) |
| **Precio contra su media de 20 días** | **−0,104** | quitando gamma: −0,041 (p 0,04) |
| Las dos promediadas | −0,110 | – |
| Gamma de QQQ | −0,087 | −0,027 (p 0,10) |
| Sólo el signo, como en el reel (SPY / QQQ) | −0,074 / −0,080 | −0,008 / −0,034 (no) |
| GEX público | −0,080 | −0,007 (no) |
| VIX | −0,061 | – |
| Sólo vencimientos de una semana (SPY) | −0,084 | −0,015 (no) |
| Pesada por volumen (SPY) | −0,041 | no |

- **Estaba bien, pero no era la mejor versión.** Conviene SPY antes que QQQ, aun para NQ; todos los vencimientos; y el puesto dentro del último año en vez del signo.
- Los contratos cortos y el volumen empeoran la medida. Mi recálculo y la gamma del proveedor coinciden (0,94 en SPY, 0,99 en QQQ).
- **El precio contra su media de 20 días hace casi lo mismo y es gratis.** Se parecen mucho (0,73). Cada uno agrega algo chico sobre el otro.

## 2. ¿Cuánto importa?
Memoria de estrategias de índices. El tipo se mide en unos años y la mejora en los otros. Bruto medio por día en desvíos; el costo típico de 09:30 a 15:55 es 0,034.

| Estrategias que siguen mucho el movimiento | Todos los días | Tercio bueno | Medio | Tercio malo | Bruto sobre el costo |
|---|---|---|---|---|---|
| **Con el precio** | 0,060 | **0,145** | 0,047 | **−0,034** | 70 % → **94 %** |
| Con gamma de SPY | 0,060 | 0,130 | 0,051 | 0,002 | 70 % → 91 % |
| Con GEX público | 0,060 | 0,143 | 0,074 | −0,006 | 70 % → 91 % |
| Azar, mismo tamaño | – | – | – | – | 60 a 63 % |

- **Una de cada cuatro no pagaba el costo y pasa a pagarlo** en el tercio bueno (25 % con el precio, 23 % con gamma; al azar, 10 %).
- Sacar sólo el tercio malo lleva la media de 0,060 a 0,096 conservando dos tercios de los días.
- **Las que revierten no mejoran:** no se les aplica. En ese grupo hay sólo 12 casos, así que no es una prueba fuerte en contra.
- Con el mismo peso por familia y no por variante: gamma mejora 15 de 15 familias y el precio 13 de 15 (p 0,016, el mínimo posible con 60 corridas).

### La prueba limpia: 2006 a octubre de 2011
Esos años no se usaron para elegir la medida. Con el precio contra su media de 20:
- **Mejoran 8 de 8 familias:** tercio bueno 0,116, malo −0,089 (p 0,016).
- La anticipación del día tiene el mismo signo en los tres índices, pero más floja (−0,041, p 0,11).
- La media no es una aguja: 10, 20, 30 y 50 días dan lo mismo en los dos períodos.

## 3. Decisión: sí, con esta forma
**Regla:** una estrategia de índices que sigue el movimiento no opera cuando el precio está en el tercio más alto de su año contra la media de 20. Si aun así su tercio medio no paga el costo, opera sólo en el tercio bajo.

**Infraestructura, chica porque el motor de fichas ya acepta cualquier señal como `filtro`:**
1. Una señal nueva en `edgelab/sdk/senales.py`, `INDICE_DEBIL`, con dos fuentes: `precio` (de fábrica: existe desde 2006, sirve en cada mercado y en vivo) y `gamma` (segunda opinión). Con su prueba de no mirar el futuro.
2. Una serie diaria de gamma de SPY en `config/series/`. La historia llega a dic-2025; en adelante sale de la cadena gratis de CBOE, que ya baja `tools/gex/gex_levels.py`. El hueco en el medio no se recupera.
3. Un comando que pase el filtro por todo de una vez: las 429 fichas de índices ya medidas, las armadas y las operaciones guardadas.
4. Sacar de la memoria las 19 filas agrupadas por cómo terminó la operación.

**Cómo se juzga, para no engañarse:**
- El tipo (sigue o revierte) se mide en una mitad de los años y la mejora en la otra. Sin elegir por ganancia.
- Se cuenta por familia, no por variante, y contra el mismo filtro corrido en el tiempo.
- **Las que no pagaban:** pasan si el neto queda arriba de cero en la otra mitad y le ganan al azar.
- **Las ganadoras (ORB_NQ, RUPTURA_PREVIA y las que sigan el movimiento):** se mide neto por operación, R por mes y peor caída, con y sin filtro. Si pierden más R por mes de lo que mejoran la caída, quedan sin filtro o con medio tamaño. En la vuelta anterior el filtro de gamma cortó la caída a la mitad sin subir el Sharpe.
- **No se aplica a** IBS, pánico, noche arriba ni otras de comprar caídas, ni a metales, energía, bonos y divisas.
- Lo que pase se lee una sola vez en REP como familia, con autorización de Nico.

## Límites
- La memoria se armó con estrategias que ya habían interesado en DESC: el nivel (0,060) está inflado; lo que vale es la diferencia entre tercios.
- Son muchas variantes de pocas ideas: unas 15 familias independientes como mucho.
- Es bruto contra un costo típico, no el neto de cada una. Eso lo da el punto 3.
- Corrige lo dicho en `gamma_regimen_todas_20261226`: gamma le gana al VIX, pero no al precio contra su media.

Medidas comparadas: 35. Detalle: `DEFINICIONES.csv`. Rehacer: `definiciones.py`, `importancia.py`, `replica.py`.
