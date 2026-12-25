# Acciones «en juego», intradía: qué salió (2026-12-25)
Carril EXPLORAR. Sólo días DESC. Nada confirmado. Lectura previa y lista cerrada en `LECTURA.md`; reglas congeladas en `CONGELADAS.md`.

## Respuesta
**No hay pista operable.** Hay un efecto bruto real y repetido (seguir la ruptura de los primeros 5 minutos en las 20 acciones con más volumen
de apertura deja 15 a 17 pb por operación en elección y en reservados), pero **se lo come la ejecución**: con 10 pb de costo queda en 5 a 7 pb
con t 1,5 a 1,6, con 17 pb es cero, y si la entrada se atrasa un minuto baja a 5 (elección) y 9,5 (reservados) y ya no paga ni 10 pb.
La versión publicada, con stop de 10 % del ATR, muere antes de los 10 pb. De las otras dos reglas congeladas, una se achicó y la otra se dio vuelta.

## Datos (tanda 1)
- Fuente: Hugging Face `mito0o852/OHLCV-1m`. 91 meses bajados, 1.374 días útiles con 14 días previos DESC y contiguos (2010-07 a 2026-03).
- Etiqueta: inicio del minuto, en UTC; 390 velas por rueda; trae pre-mercado desde las 04:00. SPY y AAPL dan precio y volumen esperables.
- **Precios sin ajustar por divisiones** (AAPL 498,90 a 127,62 el 2020-08-31). Se detectan por cociente entero y se saca ese día (más de 150 casos;
  alguno es un salto real por noticia, como CNC 2025-07-02).
- Trae acciones dadas de baja (SIVB hasta su último día). 7.800 a 9.000 símbolos por año hasta 2020 y ~20.000 desde 2021 (suma OTC).
- Trampas: días con minutos faltantes (2023-03-10, 13 y 14; seis días de 2024-11): afuera si SPY tiene < 385 velas.
  **Símbolos de prueba (`ZVZZ.T`, `ZXZZ.T`) con precios inventados** ensuciaban las medias en 2010-2013: la primera corrida daba −170 pb por ellos.
- Límites: la lista de ETF es la de hoy; los símbolos reutilizados no se corrigen; se excluye a la acción suspendida toda la última media hora
  y al día con huecos, dos cosas que recién se saben al cierre (muy pocos casos).

## Elección (883 días, 507 variantes en total)
| Familia (variantes) | Mejor variante | Bruto pb (t) | Dónde muere |
|---|---|---|---|
| 1 Ruptura 5/15/30 min (48, con espejo) | 5 min, stop 1 ATR | 14,6 (4,8) | ~15 pb |
| 1 la del trabajo publicado | 5 min, stop 10 % ATR | −2,6 peor orden; 9,0 mejor orden | 0 a 9 pb |
| 2 Salto nocturno (36) | ir contra la caída sin volumen previo | 6,6 (2,0) | no le gana al azar |
| 3 Primera hora extrema (12) | seguir las que subieron | 6,0 (2,2) | no le gana al azar |
| 4 Misma media hora (26 + 39) | última media hora, 5 extremas | 5 a 7 (4,4 a 5,2) | 5 pb, igual que el spread |
| 5 Último tramo (36) | vender lo que subió sin volumen, 15:31 | 2,6 (3,5) | 3 pb |
| 6 En juego, seguir la dirección (36 + 180 + 68) | corto 09:36, volumen ≥ 6 veces | 29,0 (exceso 32, t 3,5) | ~29 pb |
| 7 Vender el salto muy mirado (18) | 09:31 a 10:30 | 12,5 (2,2) | 12 pb, 3,6 sin 10 días |
| 8 Día siguiente (8) | seguir la caída de ayer, 1 h | 5,4 (2,1) | 5 pb |

Mejor de 500 canastas al azar: t 3,2. Sólo la ruptura y la última media hora la superan con holgura; el corto apenas.
Relación con el volumen: el corto deja 8 pb con volumen 2 a 4 veces, 17 con 4 a 8 y 38 con más de 8; con volumen < 1,5 da cero.
**La ventaja está en el volumen de apertura, no en la forma de entrar.**

Ruptura de 5 minutos con stop de 10 % del ATR (riesgo mediano 26 pb), R por operación en el mejor orden: 0 pb +0,34 · 5 pb +0,13 ·
10 pb −0,07 · 20 pb −0,48 · 30 pb −0,89. En el peor orden ya es −0,05 a 0 pb. Coincide con la repetición con ticks de OMV0601/ORB.

