# Con qué criterio elegir una idea, y su versión, antes de medirla

Estado: EXPLORACION
Frecuencia: no aplica (es un método; se midió sobre 423 fichas intradía ya medidas, 46 señales, DESC desde 2018)
Lectura en dos preguntas:
- Pregunta 1 (¿sirve?): sí, un solo criterio. El tercio de señales con menor costo contra lo que se mueve la posición ganó neto 0,128 desvíos por día contra 0,019 del resto (93 % en positivo contra 65 %).
- Pregunta 2 (¿de dónde sale?): sobre todo de pagar menos costo relativo; contra lo ganado bruto el orden es débil (0,20, p 0,09). Elige lo que deja margen, no lo que tiene ventaja.

Variantes miradas: 5 criterios entre ideas y 6 entre versiones en la primera ronda; 4 pruebas en la segunda, cada una en 5 cortes de años.

## Entre ideas (46 señales, orden contra lo ganado neto)
| Criterio | Todo | Pares | Impares | 2018-2021 | 2022+ |
|---|---:|---:|---:|---:|---:|
| Costo contra movimiento | 0,40 (p 0,003) | 0,24 (0,05) | 0,53 (0,000) | 0,40 (0,004) | 0,37 (0,007) |

- Bruto pedido por la cuenta y días por mes ordenan al revés (−0,25 y −0,36): dicen si la idea cabe, no si gana. Quedan como filtro.
- Conservación de la familia: 0,20 (p 0,11), no alcanza.
- Parecerse a una regla ya leída acierta (0,69) pero por construcción: se leyeron porque ganaban en estos años. Queda como aviso de repetida.

## Entre versiones de una misma idea (73 ideas) y entre mercados
| Se elige | Todo | Pares | Impares | 2018-2021 | 2022+ |
|---|---:|---:|---:|---:|---:|
| Menor costo contra movimiento | +0,015 (p 0,01) | +0,020 (0,02) | +0,009 (0,14) | +0,024 (0,000) | +0,012 (0,10) |
| Más horas | +0,021 (0,006) | +0,026 (0,01) | +0,012 (0,10) | +0,026 (0,003) | +0,023 (0,02) |
| Mercados más baratos | +0,018 (0,001) | +0,015 (0,008) | +0,027 (0,007) | +0,045 (0,000) | +0,005 (0,28) |

- El signo es el mismo en los cinco cortes; en el más flojo no es significativo. La ventaja es chica.
- La que más ganó en años pares no gana más en impares (+0,007, p 0,18): elegir por resultado no sirve.
- Lo aprendido de otras señales (+0,023 en todo) no aguanta entre mitades (−0,005). Sacar el stop: nada. Repartir entre todas las versiones: Sharpe −0,07.

## Qué quedó hecho
`python -m edgelab competir <lote>` (`edgelab/sdk/competencia.py`); `explorar` lo corre solo con tres ideas intradía o más. No calcula ninguna ganancia. Primera tanda real: `primera_competencia_20261230`.

## Límites
El criterio se eligió y se comprobó en las mismas 423 fichas, partidas por años: falta verlo en ideas nuevas. Sirve para ahorrar corridas y sesgos; la ventaja la tiene que traer el motivo.
