# En qué conviene avanzar: dictamen independiente (2026-12-24)

Estado: INFORME DE SUBAGENTE (2026-12-24). Insumo de `EXPLORACION.md`; propuestas sin aprobar.

Marcas: **[H]** hecho citado, **[C]** cálculo mío, **[J]** juicio. Rutas relativas a `docs/research/` salvo aviso. No abrí datos REP, HOLDOUT ni posteriores al 2026-10-01; sí leí resultados ya publicados de esos tramos.

## Conclusión
1. Sostengo la prueba de ejecución de T+R+Z, pero como apuesta chica y acotada, no como 60 % del esfuerzo. Es la que mejor encaja con lo que quiere el dueño y la que peor evidencia limpia tiene.
2. El panorama deja casi sin empuje lo único que confirmó en HOLDOUT: el núcleo swing y cripto en capital propio. Su seguimiento está calibrado desde el 14 de diciembre y no hay ninguna salida guardada.
3. No hay que gastar REP en las dos versiones cripto 4H/8H «ya congeladas»: una auditoría propia mostró que dependen de la hora de corte.
4. El escenario «sin ventaja» del panorama es benigno: supone que la señal, aun siendo falsa, paga sus costos.

## 1. Candidatos

Grupos por causa: **A** comprar caídas en índices de EE. UU.; **B** Nasdaq intradía; **C** cripto neutral; **D** calendario y primas.

| # | Candidato (grupo) | Evidencia [H] | Descuento honesto | Ops/mes | Cuenta | Qué falta y costo |
|---|---|---|---|---|---|---|
| 1 | CRIPTO_COMBO (C) | DESC+REP 1,62; HOLDOUT 1,47 (18 m, p 0,036); spot 2018–20 2,28 | Libro: 0,95 | rebalanceo diario y 4H | Capital propio; Hyro dudosa | Costo real de ejecución (con 40 pb baja a ≈1,0) y mínimo intradía a 1 minuto. Horas de cómputo |
| 2 | IBS YM+RTY (A) | 0,85 → HOLDOUT 1,10; YM 1,04, RTY 1,38 | 0,56 | ≈2 por índice | Capital propio (ETF) | Correr en papel. Sin costo de datos |
| 3 | IBS en 11 ETF (A) | DESC 0,98; REP 0,90; HOLDOUT 1,44, 11/11 positivos, 2.018 ops | [J] 0,5: misma apuesta que #2, correlación de cola 0,97 | 30,6 | Capital propio | Entrar al cierre: a la apertura siguiente baja de 1,09 a 0,61. Medir con señal 15:50 |
| 4 | TEMPORADA_INTL4 (D) | 0,95 → HOLDOUT 1,75 (33 m); 1990–2005 0,56 | 0,59 | por ventanas trimestrales | Capital propio | Estar listo para la próxima ventana: 10 a 45 días tras el cierre de trimestre, o sea desde ≈10 de enero |
| 5 | Carril 2 (A) | 0,86 → HOLDOUT 1,06 (63 m); extranjero 0,24; oct–nov 2026: −4,16 % en 38 ruedas | 0,47 | varias patas | Capital propio | Nada de investigación. Tope de riesgo conjunto con #2 y #3 |
| 6 | Canasta de primas (D) | 1,12 → HOLDOUT 1,02; 2006–10 0,73 | 0,49; sin 2020/25/26 el HOLDOUT cae a 0,22 | baja | Capital propio | Papel |
| 7 | OFI cripto (C) | 0,60 → HOLDOUT 1,13 (p 0,083); spot 0,93 | 0,49 | rotación baja | Capital propio | Papel; correlación con el combo antes de darle peso |
| 8 | T+R+Z (B) | DESC NQ 2,40, US100 2,58; 2,23 con 1,75 pb. Sin muestra limpia: el vendedor vio 2020–26 y los estudios de cartera leyeron el HOLDOUT | Libro (T+R): 0,66, P 0,77 | ≈23 | FTMO, Lucid | Prueba en MT5; permiso de FTMO; PC del dueño. ≈580 USD por evaluación |
| 9 | R+Z sin T (B) | DESC; verificadas contra el producto, T no | mitad: gana 0,37 en 50K contra 0,30 con T | ≈5 | Lucid 50K | Precio real de Lucid y regla de escalado. Tarda ≈110 días |
| 10 | IBS con límite, sólo día (A) | DESC +0,219 R; REP +0,215 R (t 1,49, p 0,052). Relectura de REP | [J] 0,3–0,5 | 4,4 | Lucid | Papel. Suma sólo +0,01 a +0,06 a la chance de cobrar en 150K |
| 11 | ORB NQ con contexto (B) | 2,60 → REP 0,96, p 0,108 | 0,057 R, no 0,127 | 14 | Lucid (MNQ) | Paridad en NT8; 530 ops, unos tres años, para saber si gana |
| 12 | FC84 y ruptura NY (C) | Sólo DESC: 2,10 y 1,28 | vecinos 1,61 y 1,03; monedas líquidas 1,04 | diaria / 6,6 | HyroTrader | Mínimo a 1 minuto. No pedir REP aún |
| 13 | PÁNICO (A) | Sólo DESC: 0,93, t 3,1 | [J] mitad o menos: escrita después de ver los datos | ≈6 | Prop que admita noche; propio | Papel. Reemplaza a IBS, no se suma |
| 14 | Fed: minutas y testimonio (D) | Sólo DESC: 0,58–0,60 | [J] 0,3 | ≈0,9 días | Lucid | Potencia insuficiente sola (abajo) |
| 15 | PRE_FOMC (D) | 0,39 → HOLDOUT 0,79 | 0,30 | 8 por año | Propio, FTMO | Nada; pata chica |