## Reservados (491 días, una sola lectura)
| Regla congelada | Bruto elección → reservados | Exceso contra placebo (t) | Neto 10 / 15 / 20 pb | Sin 10 mejores días | Fallo |
|---|---|---|---|---|---|
| A corto 09:36, volumen ≥ 6 | 29,0 → 16,8 | 10,8 (0,9) | +6,8 / +1,8 / −3,2 | −8,2 | cae |
| B ruptura 5 min, stop 1 ATR | 14,6 → 17,1 | 15,2 (3,8) | +7,1 / +2,1 / −2,9 | 10,2 | bruto sí, neto no |
| C largo 10:31, volumen ≥ 8 | 39,1 → −4,3 | −7,6 (−0,5) | negativo | −26,5 | muere |

## Remate de B (descriptivo, `T7_REMATE_B.csv`; elección / reservados)
- Sin los cortos que la regla SSR prohíbe (caída ≥ 10 %): 13,0 / 17,1 pb. Es la versión honesta.
- **Un minuto tarde: 5,4 / 9,5 pb.** Neto a 10 pb: −4,6 / −0,5. No aguanta la vara de un minuto de atraso.
- Stop de 0,5 a 2 ATR, 10 a 30 acciones y salir 15:50: 10 a 17 pb, meseta pareja. Rango de 15 min: 6,5 / 8,9.
- Sólo grandes (> 100 M USD por día y > 20 USD): 14,3 / 19,4 con 5 por día; a 10 pb, t 1,0 / 1,2.
- Costo doble (20 pb): −7,0 / −3,0. Por año (bruto): 14 de 17 positivos; con 10 pb quedan 11 de 17.
- Correlación diaria con ORB de NQ: 0,10. 15 operaciones por día. Peor día −3,3 %; peor caída acumulada a 10 pb, −23 % sin apalancar.

## Costo creíble
Comisión 1,2 pb (0,0035 USD por lado, precio mediano 58 USD). Spread estimado con los datos (Roll): ~8 pb al abrir y ~4 después; si se cruza
medio en cada punta son 6. Más el deslizamiento de la orden stop, que el minuto de atraso muestra grande (~7 pb). Total: 10 a 15 pb. No hay
cotizaciones en esta fuente, así que es una estimación. `edgelab/costos.py` no tiene acciones.

## Cuentas
- Fondeo: Trade The Pool opera acciones de EE. UU., pero en simulado; cobra 0,005 USD por acción y lado (mínimo 0,75 por orden), exige 10
  centavos de ganancia por acción y cierra 10 minutos antes; el ejemplo de sus reglas para 100.000 USD es −2 % por día y −4 % total. Con un
  desvío diario de 0,9 % y neto casi cero, no entra.
- Capital propio: la regla de 25.000 USD se eliminó (FINRA 26-10, vigente desde 2026-06-04; los brókers tienen hasta 2027-10-20). Por el mínimo
  por orden harían falta ~5.000 USD por posición y 15 posiciones: 75.000 USD de exposición. Hoy no lo justifica.

## Qué sigue
1. No abrir REP: el neto es indistinguible de cero. Sólo vale volver con cotizaciones o ticks de la apertura, para medir la entrada real.
2. El volumen relativo de los primeros 5 minutos separa días con y sin seguimiento en acciones sueltas. **Corrección de la segunda ronda:** en los
   ETF líquidos no lo hace, así que llevarlo como filtro al ORB de índices tiene poco respaldo.
3. Si ya hay que operar una acción, las de mejor media hora final en 14 días conviene venderlas al cierre y no a las 15:30 (2 a 5 pb).

## Reproducir
`python -I extraer.py <tmp> eleccion` y `reserva` (~25 min; necesita `nasdaqtraded.txt` de nasdaqtrader.com en `<tmp>`), después `medir.py`,
`orb.py`, `en_juego.py`, `detalle.py`, `media_hora.py`, `probar.py`, `remate.py`. Serie diaria: `SERIE_DIARIA_B.csv` (retornos en fracción).

## Segunda ronda: ¿vive en las líquidas y en años que nadie miró?
**Respuesta: no alcanza para operar.** La ruptura (R1) falla en los datos nuevos. El corto de las 09:36 (R2) pasa la vara escrita, pero por poco:
sin sus 5 mejores días queda en +4 pb netos, por operación pierde 3,6 pb y en 2022-2025 da negativo. Queda como observación, no como pista.

