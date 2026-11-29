# Vías hacia la mayor rentabilidad con la mayor confianza: método de unificación y decisión (2026-11-29)

Estado: VIGENTE — síntesis para decidir. Es descriptiva: no suma pruebas, no lee holdouts ni el terminal y no elige reglas con datos
nuevos. Usa sólo números ya medidos y citados en `LIBRO_EVIDENCIA.json`. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico: «leé a fondo todo lo que se hizo en este último mes, … diseñá un método y una lógica para cruzar, relacionar y unificar
  toda esa información y determinar una o varias vías para obtener la mayor rentabilidad posible con la mayor confianza».
- Herramienta: `python tools/vias_rentabilidad.py --write` (test: `tests/research/test_vias_rentabilidad.py`).
- Tablas completas: [TABLAS.md](TABLAS.md).
- Operar con dinero real lo decide Nico.

## 0. Qué se leyó
- **Volumen del mes (2026-10-29 → 2026-11-29):** 1.378 commits y 239 documentos RESULTADO, VEREDICTO, HANDOFF o DECISIONES.
- **Registros:** los 256 factores de `FACTORES.jsonl` (72 PISTA_VIVA, 51 PALANCA, 77 NO_REPETIR).
- **Documentos de síntesis:**
  - `HANDOFF_2026-11-27_CANASTA_EDGE_AUDITORIA.md` (§1–§18);
  - `ESTADO_DEL_EDGE_20261127.md`;
  - `VEREDICTO_M1_20261117.md`;
  - `VEREDICTO_MAESTRO_CARTERAS_20261124.md` (enmendado el 25-nov);
  - `CANASTAS_VIGENTES.md`;
  - `DECISIONES_COMO_SEGUIR_20261128.md`.
- **Resultados recientes:**
  - `holdout_a5_nocme_20261127`, `confianza_sin_forward_20261127`, `supercartera_v3_20261127` y `cartera_operativa_20261127`;
  - la Espiral, fases 1–3;
  - el meta-simulador (M0–M5, V2);
  - las auditorías cruzadas (`auditoria_claude_20261128/`).

## 1. Lo que el mes enseñó y obliga a cambiar el método
Cada lección es una regla del método (§2), no un comentario:
1. **Lo elegido entre muchas variantes con poca muestra no conserva nada.** La contracción empírica del embudo da b −0,26 en 1.704 pistas.
   Las reglas de footprint y zonas de las carteras v2/v3/v4 no tenían señal ni bruta en 18 años de M1. **Regla: la muestra usada para
   elegir no cuenta como evidencia.**
2. **El «antes no, ahora sí» era fricción relativa, no régimen.** La fricción sobre el ATR en NQ bajó de 0,045 a 0,006. **Regla: medir en
   neto con costo representativo (K34, K65) y en la época que importa.**
3. **Lo publicado decae, pero no se apaga.** Carril 2 conserva el 58 % fuera de EE. UU., Sharpe 0,24 desde 2009. Pre-FOMC después de
   2015 da t 0,68. **Regla: las muestras de otra época u otro mercado entran con una heterogeneidad declarada (h), no como si fueran el
   objetivo.**
4. **Exposición no es timing.** El motor parecía «el edge» contra un nulo de signo, y la mitad era beta. **Regla: una prima conocida ex
   ante entra en el prior (mu0 > 0), no como descubrimiento.**
5. **La N que diluye es la de mecanismos distintos.** Sumar intradía de lo mismo duplica la caída; el motor empeora con más de 25
   estrategias. **Regla: la cartera se arma con la matriz de correlación, y las correlaciones no medidas se declaran.**
6. **Lo que vio el vendedor no tiene historia limpia.** T, R y Z de FundedSync se confirman sólo con el forward. **Regla: una candidata sin
   muestra limpia queda en su prior, y si la duda es «real o ajuste», el prior es una mezcla.**
