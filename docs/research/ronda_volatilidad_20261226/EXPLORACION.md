# Ronda de 14 búsquedas en paralelo

Estado: EXPLORACION, sólo DESC. Nada confirmado.

> **Actualizado el mismo día:** la pista de volumen extremo no se confirmó en DAX, FTSE y Nikkei (`volumen_extremo_externo_20261226`).

**Respuesta:** queda una sola pista nueva, ir contra ayer cuando hubo volumen extremo en índices, con pocos casos. Lo demás no aportó. La ruptura del Nasdaq con contexto sigue siendo lo mejor y su versión simple no se deja mejorar. El complemento más útil es `REVERSION_DE_DIA` sola. La pista de petróleo y gas pierde prioridad.

| Pregunta | Respuesta | Nota |
|---|---|---|
| ¿Petróleo y gas al revés de ayer aguanta? | El cálculo sí, el tamaño no: esperable cerca de +0,01, no +0,05 | `energia_auditoria_20261226` |
| ¿Se repite en Brent y gasolina? | Gasolina pierde (−0,031); Brent copia al petróleo (0,95) | `energia_externa_20261226` |
| ¿Operar tras los inventarios? | No: −0,03 a −0,04 | `energia_inventarios_20261226` |
| ¿La volatilidad alta rescata otras señales? | No: abarata el costo, no crea ventaja | `volpropia_biblioteca_20261226` |
| ¿Metales? | No, 616 reglas | `metales_volatilidad_20261226` |
| ¿Un mercado anticipa a otro? | No, 358 casillas | `cruces_mercados_20261226` |
| ¿Juntar las reversiones de índices? | No: una sola explica casi todo | `canasta_reversion_20261226` |
| ¿Cambiar el tamaño según el régimen? | No: riesgo fijo por ATR | `tamano_regimen_20261226` |
| ¿Más entradas en la ruptura del Nasdaq? | No suman | `ruptura_segunda_20261226` |
| ¿Qué cuenta encaja mejor? | Lucid Flex 50K a 1 micro, sin comprar todavía | `props_encaje_20261226` |
| ¿Algo publicado listo para usar? | No; seis ideas para ficha | `literatura_volatilidad_20261226` |
| ¿Bonos y divisas siguen a ayer? | No, y tampoco en pares que no participaron | `bonos_divisas_20261226` |
| ¿El promedio tapaba ideas descartadas? | En 8 de 9, no. La novena es la de volumen extremo | `descartes_por_regimen_20261226` |
| ¿Hay datos de gasolina y gasoil? | No gratis en la web; probar NinjaTrader 8 desde la PC | `fuentes_energia_20261226` |

## Contra ayer con volumen extremo (rehecha en `volumen_control.py`)
Si ayer un índice se movió más de 0,3 ATR con más de 1,6 veces su volumen medio, y su volatilidad está alta, hoy se opera al revés de 09:31 a 15:55.

| Mercado | Días | Neto por día | t | Antes / desde 2020 | Sin 10 mejores |
|---|---:|---:|---:|---:|---:|
| ES, NQ, YM y RTY | 89 | +0,238 | 2,9 | +0,145 / +0,388 | +0,065 |
| Igual, sin volumen extremo | 554 | +0,021 | 0,9 | +0,011 / +0,035 | −0,010 |
| Igual, volatilidad baja | 137 | +0,090 | 1,6 | +0,082 / +0,113 | −0,010 |
| **EMD, que no la eligió** | 47 | +0,101 | 0,9 | −0,105 / +0,335 | −0,162 |

- El volumen es lo que separa. El filtro de volatilidad es dudoso: en NQ rinde más con volatilidad baja (+0,243).
- En contra: menos de 1 día por mes; 2025 aporta 8,9 de las 21,2 unidades ganadas; es la mejor de 9 ideas reabiertas y se eligió índices entre 5 grupos; más de la mitad coincide con reversiones que ya tenemos. EMD acompaña el signo, no lo confirma.
- La versión del agente usa el volumen de toda la sesión (+0,269, 76 días); ésta, el de 09:31 a 15:55. Dan lo mismo.

**Prueba propia, RSI de 5 días sobre la ruptura (`rsi.py`, 4 largos):** paga +0,072 con RSI bajo y +0,017 con RSI alto, pero la correlación es −0,07 y en 2020-22 no separa nada. No se usa como filtro.

**Corrige a `miedo_busqueda_20261226`:** que con volatilidad alta más celdas paguen se debe casi todo a que el costo pesa menos.
