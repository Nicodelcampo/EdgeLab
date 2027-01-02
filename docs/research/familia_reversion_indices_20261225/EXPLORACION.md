# Una sola regla con las compras de índices tras caída

Estado: EXPLORACION, sólo días DESC, 2026-12-25. REP y HOLDOUT sin abrir. Nada confirmado.

**Respuesta: juntar ordena, pero casi no agrega potencia, y no conviene nominarla.** La versión de sesión gana en DESC y en ETF de antes de 2006. Pero el 95 % de su ganancia sale de días que REP ya mostró con otras reglas (IBS o caída fuerte). En los días nuevos queda +0,023 ATR, t 0,4. La versión sólo de día no le gana a sus piezas.

## 1. Cuánto se pisan
Días con señal en al menos un índice. «Agrega» es lo que suma cada voto con los otros cinco descontados (sesión, ATR).

| Voto | Días | Días en que está solo | Neto | t | Agrega | t |
|---|---:|---:|---:|---:|---:|---:|
| IBS < 0,10 | 286 | 104 | +0,103 | 2,3 | +0,017 | 0,4 |
| PANICO | 172 | 32 | +0,188 | 2,9 | +0,148 | 2,0 |
| VIX sobre 1,2 | 100 | 9 | +0,155 | 1,8 | +0,009 | 0,1 |
| CIERRE (DEVUELVE, compras) | 259 | 93 | +0,164 | 3,3 | +0,145 | 2,7 |
| NOCHE arriba, día abajo | 166 | 90 | +0,097 | 1,5 | +0,107 | 1,7 |
| ID08 | 93 | 73 | +0,109 | 1,7 | +0,135 | 2,2 |

- **IBS y VIX no agregan nada** sobre el resto. El 85 % de los días de VIX ya son de PANICO.
- REVERSION-DE-DIA no se votó: es CIERRE más sobreventa.
- Neto según votos: 0 votos −0,053; 1, +0,061; 2, +0,110; 3, +0,096; 4 o más, +0,446 (sólo 96 operaciones).

## 2. La regla: 12 variantes, elegida en impares, probada en pares
Micros, costo fijo en puntos. Sharpe mensual; t por día. El azar cambia los días por otros del mismo año.

| | Elegida | Impares: neto, Sharpe | Pares: neto, t, Sharpe | p del mejor de 6 al azar (pares) | Todo: neto, t, Sharpe | Días/mes |
|---|---|---|---|---:|---|---:|
| **Sesión 18:05–15:55** | tamaño por votos, cada índice con los suyos | +0,139, 1,45 | **+0,111, 2,3, 1,25** | 0,0015 | +0,124, 3,4, 1,35 | 4,6 |
| **Día 09:31–15:55** | 2 votos o más, tamaño fijo | +0,124, 0,87 | +0,071, 1,1, 0,59 | 0,04 | +0,096, 2,0, 0,74 | 1,8 |

- Comprar siempre: −0,014 de sesión y −0,029 de día. Días al azar: −0,02 y −0,03.
- Las 6 formas de sesión ganan en las dos mitades. Los años pares sólo son limpios para la forma de juntar: las piezas ya se habían elegido con todo DESC.

**¿Agrega sobre la mejor pieza?** Diferencia de Sharpe en años pares, intervalo de 90 %:

| | Contra la mejor pieza de impares | Contra PANICO sola |
|---|---|---|
| Sesión | +0,55 (0,05 a 1,13), contra CIERRE | **−0,24** (−0,69 a 0,24); todo DESC, +0,11 (−0,25 a 0,46) |
| Día | +0,09 (−0,53 a 0,71), contra REVERSION; todo DESC, −0,11 | −0,28 (−0,66 a 0,09) |

De sesión cumple la vara escrita antes, pero no se distingue de PANICO sola: opera cuatro veces más días con menos ganancia en cada uno. De día, juntar no agrega.