**1. Lo ya visto, por liquidez** (`R2_T1`, `R2_T2`; descriptivo). Costo por acción y día, mediana: 6,8 pb (30-100 M USD), 5,1 (100-300), 4,3
(300-1.000), 3,7 (más de 1.000).
- En líquidas los largos no dan nada. Los cortos en ruptura con volumen ≥ 4 dan 14 a 17 pb brutos entre 100 y 1.000 M (t 1,0 a 2,2).
- **Atraso:** entre 30 y 300 M, la ruptura baja de 12,0 pb a 4,7 con un minuto, 3,6 con dos y 2,6 con tres. Casi todo se pierde en el primero.
- **Límite en el retroceso:** se llena el 93 % y deja 3,1 pb brutos (−4,6 netos). El 7 % que no vuelve es el que gana: +290 pb.
  La ganancia de la ruptura vive en las que no dan una segunda oportunidad.
- Cuidado: el resumen guardaba también las 30 de más volumen a 15 y 30 minutos. Usarlas a las 09:35 era mirar el futuro e inflaba la tabla;
  se sacaron antes de congelar. La primera ronda no lo sufre (elige por el volumen de cada rango).

**2. Fuente 2003-2010** (`R2_T0_FUENTE.csv`): creíble. Precios y divisiones correctos (MSFT 2 por 1 el 2003-02-18, MMM el 2003-09-30), 4 a 5
minutos faltantes por acción líquida, 128 líquidas por día en 2003, 224 en 2006 y 395 en 2008.

**3. Una lectura, 764 días nuevos** (pb por día; costo por acción)
| Regla | Días con señal | Bruto | Exceso (t) | Neto (t) | Exceso 2003-06 / 2007-10 / 2010-26 | Fallo |
|---|---|---|---|---|---|---|
| R1 corto en ruptura | 408 | 7,2 | 7,7 (0,6) | −0,6 (−0,1) | −26 / +28 / +41 | cae |
| R2 corto 09:36 | 273 | 35,5 | 44,1 (2,4) | +28,4 (1,4) | +26 / +57 / +52 | pasa la vara, sin firmeza |

**4. Por qué R2 no se cree** (`R2_T5`, `R2_T6`)
- Un minuto tarde aguanta: 27,4 neto. Pero sin los 5 mejores días queda en 4,2 neto (t 0,25). BSC el 2008-03-14 sola aporta 7 pb del neto medio.
- Los días con más de 6 señales (109 de 1.245, el 42 % de las operaciones) pierden 8,7 pb brutos. Por eso el promedio por operación da ~0.
- Todo junto (1.245 días): neto 10,6 pb (t 1,3). Con tope de un quinto del capital por acción: 3,4 pb por día con señal (t 1,0).
- Vecinos: con volumen ≥ 2 el neto nuevo es −2,2; con ≥ 3, +20,3 (t 1,3); con ≥ 6, +51,4 (t 1,7).
- Neto positivo en 14 de 24 años. 2022 a 2025: −43, −6, −27, −6.
- De 2003 a julio de 2007 la «uptick rule» no dejaba ejecutarlo así: ese tramo prueba el efecto, no la operación.
- Riesgo: sin stop, un día perdió 34 % con todo el capital en una acción. Correlación con ORB de NQ: −0,07.
- Capacidad de sobra (mediana 175 M USD por día); capital mínimo ~25.000 USD (5 posiciones de 5.000). El tamaño no es el límite: es la ventaja.

**5. ETF líquidos** (≥ 100 M USD por día, 65 en 2010 a 198 en 2025; `R2_T4_ETF_ELECCION.csv`). 72 variantes en los 883 días de elección:
la mejor (seguir desde las 10:01, largos, volumen ≥ 2,5) da 18,0 pb brutos y 12,6 netos, pero sólo 12,2 sobre el placebo con t 1,4.
**El volumen de apertura no ordena la continuación en ETF**: los de volumen normal siguen igual. No se leyeron los meses de prueba, que quedan sin gastar.

**Cierre:** no seguir con volumen de apertura en acciones ni ETF usando velas de un minuto. Archivos: `R2_comun.py`, `R2_liquidas.py`, `R2_extraer.py`,
`R2_fuente.py`, `R2_probar.py`, `R2_remate.py`, `R2_etf.py`; serie diaria de R2 en `R2_SERIE_DIARIA.csv` (fracción).
