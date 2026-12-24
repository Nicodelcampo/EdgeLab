# Panorama y propuesta de rumbo: de buscar ventajas a cobrar

Estado: PROPUESTA (el cambio de rumbo lo decide Nico). Lectura de registros y 24 celdas de cuenta (canasta, plan y riesgo), cada una con cuatro supuestos de ventaja. No confirma nada ni busca reglas nuevas.

## 1. Dónde estamos
- Más de 5.000 commits, 997 campañas y 538 millones de pruebas registradas. Ventajas promovidas: ninguna. Auditorías de ejecución real: ninguna.
- De las 299 carpetas de diciembre, 9 tratan de ejecución, paridad o forward por su nombre.
- El 2026-11-25 ya se había decidido pasar a explotar lo encontrado. `ESTADO_PRODUCCION.md` no se actualiza desde ese día.
- Los registros de la cartera en NinjaTrader tienen seis operaciones de diciembre, de Franklin y RQ5. No hay registro de T, R ni Z.

## 2. Qué aguantó fuera de muestra
Sharpe en la muestra que eligió la regla contra HOLDOUT o REP, según `vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`:

| Tipo | Ejemplos | Qué pasó |
|---|---|---|
| Varios días, índices | Carril 2 0,86 → 1,06; IBS YM/RTY 0,85 → 1,10; TEMPORADA 0,95 → 1,75; IBS NQ 0,87 → 0,73 | Aguantó |
| Primas y macro | Primas 1,12 → 1,02; macro 0,37 → 0,29; PRE_FOMC 0,39 → 0,79 | Aguantó en general |
| Cripto neutral | Combo 1,62 → 1,47; OFI 0,60 → 1,13; V3 1,29 → 0,49 | Aguantó en dos de tres |
| Intradía | RQ5 1,04 → 0,33; ORB con contexto conservó la mitad y no llegó al corte; banda de NQ falló | Perdió la mitad o más |

- **Corrige una generalización que veníamos usando:** «todo pierde la mitad» vale para lo intradía, no para el resto.
- Límite: el libro sólo tiene familias que ya interesaban y ventanas cortas; no es una muestra al azar. Por eso no se usa la mediana como pronóstico.
- El problema de fondo: lo mejor probado es de varios días o cripto, y lo que cobra rápido en una prop es intradía, donde la prueba es más floja.

## 3. Cuánto vale cada camino (cuenta de USD 100.000, 12 meses)
Chance de cobrar y neto medio en USD, ya restadas las evaluaciones que se recompran:

| Camino | Ventaja a la mitad | A un cuarto | Sin ventaja |
|---|---|---|---|
| T+R+Z en US100, FTMO dos pasos, riesgo 1 % | 0,72 / 8.102 | 0,53 / 4.085 | 0,36 / 1.323 |
| Lo mismo con riesgo 0,75 % | 0,55 / 4.252 | 0,35 / 1.713 | 0,20 / 129 |
| T+R+Z más V con contexto, riesgo 1 % | 0,77 / 9.915 | 0,59 / 4.935 | 0,40 / 1.603 |
| Combo cripto, HyroTrader un paso, volatilidad 15 % | 0,53 / 3.039 | 0,41 / 1.341 | 0,31 / 39 |
| Lo mismo si todas las monedas caen a la vez dentro de la hora | 0,42 / 377 | 0,32 / −1.275 | 0,25 / −2.154 |

- IBS y TEMPORADA en FTMO ya se midieron y no sirven para cobrar dentro del año: 0,24 como mucho con la mitad de la ventaja (`ftmo_swing_sin_swap_20261216`). Quedan para capital propio.
- **El simulador puede ser optimista.** Sin ventaja da 0,36, y en la única base pública grande (FPFX, 2024, 10 firmas) cobró cerca del 7 % de los compradores. No es la misma población ni las mismas reglas, así que sirve de alarma, no de ajuste.
- Esperar pruebas estadísticas en demo no alcanza: con Sharpe 1,1 hacen falta unos dos años para un t de 1,6. La demo prueba la ejecución. Comprar la evaluación es una apuesta con pérdida acotada, no el premio a una confirmación.