## 3. Cuánto esperar
| Sesión, ATR netos | Neto | t | Sharpe | Sin 10 mejores días |
|---|---:|---:|---:|---:|
| Costo fijo en puntos | +0,124 | 3,4 | 1,35 | +0,062 |
| A precio y costo de hoy | +0,157 | 4,3 | 1,66 | +0,093 |
| Lo mismo sin 2025-26 | +0,151 | 4,3 | 1,63 | +0,091 |
| Lo mismo con el costo al doble | +0,146 | 4,0 | 1,55 | +0,083 |
| 2018-2021 / **2022-2026**, costo fijo | +0,214 / **+0,055** | 2,9 / **0,7** | 3,13 / 0,52 | +0,049 / −0,102 |

**Para planear: la mitad, +0,06 a +0,08 ATR, y desde 2022 ni eso está probado** (2022 y 2023 pierden). De día, la mitad es +0,05 a +0,06.
19 de 21 años a favor de sesión, 15 de 21 de día. Entrar 18:30 o 20:00 da lo mismo (+0,127 y +0,125); a las 09:30, +0,069. Sin cualquiera de los cuatro índices sigue entre +0,112 y +0,139.

## 4. Instrumento (sesión, costo de hoy)
| | Costo, ATR | Neto, ATR | Neto por contrato | Desvío | Peor operación |
|---|---:|---:|---:|---:|---:|
| NQ | 0,005 | +0,191 | 2.359 USD | 8.905 | −27.965 |
| **MNQ** | 0,006 | +0,190 | 235 USD | 890 | −2.797 |
| ES | 0,009 | +0,171 | 689 USD | 2.994 | −11.363 |
| MES | 0,012 | +0,168 | 68 USD | 299 | −1.137 |

El más barato es NQ; en micro, MNQ. **Para una cuenta de 50K sólo entra MES**: con 3 votos en MNQ, un día como el peor cuesta unos 8.400 USD. El spread de MNQ y MES a las 18:05 no está medido: usé el exceso del contrato grande.

## 5. Datos ajenos
| | Ops | Bruto | Azar | p | Neto (t) |
|---|---:|---:|---:|---:|---|
| Cierre a cierre, 5 ETF de EE. UU. 1993–2005 | 954 | +0,102 | +0,019 | 0,03 | +0,089 (1,9) |
| Cierre a cierre, 12 ETF de países 1996–2005 | 3.046 | +0,159 | +0,008 | 0,000 | +0,149 (5,3) |
| Cierre a cierre, 9 ETF de Europa y Asia 2006+ | 3.559 | +0,096 | −0,007 | 0,001 | +0,082 (1,9) |
| Sólo día (2 votos), 5 ETF de EE. UU. 1993–2005 | 197 | +0,034 | −0,029 | 0,21 | +0,020 (0,2) |
| Sólo día (2 votos), DAX, CAC, SMI, FTSE, Nikkei y ASX | 517 | +0,030 | −0,011 | 0,13 | +0,001 (0,0) |

- **De sesión el signo se repite; de día, no.**
- Es una versión recortada: en diario faltan CIERRE e ID08, y se entra al mismo cierre que da la señal. El costo es de 2 pb. En ETF de países viejos el último precio rebota entre compra y venta: ese t de 5,3 no es operable.
- Los de 2006+ caen en los mismos días que EE. UU.: no son evidencia aparte. Los ETF viejos ya se habían mirado con IBS, VIX y NOCHE, aunque no eligieron nada.

## 6. Potencia en REP (`python -m edgelab potencia`, 38 meses, alfa 0,10)
| | Efecto entero | Mitad | Un cuarto | Días y operaciones en REP |
|---|---:|---:|---:|---|
| Sesión, t por día 3,40 | 68 % | **34 %** | 20 % | unos 261 días, 680 ops |
| Sesión, t mensual 4,68 | 87 % | 47 % | 25 % | los mismos |
| Día, t por día 2,01 | 40 % | 22 % | 15 % | unos 99 días, 250 ops |
| Referencia: CIERRE sola 3,29 / PANICO sola 2,87 | 66 % / 58 % | 33 % / 29 % | | |

