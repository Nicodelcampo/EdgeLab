# ORB con contexto en canasta: ¿más mercados lo mejoran?

Estado: EXPLORACION (sólo DESC; REP y HOLDOUT sin abrir para esto). 110 filas miradas: 18 de índices, 28 de canasta y selección, 54 de otras clases, 8 mezclas y 2 costos extra del DAX.

**Conclusión: no. Agregar ES, YM, RTY o EMD baja el Sharpe en las 10 canastas medidas. NQ solo sigue siendo lo mejor.** La ruptura de BTC y ETH es la única pata que no estorba, pero su aporte no se distingue de cero.

La copia de la regla (`verifica.py`) da en NQ las mismas operaciones que `regla.py`. Son 805 y no las 817 publicadas porque acá se usó `data/m1nt8` y no `m1nt8_v2`. R = stop de 0,4 ATR. Neto con costo de mini.

## 1. La regla tal cual en cada índice, desde 2018
| | Ops/mes | Costo R | Bruto | Neto | Neto con micro | t por día | Sharpe | Años |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NQ | 13,4 | 0,019 | 0,150 | **0,131** | 0,126 | 4,6 | 2,67 | 9/9 |
| ES | 13,6 | 0,045 | 0,102 | 0,056 | 0,043 | 2,0 | 0,88 | 8/9 |
| YM | 13,7 | 0,032 | 0,060 | 0,028 | 0,012 | 1,0 | 0,44 | 6/9 |
| RTY | 13,1 | 0,032 | 0,049 | 0,017 | 0,007 | 0,6 | 0,27 | 5/9 |
| EMD | 12,9 | 0,042 | 0,031 | −0,011 | – | −0,4 | −0,20 | 4/9 |

- El contexto mejora el bruto en los cinco, y en 2008–2017 en los cuatro con datos (NQ, ES, YM, EMD). Todos pierden netos antes de 2018.
- El costo no es la causa principal: el **bruto** de NQ es entre 1,5 y 5 veces el de los otros.

## Canasta a igual riesgo
| | Sharpe | Diferencia con NQ | Correlación mensual con NQ |
|---|---:|---:|---:|
| NQ + ES | 1,93 | −0,75 | 0,81 |
| NQ + ES + YM + RTY | 1,33 | −1,36 | 0,61 |
| Triple peso a NQ más los otros tres | 2,00 | −0,68 | 0,83 |
| ES + YM + RTY sin NQ | 0,68 | −2,02 | 0,38 |

- Supera al contexto corrido de fecha (400 corridas, p < 0,003), con NQ y sin él: el contexto informa en todos. Pero no diversifica.
- Es la misma apuesta: el mismo día van para el mismo lado que NQ entre 71 y 87 % de las veces. Los resultados diarios de ES y NQ correlacionan 0,74.
- Los 298 días en que NQ no da señal y ES, YM o RTY sí, esos tres juntos pierden unas 0,14 R por día (t −1,8). No llenan huecos.
- Una pata suma sólo si su Sharpe dividido por el de NQ supera la correlación mensual entre ambos. ES 0,33 contra 0,47; YM 0,16 contra 0,19; RTY 0,10 contra 0,25: ninguna cumple. Encoger todos los Sharpe por igual no cambia eso.

## 2. Qué índice operar
| | Neto R | Sharpe |
|---|---:|---:|
| Primero en romper | 0,067 | 1,32 |
| Primera señal del grupo, operar el más fuerte | 0,053 | 1,04 |
| Igual, operar siempre NQ | 0,049 | 0,96 |
| Igual, índice al azar (500 sorteos) | – | 0,32 (p95 0,72) |
| Igual, operar el más débil | −0,008 | −0,17 |
| NQ sólo si es el más fuerte / si no lo es | 0,176 / 0,094 | 1,85 / 1,41 |
| NQ si nadie rompió antes / si ya rompió otro | 0,158 / 0,088 | 2,06 / 1,20 |

La fuerza ordena bien (fuerte sobre azar sobre débil), pero toda selección queda por debajo de NQ con su propia señal. Filtrar NQ por fuerza sube el R por operación y baja el Sharpe y la frecuencia.

