# El oro como refugio: motivos, factores y papers (2026-12-30)

Estado: PISTA VIVA una regla, ORO_REFUGIO_0301; las demás CERRADAS. Sólo DESC. Tres rondas en `IDEAS.md`, cada una subida antes de medir; la segunda y la tercera, después de ver la anterior.
Frecuencia: ORO_REFUGIO_0301, unas 10 operaciones por mes.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** Sólo la de las 03:01, y sólo desde 2020: +0,079 rangos por operación (t 3,0), 43 USD por micro. En todo el período, +0,030 (t 1,5). **Pregunta 2, ¿de dónde sale?** De lo que venían haciendo la plata, el cobre, las acciones, las monedas y el propio oro. Las noticias fundamentales lentas no aportan.

Se miraron 12 reglas intradía, 4 de varios días con 6 vecinas, y 44 variantes de la elegida.

## Primera ronda: las reglas de refugio escritas a mano no pagan
| Regla | Ops | Bruto | Neto | t neto |
|---|---|---|---|---|
| I1 S&P se derrumba y el oro sube | 607 | +0,008 | −0,030 | −1,9 |
| I2 noche siguiente a un derrumbe | 245 | +0,015 | −0,029 | −1,1 |
| I3 a I5 puntaje fundamental, Asia / Europa / Nueva York | 529 a 544 | −0,001 / −0,021 / −0,015 | −0,039 / −0,056 / −0,050 | −2,6 / −4,5 / −2,4 |
| I6 e I7 voto de cinco refugios, mañana y madrugada | 900 y 728 | +0,021 y +0,015 | −0,016 y −0,023 | −1,2 y −2,2 |
| I8 ORO_MADRUGADA acompañada por los demás refugios | 303 | +0,136 | +0,098 | 2,7 |
| I9 todos los factores juntos, 03:01 | 684 | +0,065 | +0,030 | 1,5 |
| I9 a las 08:16, 09:46 y 11:31 | 675 a 691 | +0,010 / +0,005 / −0,004 | −0,026 / −0,030 / −0,040 | −1,5 / −2,2 / −3,8 |

- **De varios días, ninguna.** Oro y bonos en alza (S1) y el puntaje (S2, S3) rinden menos o igual que estar siempre comprado. El modelo S4 tiene Sharpe 0,90 desde 2020 y −0,53 antes; correlación con p 0,08.
- **Ninguna pasó lo que se había fijado al principio.** I8 es una mejora de una regla que ya existe, con REP y HOLDOUT gastados: sus operaciones sin acompañamiento dan +0,044 bruto, casi el costo (p 0,04, sin descontar que se miraron doce).

## Segunda ronda: la de las 03:01 aguantó lo que se le pidió
Regla fija: 03:01 de Nueva York, pronóstico con unos 250 factores que aprende sólo de años anteriores, opera la mitad más fuerte de los días, sale 15:55, stop de 0,5 rangos.

| Qué se movió | Neto desde 2020 | Pedido | Cumple |
|---|---|---|---|
| Ocho horas vecinas, 00:31 a 06:01 | +0,033 a +0,061, promedio +0,047 | 6 de 8 | 8 de 8 |
| Salida 08:15 / 11:30 / 13:30 / 16:30 | −0,007 / +0,035 / +0,034 / +0,080 | 3 de 4 | 3 de 4 |
| Stop 0,3 / 0,75 / 1 / sin | +0,037 / +0,097 / +0,093 / +0,093 | 3 de 4 | 4 de 4 |
| Freno 3 / 30 / 100 | +0,058 / +0,073 / +0,070 | 3 de 3 | 3 de 3 |
| Azar, promedio de las ocho horas | bruto +0,080 | p 0,05 | p 0,005 |
| Plata / cobre, bruto con t | +0,036 (1,4) / +0,058 (2,3) | uno con 1,5 | sí, cobre |

- **Años:** 2016 a 2020 pierden; 2021 a 2026 ganan los seis. Pares +0,099, impares +0,055.
- **Ejecución:** 15 minutos tarde +0,071; con costo de una vez y media, +0,067. Sin sus diez mejores días, +0,040.
- **Al lado de lo que hay:** correlación 0,00 con ORB_NQ. Sharpe desde 2020: ORB_NQ de 1,95 a 2,48 y T+R+Z+ORB_NQ de 3,10 a 3,28.

## De qué vive
- Solos, desde 2020: plata y cobre +0,058, acciones y miedo +0,036, el propio oro +0,021, monedas +0,008, bonos +0,004, energía −0,037 y **los seis motivos fundamentales −0,042**.
- **Quitar cualquier grupo no la mata:** queda entre +0,040 y +0,095. No depende de un dato.
- **¿Por qué no antes de 2020?** En parte por falta de historia: aprendiendo de todos los demás años, 2009 a 2019 da correlación 0,099 (p 0,01) y bruto +0,071. Y con más días para aprender mejora: 0,096 con 800 y 0,145 con todos. Pero con 800 días ya gana desde 2020, así que también cambió la época. Aprender de otros años incluye el futuro: explica, no es un resultado operable.

## En contra
1. **+0,079 está inflado:** 03:01 es la mejor de las cuatro horas del plan y también de las nueve. Lo esperable es lo de las vecinas, +0,047.
2. **Desde 2020 se miró después.** En todo el período la t es 1,5 y no llega al 2 pedido al principio.
3. **Con memoria de sólo seis años cae a +0,022:** necesita mucha historia.
4. **Se parece a ORO_MADRUGADA** (correlación 0,63 en los 176 días en común). Los días en que ésa no opera da +0,043 (t 1,5).
5. **Potencia de una lectura:** REP y HOLDOUT juntos dan unas 370 operaciones desde 2020. Si vale +0,079, la posibilidad de verlo es cerca de 87 %; si vale +0,047, 50 %.
6. REP y HOLDOUT están salteados entre los años de DESC. El modelo tiene que aprender sólo de años de DESC anteriores al que predice, como acá.

## Papers
Se leyeron resúmenes y extractos, no los textos completos. Baur y Kuck: el oro reacciona en minutos al derrumbe; se ve, pero no cubre el costo (I1, I2). Vojtko y Dujava: oro y bonos no superan a comprar siempre en DESC. Duman y Balcilar: el riesgo geopolítico no sirve para elegir el momento, igual que acá. Wei: la sesión asiática no paga tampoco con motivo. El 6650958 del repo no se corrió: es simulado y de un año.

## Error propio encontrado: K78
`causa.p_causa` desempataba tamaños iguales por el orden de la tabla y daba cerca de 0,5 hubiera o no causa. Corregido con prueba. Se volvieron a correr las tablas de cinco tandas; ninguna conclusión cambia.

**Qué sigue:** pre-registrar ORO_REFUGIO_0301 y leer REP y HOLDOUT desde 2020 una vez, si Nico lo aprueba. No elegir otra hora, stop ni grupo de factores.