**Fuentes:** `vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`, `docs/cartera/EDGES_PROBABLES.md`, `holdout_a6_ibs_sectores_11etf_20261214`, `ibs_ejecucion_real_20261215`, `combinacion_terminal_20261206`, `ftmo_us100_trz_20261223`, `fundedsync_props_desc_20261222`, `ibs_retroceso_*`, `orb_contexto_nq_rep_20261223`, `opus_cripto_20261222`, `opus_nuevo_cripto_20261222`, `libro_de_razones_20261223`, `FACTORES.jsonl`.

**Lectura [J]:** son 15 filas, pero cuatro apuestas. A tiene seis filas (2, 3, 5, 10, 13 y parte de 6) y B tres. Dar cupo por fila sería contar varias veces lo mismo.

## 2. Contradicciones

| Tema | Dice uno | Dice otro | Qué vale |
|---|---|---|---|
| Cripto 4H/8H para Hyro | `FRENTES`: leer REP de K4H10, Sharpe 1,37–1,56. El panorama repite la idea | Auditoría del 22/12: con 10 pb por lado, 1,04 / 1,18; en el horario que el informe declara, 0,73 / 0,18 | La auditoría. El paquete REP #1 debe retirarse |
| IBS con giro | `FRENTES` lo propone para REP #2 («hallazgo») | `ibs_giro_rep`: 0,95 → 0,13 en REP | Cerrado. `FRENTES` está vencido |
| V con contexto | Panorama: «primera candidata propia» | Es un módulo del mismo vendedor; Sharpe −0,2 en 2025 y 0,1 en 2026. Y 2008–17 da cero en una nota y +0,041 en otra | No es propia ni diversifica |
| T, R, Z después del 1 de octubre | Panorama: «no hay registro» en NinjaTrader | `exploracion_trzsf_datahl_20261207` sí publica seguimiento calculado, abajo | Las dos ciertas, pero el panorama omitió la segunda |
| Sharpe de T+R+Z | 1,93 · 2,23 · 2,39 · 2,58 · 2,73 · 3,36 | Distintas ventanas, stops, costos y ponderación | Ninguno es pronóstico |
| Stop de R y Z | 0,25 ATR en `EdgeLabTRZ` de NT8 | 0,50 ATR en el robot MT5 | La paridad debe fijar versión |
| Combo cripto en Hyro | Veredicto NO_APTA; el factor pide no pagar evaluación con él solo | Panorama lo pone como apuesta 2 | Sigue NO_APTA hasta medir el minuto |
| IBS desde 2022 | «se apaga», −0,24 | Corregido en el mismo documento: DESC+REP 0,40, intervalo incluye cero | Más débil desde 2018, sin prueba de que murió |
| Filtro de miedo | PÁNICO «explica al IBS» | En ETF 1993–2005 el filtro no se repite (−0,007 contra +0,094 sin miedo) | No filtrar la regla operativa |

**Sobre `LO_QUE_YA_TENEMOS.md`:** los Sharpe de la sección A coinciden con el libro. Ajustes:
- Falta IBS 11 ETF, la muestra más grande que confirmó.
- Falta que T+R+Z no tiene muestra limpia, y su seguimiento.
- Cripto 4H/8H «1,37–1,56 a 10 pb» y FC84 «2,10» están sobrevalorados: usar 1,04–1,18 y 1,61 o menos.
- «Módulo de ruptura de banda, 0,98» omite que se debilitó en 2025–26.
- IBS con límite «suma en LucidFlex» es cierto, pero muy poco (+0,01 a +0,06).
- La prima de volatilidad del Nasdaq perdió confianza: 0,08 en 2008–2010.

## 3. Subutilizado, combinaciones y gasto sin sentido

