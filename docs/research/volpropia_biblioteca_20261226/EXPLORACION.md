# La biblioteca de señales partida por la volatilidad del propio mercado

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Respuesta:** la volatilidad propia alta ayuda, pero no convierte la biblioteca en rentable. Fuera de índices sólo dos señales pasan de perder a ganar en las dos mitades (años pares e impares), y ninguna es nueva: petróleo y gas al revés de ayer, y compra de bonos a fin de mes.

**Qué se miró:** 35 señales (4 de ellas también fuera de sus mercados, marcadas `*`), 14 futuros en 5 grupos, hasta 5 ventanas por señal más una de cierre para DIA_EXTREMO: 322 celdas, 267 con 20 días o más por mitad. Un resultado por día, promedio de los mercados del grupo. Unidad: ATR, rango medio de 20 sesiones. Costo de micro donde está medido.
**Alta:** percentil de ancho/precio mayor que 0,7. **Resto:** 0,7 o menos.

## Distribución entera (267 celdas, neto)
| Grupo | Celdas | Mediana alta | Mediana resto | Ganan en alta | Ganan en resto | De no pagar a pagar | Al revés | Sobreviven |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Índices | 128 | −0,004 | −0,022 | 47 % | 26 % | 40 | 13 | 2 |
| Metales | 41 | −0,009 | −0,032 | 22 % | 12 % | 7 | 3 | 0 |
| Energía | 31 | −0,016 | −0,020 | 26 % | 23 % | 6 | 5 | 1 |
| Tasas | 41 | −0,045 | −0,076 | 20 % | 5 % | 8 | 2 | 1 |
| Divisas | 26 | −0,020 | −0,022 | 15 % | 19 % | 3 | 4 | 0 |

La celda mediana pierde en todos los grupos, también con volatilidad alta.

**Por qué mejora: sobre todo porque el costo pesa menos.** Con volatilidad alta el rango es mayor y el mismo costo baja cerca de un tercio en ATR (NQ 0,038 → 0,023; CL 0,031 → 0,020; ZN 0,095 → 0,063). En la celda mediana el bruto casi no cambia:

| Mejora mediana, alta menos resto | Bruta | Neta |
|---|---:|---:|
| Todas | +0,002 | +0,019 |
| Índices | +0,009 | +0,026 |
| Metales | +0,003 | +0,019 |
| Energía | −0,004 | +0,006 |
| Tasas | +0,004 | +0,034 |
| Divisas | −0,007 | +0,004 |

El bruto mejora en 55 % de las celdas, casi una moneda al aire. Las cuatro de abajo son la excepción: ahí la mejora supera por mucho el ahorro de costo.

## Elegir en una mitad y leer en la otra
Se elige si en alta gana con t ≥ 1 y en el resto no gana. Control: 400 corridas con las mismas rachas de volatilidad puestas en otras fechas.

| | Real | Control (media) | p |
|---|---:|---:|---:|
| Elegidas en pares → neto en impares | 19 → +0,034 | 7,3 → +0,003 | 0,15 |
| Elegidas en impares → neto en pares | 29 → +0,008 | 8,0 → −0,014 | 0,19 |
| Sobreviven en ambas | 4 | 0,3 | 0,005 |
| Sobreviven fuera de índices | 2 | 0,2 | 0,03 |

Hay más supervivientes que por azar, pero elegir por la otra mitad deja poco y no se distingue del control.

## Las cuatro que sobreviven
| Señal, mercado y ventana | Días | Neto | t | Resto | Pares / impares | Sin 10 mejores | Costo doble |
|---|---:|---:|---:|---:|---:|---:|---:|
| AYER_AL_REVES, CL y NG, 12:00–15:55 | 365 | +0,048 | 2,6 | −0,042 | +0,047 / +0,048 | +0,018 | +0,027 |
| TESOROS_FIN_MES, ZN y ZB, 08:20–15:55 | 77 | +0,093 | 2,0 | −0,023 | +0,124 / +0,063 | −0,003 | +0,031 |
| IBS10*, EMD, 12:00–15:55 | 93 | +0,143 | 2,9 | −0,025 | +0,141 / +0,147 | +0,039 | +0,120 |
| CAIDA_FUERTE* (caída propia), EMD, 12:00–15:55 | 133 | +0,111 | 2,2 | −0,074 | +0,062 / +0,206 | +0,013 | +0,091 |