## 3. Otras clases con reloj y contexto propios
Bruto y neto en R, todos los años. Contexto propio: ayer de ida y vuelta en su sesión, noche a favor y calma propia (GVZ en oro, rango de ayer sin salto en el resto).

| | Bruto | Costo | Neto | t neto |
|---|---:|---:|---:|---:|
| Crudo 09:00, 2 de 3 | 0,041 | 0,049 | −0,008 | −0,5 |
| Crudo 10:30, miércoles de inventarios | 0,043 | 0,048 | −0,005 | −0,2 |
| Crudo 10:30, otros días (control) | −0,009 | 0,049 | −0,058 | −5,7 |
| Crudo 10:30, miércoles y 2 de 3 | 0,074 | 0,049 | +0,024 | 0,6 |
| Oro 08:20, 2 de 3 | 0,026 | 0,073 | −0,047 | −2,9 |
| Oro 08:20, día de dato y 2 de 3 | 0,078 | 0,076 | +0,002 | 0,1 |
| ZN y ZB, 08:20 y 08:30, todo | 0,01 a 0,02 | 0,20 a 0,21 | −0,18 a −0,20 | < −14 |
| DAX 09:00 a 16:55, sin contexto, 2018+ | 0,056 | 0,018 | +0,038 | 2,0 |

- El informe de inventarios sí mueve el crudo: el miércoles gana en bruto y los otros días no, en las dos épocas. No paga el costo.
- Bonos: el costo es diez veces el bruto.
- **DAX, pista débil:** Sharpe 0,80, 8 de 9 años, 30 operaciones por mes, correlación 0,01 con NQ. Bruto 0,056 contra 0,021 de su placebo (mismo lado y minuto en días cercanos). Reparos: es CFD; el costo de 1,5 puntos no es canónico; con 2 pb el Sharpe baja a 0,39 y con 3 a 0; 2013–2017 pierde; el contexto lo empeora. El mejor t de las 54 filas es 2,1, con p corregido cercano a 0,6. Hay dos factores previos en contra en Europa con otras reglas.

## 4. Con la ruptura de BTC y ETH (sin tocar ninguna; 46 meses DESC desde 2020)
| | Sharpe |
|---|---:|
| ORB NQ solo | 2,32 |
| BTC + ETH solo | 1,13 |
| Juntos, igual volatilidad | 2,22 |
| Juntos, cripto a media volatilidad | 2,39 (p de la mejora 0,35) |

- Correlación mensual 0,21; en los 111 días en que operan ambos, 0,25. La peor caída baja de 1,66 a 1,16 desvíos mensuales. 7 de 7 años.
- Cripto cierra 17:00: no cumple «plano 16:40» y va en otra cuenta. La versión CME ya se había medido débil desde 2024.

## Mejor opción y pronóstico
**NQ solo.** Si se quiere una canasta, NQ más BTC y ETH a media volatilidad, con las dos reglas como están.

| | Sharpe DESC | Descontado | Potencia HOLDOUT, 21 o 27 meses |
|---|---:|---:|---:|
| ORB NQ | 2,67 | 0,96 | 56 % |
| ORB NQ + cripto a media | 2,39 | cerca de 1,0 | 52 % |

- 0,96 es el Sharpe de NQ en REP, ya publicado y no releído. Para cripto se supuso 0,5: la mitad de la media de sus vecinos (1,03), porque su q contando 436 variantes es 0,15. Es un supuesto.
- REP más HOLDOUT daría 67 a 72 %, pero REP de NQ ya se gastó. Una lectura conjunta sólo podría usar HOLDOUT, y falta aclarar si el de la familia ORB está libre. **No justifica abrir nada.**
- Si el efecto descontado fuera la mitad, la potencia cae a 27–29 %.

## Sigue
1. Papel de NQ y de cripto por separado, con el mismo riesgo mensual previsto, y sumar las curvas.
2. No buscar más canastas de índices de EE. UU. con esta regla.
3. DAX 09:00: sólo si alguien mide el costo real del FDXS o FDXM. Sin eso, nada.

Reproducir, en orden: `verifica.py`, `indices.py`, `canasta.py`, `clases.py`, `junta.py` (`ORB_TMP` define la carpeta temporal).