## 4. Riesgo que no estaba en la cuenta
T, R y Z salen de un producto comercial. FTMO avisa que un robot de terceros puede coincidir con otros clientes y que, si se supera el tope de capital, puede negar la cuenta (<https://ftmo.com/en/faq/which-instruments-can-i-trade-and-what-strategies-am-i-allowed-to-use/>). Nuestro robot es código propio, pero la lógica es la misma: hay que preguntarle a FTMO antes de pagar. Además las tres patas dependen de un solo mercado, el Nasdaq, y de un solo autor.

## 5. Autocrítica
1. Traté cada idea nueva como avance. El freno era que nada corría, y seguí proponiendo tandas de búsqueda.
2. Volví muchas veces sobre los mismos años de datos. Cada vuelta infla el número siguiente, aunque se cuenten las variantes.
3. Mostré Sharpes de 2,4 a 2,7 que no son pronósticos. Para decidir, lo que corresponde es la columna de la mitad o la de un cuarto.
4. Construí robots para tres plataformas y no terminé de probar ninguno.
5. Hice herramientas y registros que ordenan el trabajo pero no acercan un cobro.
6. No fijé fechas ni condiciones para abandonar un camino.

## 6. Rumbo propuesto
Reparto: 60 % ejecución y cuenta, 25 % cripto, 15 % ideas nuevas.

**Apuesta 1: T+R+Z en FTMO, sobre US100.**
1. Correr `EdgeLabTRZ_US100` en el probador de MT5 con fechas anteriores al 2026-10-01 y compararlo operación por operación con Python. No hace falta esperar ni tocar datos sellados.
2. Prueba gratis de FTMO durante 20 ruedas.
3. Avanza si coincide al menos el 95 % de las entradas y el costo extra no pasa de 1 pb (con 1 pb el Sharpe baja de 2,23 a 1,95). Si no, se arregla el robot; no se cambia la regla.
4. Pregunta escrita a FTMO por la estrategia de terceros. Recién ahí decide Nico si compra una evaluación.
5. Tope propuesto: dos evaluaciones. Si se pierden las dos, se para y se revisa.

**Apuesta 2: cripto neutral en HyroTrader.** Es la de mejor prueba fuera de muestra y casi no se mueve con el Nasdaq. Faltan dos cosas: medir la caída dentro de la hora con velas de un minuto, que es lo que decide entre ganar y perder, y leer REP una sola vez con las dos versiones de 4 y 8 horas ya congeladas. La lectura necesita permiso de Nico.

**Ideas nuevas.** Sólo si no dependen del Nasdaq o reemplazan a una pata del vendedor. V con contexto queda como primera candidata propia y va a papel, sin más variantes.

**Se corta:** más variantes de ORB, T, R o Z; más mercados para los mismos módulos; opciones y gamma; herramientas que no usen las dos apuestas.

**Revisión: 2027-01-23.** Si para entonces el robot no corrió 20 ruedas, el problema es de operación y se resuelve antes que cualquier otra cosa.

## Aclaración sobre datos
Para este panorama se leyó el registro de las seis operaciones de NinjaTrader, que son posteriores al 2026-10-01. Se usó sólo para saber si algo estaba corriendo; no eligió ni cambió ninguna regla. Comparar la demo con Python va a necesitar precios posteriores a esa fecha: hace falta que Nico autorice usar sólo los días de la demo y sólo para controlar la ejecución.

Reproducir: `plata.py trz`, `plata.py v` y `cripto.py HYRO_UN_PASO`. T, R, Z y V usan sólo DESC; el combo cripto usa DESC y REP ya leído en `cripto_prop_hyro_20261215`.
