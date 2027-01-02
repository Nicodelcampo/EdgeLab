# Perpetuos cripto intradía con toda la lista: no hay una ventaja que pague

Estado: EXPLORACION (sólo DESC UTC; nada confirmado). Fecha: 2026-12-25.
**Respuesta: no. Ninguna de las 6 reglas llevadas a meses que no las eligieron gana neta con claridad.** Hay dos hechos reales y repetidos afuera
(la madrugada devuelve los movimientos raros, y un pronóstico chico del orden de las monedas), pero el costo y unas pocas monedas que explotan
se los comen. No se pasó nada por cuentas: no hay qué pasar.

Variantes: 939 (tablas CSV), más 864 celdas del perfil por hora y unas 50 descriptivas. Lecturas fuera de ELEGIR: 6 reglas y 1 uso.
Datos: 829 perpetuos USDT de Binance, vivos y dados de baja, velas de 15 min, funding y premio 2020-08 a 2026-07; OI cada 15 min de las 60 mayores
desde 2022; contado 2018–2020. Contra las velas de 1 h del repo, 11.880 velas iguales.
Costo: 20 pb ida y vuelta (12 BTC/ETH), 30 en contratos nuevos, más funding y cobertura en BTC. Placebo: la lista entera en la misma ventana.

## 1. Lo que se midió en los meses de ELEGIR (19 meses)
| Familia | Variantes | Lo mejor | Veredicto |
|---|---:|---|---|
| 1. En juego (volumen raro y ruptura) | 96 | compra, ancla 9:30 NY, 24 h: +65 pb netos, t 1,2 | Vive de 10 días; las ventas pierden |
| 2. Precio × OI, 1 y 4 h | 72 | cae con OI que sube: 47 pb brutos a 4 h, t 2,8 sobre placebo | Neto +21, t 0,8; sin 10 días pierde |
| 3. Cobro del funding | 60 | tasa muy negativa: sube 15–37 pb la última hora | No paga. Ver abajo |
| 4. Amplitud | 24 | comprar lo más caído si rompe el 40 %: 37 pb brutos | Neto +18, t 1,2; sin 10 días pierde |
| 5. Hora en corte transversal | 48 | sólo la reversión de 00–03 UTC | Pasa a prueba (R1) |
| 6. Contratos nuevos | 74 | vender 7 días: +78 pb netos por día, t 1,9 | Pasa a prueba (R6) |
| 7. Reversión de 15 min a 4 h, chicas | 54 | 7 pb brutos | Real y tres veces menor que el costo |
| 8. Agresión compradora 1 y 4 h | 16 | 4 pb brutos | Igual |
| 9. Euforia y derrumbe | 48 | +36 pb netos, t 1,3 | Azar |
| Dirección de BTC y ETH con el estado de la lista | 150 | OI de 24 h en baja: −15 pb a 4 h | 3 de 132 celdas con t > 2: menos que el azar |

**El cobro del funding es como un dividendo.** Con tasa de −15 pb o peor (media 47), el precio cae 50 pb en los 15 minutos siguientes al cobro.
Cobrar no deja nada.

## 2. La prueba en meses que no eligieron
Retornos por operación contra la lista; Sharpe neto a 20 pb (R6 a 30).
| Regla | | ELEGIR | PROBAR | RECIENTE | |
|---|---|---:|---:|---:|---|
| R1: 02 UTC, contra lo que se apartó ≥ 2 desvíos en 4 h; 8 h | pb / t | 78 / 4,5 | 7 / 0,3 | 67 / 1,2 | cae |
| | Sharpe | 1,78 | −1,10 | 1,08 | |
| R2: igual, ≥ 1,5 desvíos y volumen 2,5 veces | Sharpe | 1,86 | −0,77 | 1,17 | cae |
| R3: 14 UTC, a favor de lo que se apartó; 8 h | Sharpe | 1,21 | −0,99 | −2,13 | cae |
| R4: R1 con tamaño por volatilidad (segunda lectura) | Sharpe | 1,68 | −1,09 | 0,40 | cae |
| R5: pronóstico combinado de 22 rasgos, cada 4 h | Sharpe | 1,32 | 0,59 | −0,40 | cae |
| R6: vender recién nacidos, días 2 a 8, freno 15 % | pb netos / t | 78 / 1,9 | 11 / 0,2 | −32 / −0,7 | cae |