7. **Los simuladores de cuenta sin calibrar no son evidencia (K28, K57).** **Regla: la unidad es el Sharpe neto por pata; las cuentas se
   tratan como vehículos, no como evidencia.**

## 2. Método: un libro de evidencia y cuatro pasos
1. **Unidad común:** el Sharpe anual neto esperado en vivo, por pata a riesgo unitario. Todo resultado del repo (R por operación, USD por
   mes, t) se lleva a esa unidad con sus meses.
2. **Libro de evidencia** (`LIBRO_EVIDENCIA.json`). Por candidata:
   - el mecanismo y dónde se ejecuta;
   - el prior, con su porqué;
   - cada muestra, rotulada `seleccion` (no entra) o limpia (holdout, pre-muestra, transferencia, post-publicación, réplica, forward),
     con su heterogeneidad h;
   - las pruebas pendientes;
   - las correlaciones medidas y las no medidas, cada una con su fuente.
3. **Posterior.** Para cada muestra limpia, y_i ~ N(θ, 12/meses_i + h_i²). El prior es normal, o una mezcla «real o ajuste» cuando la
   pregunta es binaria. Se publican la media, el desvío, P(>0), P(>0,3) y el cuantil 20 %.
4. **Vías.** Una vía es una cartera por lugar de ejecución: personal swing, perpetuos cripto, prop intradía, FTMO o BYMA.
   - Pesos de riesgo: w ∝ C⁻¹ μ, sin cortos.
   - La incertidumbre de la cartera supone errores de los posteriores correlacionados 0,3 (decaimiento y riesgo de modelo comunes).
   - Tamaño: medio Kelly sobre el cuantil 20 %, con tope en 10 % de volatilidad anual. Ese tope existe porque el modelo normal no ve
     gaps ni colas.
5. **Valor de la información.** Para cada prueba pendiente se calculan la probabilidad de confirmar (potencia integrada sobre el
   posterior) y cuánto baja el desvío. Se elige qué hacer después por esa reducción, no por intuición.

**Cómo se mantiene:** cada resultado nuevo (forward, apertura, transferencia) agrega una línea al libro y se vuelve a correr la
herramienta. Así se unifica y se actualiza todo en el mismo marco.

## 3. Resultado: qué tan rentable y con cuánta confianza (de `TABLAS.md`)
| Candidata | Media del Sharpe en vivo | P(>0) | Cuantil 20 % | De dónde sale la confianza |
|---|---|---|---|---|
| **Carril 2** | **0,47** | **0,98** | **0,27** | HOLDOUT A5 de 63 m (1,06) más la transferencia desde 2009 (0,24) |
| CM4 (cripto) | 0,54 | 0,91 | 0,21 | Spot 2018–2020 no mirado (1,49); holdout de 18 m sellado |
| OFI (cripto) | 0,49 | 0,91 | 0,19 | HOLDOUT A5 de 18 m más spot no mirado |
| Motor V2 | 0,37 | 0,89 | 0,12 | Walk-forward de 16 orígenes; EF2, con h alto |
| Macro RP | 0,33 | 0,91 | 0,12 | Prima conocida más HOLDOUT A5 de 63 m (0,38) |
| MVC1 (tendencia no-equity) | 0,24 | 0,85 | 0,04 | Prima conocida más una hipótesis pre-registrada parecida |
| NQ T+R (FundedSync) | 0,42 | 0,67 | −0,08 | Sólo el prior «real o ajuste» (0,35 real); la decide el forward |
| Pre-FOMC, RQ5, SOM+Franklin, Cripto v3 | 0,13–0,15 | 0,6–0,7 | < 0 | Débiles o redundantes |
| FXF3 | 0,00 | 0,50 | −0,25 | Sin muestra limpia |
| Bonos GD30/AL30 | −0,16 | 0,36 | −0,54 | Sólo 11 meses de réplica en contra; falta dato |