- **Energía:** es la pista ya conocida (`F-VOLATILIDAD-PROPIA-ORDENA-EL-MAPA` y `energia_reversion_20261226`), no una prueba independiente: salió de estos mismos datos. Dato útil: de 12:00 a 15:55 rinde casi lo mismo que de 09:31 a 15:55 (+0,048 contra +0,051), con mejor t (2,6 contra 2,0).
- **Bonos a fin de mes:** crece con el umbral (0,5: +0,060; 0,6: +0,064; 0,7: +0,093; 0,8: +0,107) y ganan ZN (+0,137) y ZB (+0,083). Comprar los demás días de volatilidad alta pierde −0,074. En contra: 77 días en rachas de fin de mes, todo sale de diez días, y de 12:00 a 15:55 pierde. El fin de mes intradía ya está en NO_REPETIR (`F-SUBASTAS-TESORO-INTRADIA-NO`: no aguanta el costo adverso).
- **EMD:** es la reversión de índices de siempre en otro mercado. Con IBS10 en ES, NQ, YM y RTY, misma ventana: +0,078 (t 2,0; 140 días) en alta, y −0,002 y −0,020 en los otros dos tramos. De 09:31 a 15:55: +0,110 (t 2,3) contra −0,012. Comprar los demás días de volatilidad alta pierde. EMD no tiene costo de micro medido: se usó el contrato entero.

REVERSION_DE_DIA en índices sigue siendo la mayor (+0,251, t 3,0, 70 días, 09:31–15:55), pero también gana en el resto (+0,112): no necesita este interruptor.

## Qué está en contra
- Con 267 celdas, una t de 2 a 3 es esperable en la mejor. Las ventanas se pisan: no son 267 pruebas distintas.
- El criterio (t ≥ 1, resto ≤ 0, 20 días) lo elegí yo antes de ver el resultado; no probé otros.
- Pares e impares se hicieron sobre DESC, que ya se usó para armar estas señales. No es dato limpio.
- El corrimiento de fechas conserva las rachas, pero no el abaratamiento del costo. Por eso los p de esta nota son optimistas.
- **No se pudieron medir:** COT, IV_NASDAQ, JAPON_COMPUESTO y VOL_SURFACE (faltan datos acá); IBS10_HOY, IBS_CIERRE, IBS_CON_MIEDO y NOCHE_ARRIBA (se conocen después de la última entrada); COMBINADA (pide parámetros); las señales sólo de 6J y NKD (no hay datos). CONTEXTO_RUPTURA se midió sólo como compra, no como ruptura.

## Qué sigue
1. No abrir familias nuevas fuera de índices con este interruptor: en metales y divisas no sobrevive nada.
2. En energía, sumar la entrada de las 12:00 como variante declarada de la pista que ya existe, no como pista aparte.
3. En índices, probar si volatilidad propia y VIX son el mismo interruptor para IBS10 antes de sumar otro.

## Línea de factor propuesta
`F-VOLPROPIA-NO-RESCATA-BIBLIOTECA` · PALANCA_DE_DISENO · Volatilidad propia alta mejora la mediana neta de la biblioteca +0,019 ATR, pero la bruta sólo +0,002: abarata el costo, no crea ventaja; fuera de índices sobreviven 2 de 139 celdas (CL/NG al revés de ayer, ZN/ZB fin de mes), ambas ya conocidas · DESC, 322 celdas.

Reproducir: `medir.py <tmp>`, `leer.py <tmp> tabla.csv 400`, `remate.py <tmp>`, `bruto.py <tmp> tabla.csv`. Tabla completa: `tabla.csv`.
