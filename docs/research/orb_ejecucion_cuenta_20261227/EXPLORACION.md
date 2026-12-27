# ORB_NQ con contexto: ejecución real y cuenta prop

Estado: EXPLORACION. Ejecución medida en días DESC con ticks. La cuenta usa días DESC y, como nivel de ventaja, medias ya publicadas de REP y HOLDOUT; no se leyó nada nuevo de esos bloques.
Frecuencia: 10 días operados por mes, unas 12,5 operaciones.
Lectura en dos preguntas: 1) ¿gana neto? Con la ejecución real pierde unos 0,008 R más por operación que lo que ya cobrábamos: no cambia el signo salvo en el nivel más bajo. 2) ¿De dónde sale la duda? Del tamaño de la ventaja desde 2025, no de la ejecución.

## Respuesta
1. **La ejecución no la mata.** Con medio segundo de demora, entrar y salir cuesta 10,6 ticks de MNQ (error 3,7), sin comisión. El costo canónico ya cobraba 4,1. Faltaban unos 6: 3 USD por micro y operación.
2. **En R es poco porque el stop es ancho:** unos 200 puntos. La ruptura con contexto pasa de 0,112 a 0,097 R brutos por operación en las 67 medidas con MNQ.
3. **Demorar cuesta, pero no de golpe.** Lo caro es el primer cuarto de segundo. Con 5 segundos el costo llega a unos 15 ticks (24 en los días con contexto).
4. **La cuenta depende de qué ventaja quede.** En Lucid Flex 50K con 1 micro deja +623 USD de media a 12 meses si rinde lo de 2025-2026, y cero si rinde lo de esos años fuera de DESC.

## Costo de entrar y salir contra el precio de la vela, en ticks, sin comisión
| Demora | NQ, 160 operaciones | MNQ, 138 operaciones | MNQ, sólo con contexto (67) |
|---|---:|---:|---:|
| ninguna | 2,3 | 3,2 | 5,2 |
| 0,25 s | 8,5 | 9,7 | 9,5 |
| 0,5 s | 10,2 | 10,6 (± 3,7) | 12,1 (± 4,5) |
| 1 s | 11,7 | 12,2 | 15,8 |
| 5 s | 15,4 | 14,7 | 23,6 |
| 60 s | 19,0 | 9,5 (± 9) | 20,8 (± 12) |

- El spread no es el problema: 1,8 ticks en MNQ al entrar. Lo que cuesta es que el precio sigue para el lado de la orden apenas cierra la vela.
- Pasa sobre todo entre 09:50 y 10:00. En 859 rupturas parecidas de NQ, entrar 0,5 s tarde cuesta 5,6 ticks hasta las 10:00 y entre 1,6 y 2,9 después. Son más casos y dan menos: el costo total podría estar más cerca de 8 que de 11.
- Hubo sólo 3 stops. El deslizamiento del stop queda casi sin medir.

## Una cuenta Lucid Flex 50K, 1 micro, 500 USD de reserva, 12 meses
Con 4 ticks de más por operación («medido»); con 8 entre paréntesis. 2.000 caminos.

| Ventaja supuesta, neto R por día | Media USD | Mediana USD | Termina perdiendo | Llega a cobrar |
|---|---:|---:|---:|---:|
| 0,160 (DESC) | 1.609 (1.483) | 866 | 19 % | 82 % |
| 0,137 (REP y HOLDOUT, todos los años) | 1.191 (1.091) | 468 | 26 % | 75 % |
| **0,092 (2025-2026, todos los bloques)** | **623 (542)** | **189** | **42 %** | **59 %** |
| 0,021 (2025-2026, fuera de DESC, 105 días) | −11 (−49) | −293 | 70 % | 31 % |
| cero | −111 (−145) | −390 | 77 % | 25 % |

- **Para planear, 0,092.** Es todo lo reciente. Tiene intervalo de 0,001 a 0,190, y la mitad de esos días son de DESC, donde se eligió la regla.
- **Un micro, no dos.** Con dos sube la media a 864, pero la mediana pasa a −488 y pierde el 60 % de las veces. Hoy un micro arriesga unos 440 USD por operación contra 2.000 de pérdida máxima.
- **50K es la única que cierra bien.** A 0,092: Flex 25K +301 (pierde 57 %), Tradeify Select Flex 50K +214 (68 %), MFFU 50K +189 (78 %), Flex 100K +59 (74 %), Topstep 50K −13 (85 %), Flex 150K −207 (93 %).
- El primer cobro, cuando llega, tarda unos 7 meses. Se gastan unos 330 USD en pruebas.

## Límites
- Los ticks van de agosto de 2025 a julio de 2026, 109 sesiones con operación (95 en MNQ). No dicen cómo era el costo antes.
- La demora es supuesta: falta conocer la de la plataforma y la cuenta reales.
- Las puntas se conocen cuando hay un negocio; no hay cola ni profundidad. Para 1 micro alcanza.
- Los días se sortean en bloques de cinco: no hay rachas malas de meses como las que se vieron desde 2025.
- Reglas y precios de las firmas: los leídos hasta el 25-dic-2026 (`canon_props_intradia_20261225`). Verificar antes de comprar.

## Cuánto se miró
Una regla fija, sin cambiarle nada. 9 demoras, 2 contratos, 7 planes, 3 tamaños, 2 bolsillos, 5 niveles de ventaja y 3 costos: 630 filas de cuenta.

## Verificación
- 28 operaciones rehechas con otro código desde los ticks, los 3 stops incluidos: ninguna distinta.
- El precio de vela coincide con el primer negocio del minuto en las 160 de NQ.
- El motor de cuentas da igual que `tools/lucid_plan._cartera` en 1.080 caminos de 1.080.
- Error corregido en el camino: la media se corría en R y el nivel «cero» daba −14 USD por día. Ahora se corre en dólares y da 0.
- El 16-mar-2026 la vela y los ticks son de contratos distintos; la regla no opera ese día y se sacó de la muestra ampliada.

## Repetirlo
`ticks_orb.py`, `ticks_orb.py parecidas`, `ticks_orb.py micro <carpeta>`, `ticks_orb.py resumen` y `cuenta.py`. Las tablas por operación salen de ticks privados y quedan en `data/ticks_crudos/`, fuera del repo.