| Vía (lugar de ejecución) | Sharpe esperado | P(>0) | Cuantil 20 % | Rango en las 4 sensibilidades | Retorno esperado al 10 % de vol |
|---|---|---|---|---|---|
| **E. Capital propio: swing más cripto** | **0,92** | **0,98** | **0,54** | ver §9 | **≈ 9 %/año** |
| A. Swing personal (Carril 2, Macro, Pre-FOMC, motor) | 0,68 | 0,96 | 0,37 | ver §9 | ≈ 7 %/año |
| A0. Swing personal sin el motor | 0,59 | 0,96 | 0,31 | ver §9 | ≈ 6 %/año |
| B. Perpetuos cripto (CM4 + OFI) | 0,61 | 0,95 | 0,30 | 0,51–0,61 | ≈ 6 %/año |
| D. FTMO swing (Carril 2 + Pre-FOMC) | 0,50 | 0,97 | 0,27 | 0,45–0,56 | ≈ 5 %/año |
| C. Prop intradía (NQ T+R + RQ5) | 0,48 | 0,76 | −0,08 | 0,26–0,48 | Kelly 0: es una opción, no capital |
| F. Bonos AR | — | — | — | — | Sin datos |

**Lectura:** la mejor combinación de rentabilidad y confianza no está en ninguna estrategia sola. Sale de **sumar mecanismos
independientes con evidencia limpia**: Carril 2, las primas no-equity y la cripto de flujo (correlaciones −0,15 a 0,2). Juntas suben el
Sharpe esperado de 0,47 a 0,96 y el cuantil 20 % de 0,27 a 0,57, y el resultado se sostiene en las cuatro sensibilidades
(números con las correlaciones medidas, §8).

## 4. Las vías, en orden
### Vía 1: núcleo confirmado (más confianza, empezar acá)
- **Qué:** Carril 2 sellado (16 pares) más Macro RP, con MVC1 y Pre-FOMC chicos. Pesos de riesgo ≈ 0,36 / 0,26 / 0,18 / 0,17.
- **Dónde:** cuenta propia en ETF o CFD. Con menos de 150K no conviene usar micros CME: el stop de 1 MNQ es de 1.347 USD
  (`cartera_operativa` §1).
- **Tamaño:** 10 % de vol anual; el retorno esperado es ≈ 6 %/año, con P(>0) en un año ≈ 0,73. Escalar hacia el medio Kelly (≈ 17 %) sólo
  después de 12 meses de forward dentro de la banda de su e-proceso.
- **Por qué primero:** es la única pata confirmada en un holdout sellado, se transfiere a 8 índices y le gana a su placebo. Su posterior casi
  no depende del prior (peso del dato 0,77).

### Vía 2: sumar la cripto de flujo (más rentabilidad con confianza parecida)
- **Qué:** CM4 + OFI en perpetuos USDT-M de Binance (≈ 0,56 / 0,44 del riesgo cripto).
- **Correlación con la vía 1:** ≈ −0,1. Por eso la cartera E pasa a 0,89.
- **Riesgo propio:** es la vía más sensible a la heterogeneidad: con h al doble cae a 0,51. Pocos meses (32 + 18) y una sola plataforma.
- **Tamaño:** como piloto, ≈ 1/3 del riesgo de la vía 1, hasta tener 12 meses de forward o la apertura del holdout de CM4.
- **Cripto v3 no entra:** está correlacionada 0,42 con CM4 y su media es 0,13.

### Vía 3: la cartera E completa (la mayor rentabilidad con confianza alta)
- **Qué:** vía 1 + vía 2 en capital propio, con el motor V2 en peso mínimo hasta confirmarlo.
- **Números:** Sharpe esperado 0,96, P(>0) 0,98, cuantil 20 % 0,57. Al 10 % de vol, ≈ 10 %/año. Si se acepta el medio Kelly sobre el
  cuantil 20 % (≈ 29 % de vol), ≈ 27 %/año, con caídas proporcionales; no se recomienda antes del forward.
- **Escala:** el retorno escala con el capital y la vol elegida, no con más estrategias.

