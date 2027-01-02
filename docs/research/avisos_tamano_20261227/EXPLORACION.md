# Tamaño según cuántas reglas nocturnas avisan, para capital propio

Estado: EXPLORACION (sólo DESC desde 2011; nada confirmado, no se leyó REP ni HOLDOUT). Se miraron 6 formas de tamaño y 4 de operar, en 4 mercados.

**Corrección (2026-12-27): no se repitió.** Leído una vez en REP y HOLDOUT, un aviso solo gana +0,043 ATR y dos o más +0,037. No saltear noches ni agrandar por coincidencia. Ver `avisos_nocturnos_rep_holdout_20261227/RESULTADO.md`. Lo que sigue vale sólo como descripción de DESC.

Frecuencia: 12,7 noches y 18,9 operaciones por mes operando todas; 4,4 noches y 10,6 operaciones con dos avisos o más (ES).

Lectura en dos preguntas: **¿gana neto?** Sí en DESC, las dos formas. **¿De dónde sale?** De las noches con dos avisos o más. Cuando avisa una sola regla, el conjunto no gana nada.

## Resultado
Cada regla con su entrada, salida y stop de catálogo, un contrato chico por regla, a precios de hoy:

| MES | Operaciones por mes | Neto por operación (ATR) | Sharpe | USD por año | Peor noche | Peor caída |
|---|---:|---:|---:|---:|---:|---:|
| Todas (la forma de hoy) | 18,9 | +0,090 | 1,25 | 12.258 | −5.046 | 11.458 |
| **Sólo con dos avisos o más** | **10,6** | **+0,162** | **1,36** | **13.253** | −5.046 | 9.401 |
| Sólo cuando avisa una | 8,3 | −0,002 | −0,03 | −995 | −2.585 | 15.053 |

- **Se repite en los otros tres índices.** Cuando avisa una sola: NQ +0,022, YM +0,007 y RTY +0,007 ATR por operación. Con dos o más: +0,188, +0,134 y +0,092.
- **No gana más a igual riesgo.** La probabilidad de superar a la forma de hoy es 80 % en ES, 42 % en NQ, 64 % en YM y 54 % en RTY. La vara escrita antes era 95 %: **no se cumple**.
- **Sí gana lo mismo con casi la mitad de las operaciones** y un tercio de las noches. En capital propio eso es menos trabajo y menos noches expuestas.
- La peor noche es la misma: las peores caídas llegan justo cuando avisan varias.

## Más avisos, más ganancia
Todas compradas a las 18:30 y vendidas 15:55, ES (en ATR netos):

| Avisos | Noches | Neto | t | Desde 2018 |
|---|---:|---:|---:|---:|
| 0 | 820 | −0,030 | −1,3 | −0,022 |
| 1 | 853 | −0,012 | −0,5 | −0,015 |
| 2 | 329 | +0,073 | 1,7 | +0,101 |
| 3 o más | 138 | +0,341 | 4,5 | +0,194 |

- El orden se mantiene con VIX alto, y con VIX bajo el salto está en tres o más. No es sólo miedo alto.
- Repartir los mismos tamaños al azar entre las noches con aviso da menos en ES, NQ e YM (p 0,004 o menos). En RTY no se separa del todo (p 0,09).
- **Una sola posición si avisa cualquiera es la peor forma:** Sharpe 0,78 contra 1,26 en ES. Agrandar cuando coinciden sí importa; operar cada regla con su contrato ya lo hace.
- Sin una regla por vez, la forma «dos o más» queda entre 1,09 y 1,53 en ES. La que más aporta es PCR30.

## Por regla, sola o acompañada (ES)
| | Sola | Acompañada |
|---|---:|---:|
| PANICO | +0,170 (17) | +0,211 (134) |
| TESTIMONIO | +0,145 (15) | +0,220 (23) |
| PRIMA_QQQ | +0,037 (181) | +0,172 (250) |
| C2VZ | +0,024 (338) | +0,048 (136) |
| IBS_SESION | −0,016 (69) | +0,114 (113) |
| PCR30 | −0,059 (144) | +0,164 (249) |
| SKEW25 | −0,080 (88) | +0,194 (194) |
| PRE_FOMC | −0,145 (31) | +0,264 (32) |

Entre paréntesis, operaciones. PANICO ya exige varias razones por dentro, así que «sola» es relativo. Los grupos de menos de 35 no alcanzan para decidir regla por regla.

## Reparos
- Las ocho reglas se eligieron en estos mismos años, así que los niveles están inflados. La comparación entre sola y acompañada sufre menos, pero también se vio antes de escribir este plan, en ES.
- Los cuatro índices se mueven juntos: no son cuatro pruebas independientes.
- Tres de las reglas miran opciones y se parecen. Con «dos razones distintas o más» el Sharpe es igual (1,33), así que no es sólo la misma medida contada tres veces.
- Un contrato de MES por regla necesita aguantar 11.500 USD de caída **en los datos que las eligieron**; afuera hay que esperar más.

## Controles
- 2.140 días de ES rehechos desde el archivo crudo: no falta ninguno y la diferencia es sólo el costo. Sharpe igual, 1,264 y 1,383.
- La primera medición usaba salida común a las 15:55, que representa mal a PRE_FOMC (sale 13:55) y a C2VZ (sale 09:25). Con las salidas propias la conclusión es la misma.

## Qué sigue
Nada con esta idea: quedó refutada fuera de DESC. Cada regla se opera con su contrato, sin mirar cuántas avisan.