Uso la primera fila: la mensual supone que los días se siguen compensando dentro del mes. Los días de REP salen del calendario y de la frecuencia de DESC; no leí precios. **Seis reglas juntas dan casi la misma potencia que CIERRE sola**, porque son la misma apuesta.

## 7. Qué parte sería leer REP dos veces
REP ya se leyó para comprar estos cuatro índices de sesión con IBS y con caída fuerte del ES.

| Parte de la regla de sesión | Riesgo | Ganancia DESC | Neto | t |
|---|---:|---:|---:|---:|
| Índice con IBS < 0,10 | 47 % | 55 % | +0,144 | 2,7 |
| Índice con IBS < 0,20 | 61 % | 76 % | +0,157 | 3,2 |
| **IBS < 0,20 o caída fuerte del ES** | **72 %** | **95 %** | +0,165 | 3,5 |
| Día sin nada de eso: lo único nuevo | 25 % | 5 % | **+0,023** | **0,4** |

- Las filas se superponen. El 3 % de riesgo que falta es de días mezclados.
- Sacar el voto IBS no lo arregla: la regla rearmada da +0,142 (t 3,4), pero opera 561 de los mismos 665 días.
- Lo que REP ya dijo: IBS con entrada simple +0,082 R (p 0,16) y caída fuerte −0,057 R. Un «sí» repetiría en buena parte lo primero.
- La parte nueva tendría 14 % de potencia. En la versión de día, lo nuevo pierde (−0,030).

## 8. Regla congelada, para que Nico decida
**REVERSION_INDICES_SESION.** NQ, ES, YM y RTY, cada uno con sus votos.
1. Con la sesión cerrada, contar votos de 0 a 6: (a) IBS de 09:30 a 15:55 menor que 0,10; (b) 3 de 10 motivos de caída y 2 de 4 de miedo; (c) 2 motivos de caída y VIX sobre 1,2 veces su media de 10; (d) del promedio de 15:25–15:35 al de 15:45–15:55 cayó más de 0,14 ATR; (e) de 18:05 a 09:30 subió más de 0,3 ATR y de 09:30 a 15:55 cayó más de 0,3; (f) VIX9D/VIX volvió a menos de 1 tras superar 1,10 en los últimos 10 cierres, sesiones 1 a 3.
2. Comprar a las 18:05: riesgo igual a votos/3, con tope en 1. Con micros, 1 contrato por voto y hasta 3.
3. Vender a las 15:55. Sin stop, objetivo ni segunda entrada. No operar con cambio de contrato ni cierre anticipado.
4. ATR: media de 20 sesiones de 18:00 a 17:00. Los motivos exactos están en `regla.py` y en `devuelve_vs_panico_20261224/medir.py`.

**REVERSION_INDICES_DIA:** igual, con 2 votos o más, tamaño fijo, de 09:31 a 15:55.

**Mi recomendación: no nominar ninguna.** Seguir la de sesión en papel, anotando votos, y no sumar riesgo de IBS, PANICO, DEVUELVE e ID08 como apuestas separadas. Si Nico quiere confirmar, el dato limpio es lo que venga.

## Límites y cuentas
- Miradas: 12 variantes, 7 piezas en dos horarios, y unos 110 cortes de control. Las piezas salieron de cientos de variantes anteriores que ningún p de acá descuenta.
- Se pierde cerca de un tercio de los días DESC por no cruzar huecos (10 sesiones para el rango medio, y cambios de contrato). REVERSION queda en 358 operaciones y +0,191, contra 481 y +0,151 publicadas.
- La de sesión termina antes de las 16:40, pero está comprada toda la noche: hay que mirar si la cuenta lo permite. No corrí simulación de cuentas.

Reproducir: `regla.py`, `compuesta.py`, `remate.py`, `entradas.py`, `ajenos.py`. `SERIE_DIARIA.csv` tiene riesgo, bruto y neto por día de las dos versiones.