**Subutilizado**
- **El núcleo en capital propio.** Calibrado, con boleta escrita; en `docs/forward` no hay ningún archivo `EPROCESO_NUCLEO3P_*` [H].
- **IBS en 11 ETF.** No figura como candidata en el libro ni en `EDGES_PROBABLES`. Es opcional en la boleta. Sirve para repartir el pilar IBS, no como pata nueva.
- **R+Z en Lucid 50K**, por ser la parte verificada del producto. Es menos frecuente que lo que prefiere el dueño.

**Combinaciones**

| Cuenta | Base que aguantó | Pista de otra causa | Dictamen [J] |
|---|---|---|---|
| Capital propio | IBS (EE. UU. y 11 ETF, un solo cupo) + TEMPORADA + CRIPTO_COMBO | Primas; bonos a fin de mes | La mejor. El 3,07 en 16 meses no es pronóstico; el libro da ≈1,26 a todo el capital propio |
| HyroTrader | CRIPTO_COMBO | FC84 (misma causa) + ruptura NY (correlación −0,10 con FC84) | Sumar la ruptura da +6 puntos si es real y −4 si no. Todo depende del mínimo del día |
| Lucid / FTMO | IBS con límite | Fed, y PÁNICO en lugar de IBS | Correlación ≈0 con T+R+Z, pero baja frecuencia: mejora la caída más que la velocidad |

No conviene poner IBS o TEMPORADA dentro de FTMO: ya dio NO_APTA (IBS solo, 0,241 a 12 meses con media ventaja).

**Dejar de gastar en:** variantes de ORB, T, R, Z, V e IBS con giro; barridos de sólo precio (14,1 millones de celdas iguales al placebo); K4H10; sumar mercados a los módulos; más lecturas de REP de ideas elegidas entre cientos. De las lecturas recientes, caída fuerte, giro, banda NQ y canasta de cuatro fallaron; el ORB quedó a la mitad.

## 4. Dictamen sobre 60 / 25 / 15

### Lo que sostengo
- Pasar de buscar a ejecutar, con fechas y condiciones de abandono.
- Probar primero en MT5 con fechas anteriores a octubre.
- Preguntar a FTMO por la estrategia de terceros antes de pagar.

### Lo que cambio
**a) El piso «sin ventaja» está mal puesto.** [C] Armé una serie sintética con la frecuencia de T, R y Z y un desvío ajustado para reproducir la tabla del panorama. Da 0,71 / 0,52 / 0,35 contra 0,72 / 0,53 / 0,36. Después supuse señal bruta cero, pagando 1,75 pb por operación:

| Escenario, FTMO 5 %, riesgo 1 %, 12 meses | P(cobrar), recompra libre | P(cobrar), tope de dos | Neto medio con tope de dos |
|---|---:|---:|---:|
| Mitad de la ventaja | 0,71 | 0,69 | +7.774 |
| Neto cero (el «sin ventaja» del panorama) | 0,36 | 0,33 | +1.552 |
| **Bruto cero, se paga el costo** | **0,15** | **0,12** | **−423** |
| Mezcla 55 % real / 45 % bruto cero | – | **0,43** | +4.085 |
| Mezcla 35 % / 65 % | – | 0,32 | +2.446 |

- El 55 % y el 35 % son creencias previas que usó el libro para T+R, no mediciones.
- Con menos de 0,5 de chance, el resultado más probable es perder las cuotas, aunque la media sea positiva.
- Límites: serie sintética, costo en R aproximado con un stop mediano de T de 36 puntos (dato 2020–23) y sin riesgo de que la firma no pague. No es una medición de la estrategia.

**b) El seguimiento publicado no acompaña, aunque es corto.** [H] Del 14 de noviembre al 6 de diciembre: T +76 puntos (10 ops), R −1.970 (3), Z −203 (3). [C] Suma −2.097 puntos en 16 operaciones, sin el stop de catástrofe. Desde el 1 de octubre suma +675 en 54. No refuta nada, pero debía estar en la propuesta.

**c) Dependencia.** Un vendedor, un mercado, un robot sin correr y una firma. Que el cobro dependa de una sola respuesta de FTMO no justifica 60 %.

**d) Cripto.** Bien la medición a un minuto. Mal pedir REP para las versiones 4H/8H.

**e) Capital propio.** Fuera de su rol de reserva, no recibe esfuerzo. [C] Con USD 10.000 y 10 % de volatilidad, el Sharpe 1,26 del libro son ≈1.260 USD por año antes de impuestos. Es poco dinero, pero es la mejor evidencia y no hay cuota que perder.

### Reparto que propongo [J]
| Frente | Esfuerzo |
|---|---:|
| T+R+Z: ejecución y permiso | 40 % |
| Núcleo en papel para capital propio | 25 % |
| Cripto: minuto, para Hyro y propio | 25 % |
| Una sola canasta de otra causa | 10 % |