### Vía 4: opción convexa en prop intradía (NQ T+R)
- **Qué es:** la ventaja de T+R es bimodal: real (Sharpe ≈ 1,2) o ajuste del vendedor (≈ 0). Con capital propio, el medio Kelly da 0.
- **Por qué igual vale la pena:** una evaluación prop es una opción de pérdida acotada (el fee) sobre que sea real. Esa forma de riesgo es
  la que corresponde a esta incertidumbre.
- **Tamaño:** una cuenta, 1–2 micros por estrategia (`F-PROP-UN-MICRO-MINIMO-SUMAR-RESTA`), sin escalar. Los números por cuenta de
  `cartera_operativa` no son evidencia hasta calibrar los simuladores (K28).
- **La decide el forward:** si es real, ≈ 42 meses hasta P(>0) ≥ 0,95 con este prior escéptico; el e-proceso vigente, con el efecto de
  desarrollo, ≈ 13–15. Lo que la acelera es la **subida semanal del M1 de NT8**.
- **No sumar** RQ5, SOM ni Franklin para «diversificar»: alargan la confirmación (ESTADO_DEL_EDGE §1).

### Vía 5: FTMO swing con Carril 2 (CFD)
- **Números:** Sharpe 0,50 y P(>0) 0,97. Es la vía 1 sin las primas en ETF.
- **Antes de comprar la cuenta:** calibrar `simular_ftmo` (K28). El riesgo propio de la cuenta es el DLL contra el mínimo intradía de
  posiciones de varios días (peor día MTM −17,8 wR).

### No son vías hoy
- **Bonos GD30/AL30:** falta el dato. La grabación de 3 meses casi no mueve el posterior (2 %); el intradía histórico, 9 %.
- **FXF3:** sin muestra limpia.
- **Reglas del embudo** (footprint, zonas, CVGAP): expectativa ≈ 0 (VEREDICTO_M1).
- **RQ5, SOM y Franklin solas:** la señal bruta es real, pero el neto es chico.

## 5. Qué hacer ahora, ordenado por valor de la información
Ninguna prueba pendiente tiene, sola, probabilidad de confirmar mayor que 0,26. **La confianza ya no va a venir de una prueba suelta,
sino de juntar evidencias en el libro.** Orden recomendado:
1. **Sin costo y sin pruebas:** medir las correlaciones que hoy son supuestos:
   - motor contra Carril 2 y Macro (0,4 y 0,3 supuestas);
   - CM4 contra Carril 2.
   Con series DESC+REP ya existentes alcanza. Si el motor resulta muy correlacionado, su peso queda en ≈ 0 (sensibilidad «motor_corr_0,8»).
2. **Motor V2:** pre-registrar la apertura de su HOLDOUT A5 (63 m) en modo exploratorio (regla de Nico del 2026-11-08), combinando por
   Stouffer con la probabilidad de desarrollo declarada antes.
   - Es la prueba con más reducción de incertidumbre (18 %) y más probabilidad de confirmar (0,26).
   - Plan de potencia antes (K27).
3. **CM4:** apertura de su HOLDOUT A5 de 18 m, con plan de potencia (probabilidad de confirmar 0,19). K27 la bloquea si se exige potencia
   0,8 sola. La salida es una apertura conjunta pre-registrada con MVC1 (0,16) y FXF3, combinada por Stouffer, como se hizo el 27-nov.
4. **Forward de la cartera E en papel desde ya:** detecta decaimiento. Con 12 meses tiene potencia 0,23, y la confianza viene del holdout.
5. **Subida semanal del M1 de NT8 (o USATECH):** es lo único que hace avanzar la vía 4.
6. **Calibrar los simuladores de cuenta (K28):** sin eso no se elige entre FTMO, Lucid y cuenta propia con números.

