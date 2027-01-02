# Más operaciones intradía: qué hace ganar a las rupturas y una regla nueva

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir; nada confirmado).

**Conclusión: la ruptura de la mañana sólo paga en NQ y, más débil, en ES; sólo desde 2020; y casi toda la ganancia está en los días con contexto a favor.** Sale una pista nueva, `RUPTURA_PREVIA`. No le gana a `ORB_NQ`: sirve de complemento.

## La regla
- Rango de 09:00 a 09:15. Cada 15 minutos, desde las 09:30, si el cierre está fuera del rango se entra a favor (primera entrada 09:31).
- Sólo con dos de tres contextos: ayer de ida y vuelta, VIX sin salto, noche a favor (`CONTEXTO_RUPTURA`).
- Stop 0,15 del rango medio de 20 sesiones. Sale con dos cierres de 15 minutos del otro lado del VWAP, o 15:55.

| Desde 2020, micro | Ops/mes | Bruto R | Costo R | Neto R | t |
|---|---:|---:|---:|---:|---:|
| NQ, rango 09:00 (**la regla**) | 11,3 | 0,432 | 0,046 | 0,386 | 3,0 |
| ES, la misma | 10,9 | 0,271 | 0,124 | 0,147 | 1,2 |
| NQ, rango 09:30 | 10,6 | 0,340 | 0,046 | 0,294 | 2,7 |
| ES, rango 09:30 | 10,6 | 0,370 | 0,121 | 0,249 | 2,3 |

NQ con 09:00 más ES con 09:30 juntan unas 22 operaciones por mes; se parecen 0,38.

## A favor
- Gana los siete años desde 2020 (0,06 a 0,86 R).
- Meseta: en NQ desde 2020 las 30 variantes ganan netas.
- Azar entre las 60 filas de esta tanda (signo sorteado por día): p 0,024 para la regla y 0,006 para la mejor. No descuenta lo mirado antes.
- El contexto separa: en 14 rupturas de NQ y ES, los días con contexto ganan más en las 14. Contra el contexto corrido de fecha, p 0,055 desde 2020 y menos de 0,01 antes.
- No es sólo la dirección de la noche: entrar 09:30 a favor de ella con contexto, sin ruptura, da 0,031 ATR en NQ (t 1,1) y nada en ES, YM y RTY.
- Con 5 puntos más de deslizamiento por operación, una versión casi igual baja de 0,064 a 0,046 ATR (t 2,4).

## En contra
- **Entre 2011 y 2019 pierde (−0,18 R).** El bruto era 0,08 y no pagaba el costo.
- El stop corto se eligió mirando. Sin stop, el neto es 0,054 ATR. Gana pocas veces.
- Elegir en unos años y medir en otros: lo elegido en pares baja de t 3,1 a 0,4; al revés sube de 1,9 a 2,7. Inestable.
- Entrar un minuto más tarde baja el neto de 0,386 a 0,256 R: depende de ejecutar rápido.
- 2026 quedó casi en cero (0,06).
- El contexto se había elegido con `ORB_NQ` en estos mismos años: no es evidencia independiente. Correlación diaria con `ORB_NQ`: 0,40.

## En cuentas (Lucid Flex 50K, 500 USD por cuenta, a la mitad de la ventaja medida)
| | Neto medio 12 meses | Mediana | Pierde |
|---|---:|---:|---:|
| `RUPTURA_PREVIA`, 1 micro | 449 | −195 | 0,56 |
| `ORB_NQ`, 1 micro | 828 | 258 | 0,39 |
| T+R+Z | 1.595 | 471 | 0,43 |
| T+R+Z y esta en la misma cuenta | 1.192 | −463 | 0,59 |
| Dos cuentas T+R+Z | 3.189 | 943 | 0,42 |
| Una cuenta T+R+Z y otra con esta, 2 micros | 2.420 | 1.364 | 0,35 |

Agregar operaciones a la misma cuenta la empeora. En una cuenta aparte baja la chance de perder, aunque gana menos en promedio que repetir T+R+Z.
Sólo días con contexto disponible (770). Con esa cuenta la frecuencia da 9,4 por mes; con días que además tienen ATR, 11,3.

## Lo que no sirvió
| Idea | Celdas | Resultado |
|---|---:|---|
| Ruptura en 14 mercados, 20 horas del día, tres largos de rango | 839 | sólo NQ y ES cubren el costo de forma pareja; ninguna otra clase |
| Lo mismo al revés | las mismas | lo que se devuelve no paga el costo |
| Un mercado anticipa a otro, cada media hora | 58.014 | ruido: lo que sale en años pares no se repite en impares (correlación 0,015) |
| Precio lejos de su media, a favor, 14 mercados | 2.800 | gana en NQ y ES desde 2020; con contexto también, pero no mejora a la ruptura |
| YM y RTY con la misma regla | 26 | bruto positivo; t neto máximo 2,0 en RTY |
| Más entradas por día | 36 | en NQ con el rango de 09:00 suben la frecuencia de 12 a 20 por mes y bajan la ganancia de cada una |
| Días sin contexto | 12 | cero: por eso llegar a 20 operaciones por mes con una sola regla diluye |

En total, unas 62.000 celdas, casi todas de la búsqueda entre mercados.

## Sigue
1. Papel de `RUPTURA_PREVIA` junto a `ORB_NQ`, para medir el deslizamiento de la apertura. Sin eso no conviene gastar REP.
2. No buscar más rupturas de sólo precio en otras clases ni pares de mercados que se anticipen.