- R4 en el **contado de 2018–2020**, que nadie había mirado: 111 pb brutos, Sharpe 2,03. No alcanza: son monedas de 1 M de dólares diarios, donde
  20 pb es un costo irreal y no se podía vender en corto. Con freno baja a 0,42.
- R5 afuera junto: 43 pb brutos por operación, Sharpe 0,43, t 0,6; sin los 10 mejores días pierde. A 5 pb por lado, 0,76 (t 1,0).
- R6: desde 2023 pierde también en PROBAR (−37 pb). Lo que rendía es de 2020–2022.

## 3. Lo que sí se repite, aunque no pague
**a) La madrugada devuelve.** Entre 00 y 03 UTC, lo que se apartó de la lista vuelve en las 8 horas siguientes; el resto del día, no.
| R1, contra la lista | ELEGIR | PROBAR | RECIENTE | Contado 2018–20 |
|---|---:|---:|---:|---:|
| Operación mediana, pb | 71 | 39 | 53 | 113 |
| Promedio con cada una recortada a ±5 % (t) | 63 (7,5) | 36 (4,1) | 44 (2,6) | 110 (4,4) |
| Promedio real | 78 | 7 | 67 | 158 |

La diferencia son las explosiones: en PROBAR una moneda vendida subió 259 % en 8 horas y otra 83 %. El recorte no es operable: un freno real saca
entre 15 y 60 % de lo ganado en ELEGIR, porque lo que más se estira es lo que más vuelve. Es cobrar primas de seguro, no una ventaja libre.

**b) El orden de las monedas se pronostica un poco.** Correlación de 0,035 por decisión en ELEGIR (con el mes siempre afuera), 0,035 en PROBAR (t 11)
y 0,022 en RECIENTE (t 4). A 10 pb brutos por operación en la versión ancha, no hay costo de mercado que lo permita.

## 4. Formas de rescatarlo que no sirvieron
- **Entrar con orden límite**: Sharpe 1,48 a mercado y entre 1,20 y 1,91 con límite, dentro del ruido. Las que no se llenan eran las mejores (100 a 200 pb).
  Una primera corrida daba 3,4: cubría con BTC al precio de antes del llenado. Era un error mío, corregido.
- **Sostener mientras el pronóstico siga a favor**: igual que cerrar a las 8 h.
- **Usarlo de reloj para el COMBO** (esperar 4 h si va en contra): +0,52 pb por día en ELEGIR, +0,06 afuera (t 0,3). Nada.

## Límites
- PROBAR y RECIENTE ya están gastados para este terreno: seis reglas distintas los leyeron. Un intento más necesita papel, no otra vuelta.
- Costo plano para todas las monedas: no medí el spread de cada una. En las chicas es optimista.
- OI desde 2022 y sólo de las 60 mayores. Los contratos nuevos son los nacidos en meses DESC (372).
- Acciones y metales tokenizados se sacaron por la lista del repo y porque casi no se mueven el fin de semana; alguno muy nuevo pudo quedar.
- La serie diaria guardada es la de R5 fuera de ELEGIR; su correlación diaria con el COMBO es −0,02: lo que falta es ganancia, no diversificación.

## Qué sigue
Cerrar la búsqueda de señales cripto intradía a precio de mercado. Sólo cambiaría esto un costo total de unos 2–4 pb ida y vuelta con llenados reales
medidos en papel, y aun así las explosiones limitan el tamaño. Para HyroTrader conviene seguir con el COMBO solo.

Reglas congeladas antes de cada lectura: `CONGELADAS.md`. Las grillas están en `grilla_*.py`, `perfil_hora.py` y `alrededor_del_cobro.py`.
Reproducir: `bajar.py indice|velas|funding`, `bajar_premio.py`, `pedir_oi.py todo`, `bajar.py oi`,
`medir_familias.py`, `familia_oi.py`, `antes_del_cobro.py`, `prueba.py`, `con_stop.py`, `bajar_contado.py`, `prueba_contado.py`, `combina.py`,
`sostiene.py`, `prueba_r5.py`, `limite.py`, `nuevos.py`, `nuevos_regla.py`, `prueba_r6.py`, `reloj_combo.py`, `mercado.py`, `cierre.py`.