## 6. Qué cambiaría el rumbo
| Hecho nuevo | Efecto en el libro | Decisión |
|---|---|---|
| Carril 2 en forward debajo de la banda de su e-proceso | La media baja | Vía 1 a la mitad del riesgo; las primas pasan a núcleo |
| El holdout de CM4 da ≤ 0 | La media de CM4 baja a ≈ 0,2 | Vía 2 queda sólo con OFI, a 1/2 del riesgo |
| El holdout del motor confirma (Stouffer p < 0,05) | La media del motor sube a ≈ 0,5 | El motor entra a la vía 1 con el peso que dé C⁻¹μ |
| El forward de T+R cruza e ≥ 20 | La mezcla pasa a «real» | Vía 4 escala de cuentas, no de micros por cuenta |
| El forward de T+R cae por su corte de caída | La mezcla pasa a «ajuste» | Se cierra la vía 4 |
| 3 meses de bonos grabados con banda muerta y costo real positivos | Primera evidencia limpia | Medir con el costo de rueda; recién después, dinero |

## 7. Límites (auditar esto primero)
- **Supuestos declarados:**
  - los priors y las heterogeneidades h son juicio, y su porqué está en el libro;
  - las correlaciones marcadas «NO MEDIDA» son supuestos;
  - la sensibilidad (§4 de TABLAS) muestra que las vías 1, 2 y 3 no cambian de orden con supuestos más duros.
- **Error del Sharpe:** se usa 12/meses (iid). La autocorrelación y las colas gruesas lo agrandan, y por eso el tope de vol.
- **Motor V2:** usa precios de Yahoo bajados el 2026-11-29, que pueden diferir de la copia de Antigravity, y una regla elegida en parte
  después de mirar (h 0,35).
- **Cripto:** el tamaño mínimo por cohorte (`MIN_NOTIONAL`) exige ≈ 2.500–3.500 USD (`cartera_operativa`).
- **Rendimientos:** los % por año son medianas a 10 % de vol, no promesas. La pérdida en un año malo con Sharpe 0,9 al 10 % de vol puede
  pasar el −10 %.

Aporte al referente: une un mes de mediciones en una sola escala (Sharpe neto en vivo con incertidumbre) y deja la cartera de mecanismos
independientes con evidencia limpia (Carril 2, primas no-equity y cripto de flujo) como la vía de mayor rentabilidad con mayor
confianza (Sharpe ≈ 0,9, P(>0) 0,98). También deja el orden de las próximas pruebas por valor de la información.

## 8. Actualización 2026-11-29: correlaciones medidas y pre-registro del motor
- **Correlaciones medidas** (`tools/correlaciones_vias_20261129.py`, `CORRELACIONES.json`): meses DESC+REP solamente. La serie del motor se
  reconstruyó y reproduce el V2 publicado (0,853 / 0,585).

  | Par | Supuesto | Medido (IC90) | Meses |
  |---|---|---|---|
  | Motor V2 – Carril 2 | 0,4 | **−0,09** [−0,22; 0,05] | 144 |
  | Motor V2 – Macro RP | 0,3 | **0,02** [−0,12; 0,15] | 144 |
  | Motor V2 – MVC1 | 0,3 | **0,49** [0,38; 0,59] | 144 |
  | CM4 – Carril 2 | 0 | **−0,01** [−0,24; 0,23] | 51 |
  | Carril 2 – Macro RP | 0,2 | 0,04 [−0,08; 0,16] | 186 |
  | NQ T+R+Z+V – Macro RP | 0 | 0,34 [0,12; 0,53] | 51 |
  | NQ T+R+Z+V – CM4 | 0 | −0,34 [−0,53; −0,11] | 51 |

- **Efecto:**
  - El motor es casi ortogonal a Carril 2 y a las primas. En la vía swing pasa de peso 0,05 a 0,25 y sube el Sharpe de la vía de 0,62
    a 0,73.
  - MVC1 queda casi redundante con el motor.
  - La cartera de capital propio sube de 0,89 a 0,96.
  - La sensibilidad más desfavorable para el motor (correlación 0,8) baja la vía A a 0,64: sigue por encima de la A0.
