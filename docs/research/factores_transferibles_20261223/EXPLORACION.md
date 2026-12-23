# Factores transferibles entre estrategias, con tres iteraciones

Estado: EXPLORACION (sólo DESC A5; no confirma nada). Pedido e hipótesis de Nico, 2026-12-23, en [PROTOCOLO.md](PROTOCOLO.md).

## Cómo se hizo
- **Meses DESC partidos:** 83 de taller y 61 de examen, abierto una vez con todo congelado (`CONGELADO.txt`).
- **Donantes:** toda regla con bruto estable, pague o no el costo: módulos FundedSync, reglas vivas, las cien ideas, 24 propuestas a mano y 42 disparos automáticos con dos salidas (ORB de 5 a 120 min, retesteo, ruptura fallida, extensión, banda, VWAP, canales, extremos).
- **Generador:** 1,5 millones de operaciones con 33 factores anotados al entrar, en unos 25 segundos. Una posición no se solapa con otra de la misma regla.
- **Sugeridor:** de la tabla regla × factor aprende qué factor probar en qué regla, por la «firma» de la regla (cómo suelen estar sus entradas).
- **Tres iteraciones automáticas** en 137 canastas: V1 base; V2 con el factor sugerido (mitad buena); V3 con tres factores (mejor tercio). Mismo trato para dos controles: factores al azar y los mejores de la propia regla.
- Variantes miradas: unas 2.700, más 4 versiones del sugeridor.

## Resultado del examen (neto por operación, ATR)
| | Taller | Examen | Canastas netas positivas, examen |
|---|---|---|---|
| V1 base | −0,015 | −0,020 | 14 % |
| V3 al azar | −0,016 | −0,021 | 11 % |
| V3 sugerida por la matriz | +0,007 | −0,015 | 20 % |
| V3 con los mejores factores propios | +0,031 | −0,013 | 26 % |

## Las hipótesis
| | Veredicto | Por qué |
|---|---|---|
| H1 los factores se transfieren | **Sí, poco** | ordenando 25 reglas con factores de otras familias, el bruto pasa de 0,005 a 0,016 en meses no usados y mejora en el 76 %; no alcanza para el costo medio de 0,03 |
| H2 combinar factores da estrategias rentables | **No por ahora** | «Día con aire» (ayer ida y vuelta, VIX sin salto, noche a favor) pasó de +0,018 a −0,012; su inversa, de +0,026 a −0,053 |
| H3 más operaciones y filtro de malas | **A medias** | sumar disparos da operaciones, no ventaja; filtrar mejora más que el azar |
| H4 disparo más fino | **No** | retesteo del ORB, retroceso a la media y al VWAP no mejoran el neto del original |
| H5 iterar mejora la conclusión | **Sólo con examen aparte** | la mejora entre V1 y V3 se queda en 23 % (matriz) y 16 % (propios); al azar, cero |

## Indicadores contra las corridas anteriores
| Indicador | Esta corrida | Anteriores, misma división |
|---|---|---|
| I1 retención del t neto de lo elegido (t > 1 en el taller) | negativa (V3 matriz −0,36) | 0,61 (mediana, 290 estrategias) |
| I2 elegidas netas positivas en el examen | 32 % | 72 % |
| I3 mejora por iterar que se conserva | 23 % | sin dato |
| I4 contra iterar al azar | +0,005 contra −0,002 | sin dato |
| I6 Brier de mis pronósticos | 0,184 las canastas; 0,25 las diez versiones a mano | sin dato; decir siempre la media daba 0,125 |
| I7 positivas en las dos mitades, cada 100 | 14 matriz, 6 azar, 7 base | sin dato |

La ventaja de las anteriores es engañosa: se eligieron viendo los mismos meses del examen y muchas series están en bruto. El embudo histórico, con réplica honesta, daba 37 % de positivas; esta corrida, 32 %. **Iterar no elevó la calidad de lo elegido.** Lo que sí mejoró es saberlo: 3 de cada 4 «positivas» del taller eran falsas.

I5, errores de medición atrapados: evidencia contada por regla y no por mes (el más grave: t de 5 que eran 2), factor de ayer vacío, y desfase horario entre mercados de distinta apertura.

## Qué queda en pie
- **Módulo V de NQ sólo si ayer el precio cruzó muchas veces su media:** neto +0,035 contra −0,009 del resto, t 3,7 en todo DESC, 3,7 ops/mes, y por mes rinde más que sin filtro (0,131 contra 0,105). Es la imagen inversa de Z, que opera la vuelta cuando ayer no la tocó. Se vio en ambas mitades: es pista.
- **A20 con el mismo factor:** +0,042 contra −0,027, t 2,2.
- **ORB 15/60 en NQ con 2 de 3 contextos:** bruto 0,036 y 0,041 en las dos mitades, 10 ops/mes; neto +0,007 y +0,011, t 0,5 y 0,6. Es lo mejor de ORB. Sin contexto pierde (−0,031 y −0,010).
- **T no se filtra:** cada filtro sube la ganancia por operación y baja la del mes.
- **Metales y energía** con volumen alto, empuje, banda y rango chico ayer: bruto 0,043 en ambas mitades, contra 0,007 o menos con dos o menos condiciones. El costo es 0,038.

## El sugeridor, versión por versión
1. **Media, clase y firma:** en reglas de familias nunca vistas, el 5 % más fuerte suma +0,011 de bruto contra +0,0025 del placebo.
2. **33 factores en vez de 19:** no mejora (+0,008).
3. **Como estrategia, con voto entre disparos:** Sharpe 0,96 en NQ contra 0,84 del mejor placebo. No alcanza.
4. **Evidencia por mes y en los dos sentidos:** gana mezclar lo propio con la firma, +0,005 en ambos sentidos contra −0,003 del placebo. Descartar factores por su t mensual no ayuda.

Uso: `python -m edgelab matriz --sugerir "orb" --mercado NQ`. Ordena qué probar; no reemplaza la prueba.

## Investigación de ORB
Réplica pública en cinco índices, 2015–2026: ventaja bruta de cerca de 0,1 R contra dirección al azar y neto cero (mql5.com/en/blogs/post/776235). Un trabajo de 2026 informa Sharpe 1,14 para la banda de ruido en NQ con un micro, dentro de muestra (doi 10.2139/ssrn.7609644; leído sólo el resumen). Coincide con lo medido acá: el NQ es donde menos pesa el costo.

## Límites
- Las donantes ya se conocían con todo DESC; el examen no era virgen. Una primera prueba de H1 leyó su promedio antes de congelar.
- Tras el examen, lo que «queda en pie» se eligió mirando las dos mitades: hace falta dato nuevo.
- Costos de micros; en «ir contra», el freno original pasa a ser objetivo, algo favorable.

## Qué sigue
Seguir en papel V con el factor de ayer y ORB NQ con contexto, y retomar PÁNICO (`F-PANICO-CAIDA-MAS-MIEDO-SESION`), que quedó en pausa: decidir si se gasta REP, idealmente junto con otra regla distinta.