El dueño no aprobó ni aquel reparto ni éste.

## 5. Próximos cinco pasos

| Orden | Paso y qué responde | Costo | Avanza si | Se abandona si | ¿Dueño? | Dónde |
|---|---|---|---|---|---|---|
| 1 | **Mínimo del día a 1 minuto** de CRIPTO_COMBO, FC84 y su mezcla, sólo DESC. ¿La cuenta Hyro sobrevive? | Cómputo; 0 USD | Con media ventaja y 20 pb: P(cobrar en 12 m) ≥ 0,50, neto > 0 y mejor que sin ventaja, a volatilidad ≤ 15 % | No cumple: Hyro se cierra y cripto queda sólo para capital propio | No | **Nube, ya, bajando datos** |
| 2 | **T+R+Z en el probador de MT5** contra Python, antes de octubre; luego 20 ruedas de prueba gratis. ¿El robot hace lo que se midió? | Tiempo de PC; 0 USD | ≥ 95 % de entradas iguales y costo extra ≤ 1 pb | Dos rondas de arreglo sin llegar, o FTMO no autoriza por escrito | Sí: correrlo, preguntar a FTMO y ver si le toca 3 % o 5 % | **Sólo PC (MT5)** |
| 3 | **Núcleo en papel** antes del 10 de enero: IBS (un cupo), TEMPORADA y cripto. ¿Los llenados reales conservan la ventaja? | 0 USD | 3 meses con ≥ 95 % de órdenes registradas; cripto ≤ 25 pb ida y vuelta | Cripto > 40 pb; o caída de una pata de −15 % de su presupuesto (freno ya vigente) | Sí: autorizar datos posteriores a octubre sólo para ejecución | Preparar en nube; seguimiento sellado en su Kaggle; órdenes en su broker |
| 4 | **Decidir una evaluación**, no dos. ¿Vale la apuesta? | ≈580 USD (precio supuesto) | Paso 2 cumplido, permiso escrito y T+R+Z, con stops, no peor que el percentil 5 de lo esperado desde octubre | Se pierde la cuenta: se revisa antes de una segunda. Tope total: dos | **Sí, dinero real** | PC |
| 5 | **Una canasta congelada de otra causa**: PÁNICO en lugar de IBS, Fed y fin de mes en divisas. ¿Suma a la cuenta? | Un día de trabajo; 0 USD | Con media ventaja, +5 puntos de P(cobrar) y correlación < 0,2 con T+R+Z | No suma: a papel, sin variantes. No se pide REP salvo potencia ≥ 0,6 con medio efecto | No para DESC; sí para REP | **Nube, ya**, para las patas propias; la comparación con T+R+Z usa el kernel local |

**Orden:** 1, 2 y 3 van en paralelo porque usan recursos distintos. El 4 depende del 2. El 5 es lo primero que se posterga.
**Revisión:** 2027-01-31. Si el paso 2 no empezó, el cuello es de operación en la PC y no se compra nada.

**Potencia [C]:** Fed, con Sharpe 0,60 y 42 meses de REP, tiene t esperado 1,1: ≈30 % de chance a p < 0,05, y ≈14 % con medio efecto. No justifica gastar la lectura sola.

### Datos verificados en `/home/user/EdgeLab/data`
- **Están:** M1 de 14 futuros CME, incluidos ES, NQ, YM, RTY, 6E y 6B; calendario de eventos; volatilidad CBOE; ETF diarios, con los de IBS 11; M1 Dukascopy de DAX, Nikkei, Russell, EURUSD, USDJPY y crudo; `fundedsync_kernel.py`.
- **Ojo:** ES, NQ, YM, RTY, EMD y GC llegan a noviembre de 2026. Hay que cortar antes de octubre al cargar.
- **No están:** US100 de Dukascopy (el servidor respondió 429), CAC y ASX, y cadena de opciones de SPY.
- **Cripto: las siete carpetas están vacías.** `data.binance.vision` responde y `tools/binance_m1.py` baja velas de un minuto. Quedan 7,4 GB libres: conviene bajar por mes y guardar sólo los mínimos.
- Los scripts del panorama y varios de diciembre leen de `E:/`: no se reproducen en la nube tal como están.

## Sin verificar
- Reglas y precios actuales de FTMO, HyroTrader, Lucid y Tradeify: usé los del repo. Tradeify figura «sin verificar» y no encontré simulación reciente.
- Qué está corriendo en la PC del dueño.
- La paridad de T+R+Z y la calidad de los datos cripto a bajar.

Cálculos: `agentes/rumbo/sim.py` y `agentes/rumbo/tope.py`.