- **Pre-registro de la apertura del motor:** `metasimu_v2_holdout_20261129/PREREGISTRO.md`.
  - **Bloqueado por K27:** potencia 0,22–0,55 con 51 meses, que no crecen.
  - **Hallazgo del ensayo:** un tercio del total y la mitad del timing del motor vienen de reglas de la familia de Carril 2 (D7, TOM,
    TT, IBS) aplicadas a otros activos. Sin ellas, en DESC+REP: total 0,55 y timing 0,31.
  - La correlación mensual baja no implica independencia de mecanismo. Por eso la apertura publica el motor sin esas reglas y el residuo
    contra Carril 2.

## 9. Actualización 2026-11-29 (tarde): apertura del motor, K66 y carteras para aplicar ya
- **Motor V2:** confirmado en su HOLDOUT A5 (Sharpe 0,84, t 1,73, en exceso de caja; `metasimu_v2_holdout_20261129/RESULTADO.md`).
  - Regenerado cada 12 meses rinde ≈ 0,6 desde cualquier año; congelado decae en ≈ 9 años.
  - En el libro: posterior 0,34 (P(>0) 0,86).
- **K66:** las mediciones en ETF sin restar la tasa estaban infladas. Macro RP, MVC1 y FXF3 llevan una quita declarada de 0,2 hasta
  remedirlas.
- **Vías con el libro v3:**
  - E (capital propio con cripto): **0,92** (P(>0) 0,98, q20 0,54);
  - A (swing sin cripto): 0,68;
  - A0 (sin motor): 0,59.

### Carteras para aplicar ya
Operar con dinero real lo decide Nico.

| Cuenta | Qué va | Riesgo (fracción del presupuesto de vol) | Tamaño | Sharpe esperado (P>0) |
|---|---|---|---|---|
| **Propia, con cripto** (vía E) | Carril 2 sellado · CM4 + OFI · Macro RP · motor V2 · Pre-FOMC | 0,27 · 0,36 · 0,12 · 0,10 · 0,10 (resto MVC1/FXF3) | 10 % de vol anual; empezar a la mitad (5 %) los primeros 6 meses | 0,92 (0,98) |
| **Propia, sin cripto** (vía A) | Carril 2 · motor V2 · Macro RP · Pre-FOMC | 0,36 · 0,27 · 0,20 · 0,15 | Ídem | 0,68 (0,96) |
| **FTMO swing (CFD)** | Carril 2 (+ Pre-FOMC) | 0,77 · 0,23 | Antes calibrar `simular_ftmo` (K28) | 0,50 (0,97) |
| **Prop intradía (Lucid 150K)** | NQ T+R | 1–2 micros por estrategia | Opción convexa; la decide el forward | 0,48 (0,76) |
| **Binance perpetuos** | CM4 + OFI | 0,56 · 0,44 | Mínimo ≈ USD 2.500–3.500 | 0,61 (0,95) |

**Cómo ejecutar cada pata:**
- **Carril 2:** micros CME con 150K o más; si no, ETF o CFD (`cartera_operativa_20261127`).
- **Motor V2:** la cartera del origen 2026 (§3 de su RESULTADO) en futuros, que dan el exceso de caja automáticamente.
  - Tasas cortas: ZT o micro 2 años.
  - Fin de mes en bonos: ZT/ZF.
  - Yen: MJY o 6J.
  - Tecnología: MNQ.
  - Se regenera el 2027-01-01.
- **Macro RP:** ETF.
- **Pre-FOMC:** ES/MES el día del comunicado.

**Frenos (de `cartera_operativa`):** reducir a la mitad con −10 % de caída y pausar con −15 %. Seguir cada pata en papel con su e-proceso.

**Antes de operar la pata del motor:** verificar SHY con una serie de retorno total independiente (§4 de su RESULTADO) y decidir si la
regeneración de 2027 usa datos del TERMINAL.
