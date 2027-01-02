# Cuentas y rotación: la fuente única

Vigente desde: 2026-12-25. Estado: EXPLORACIÓN (sólo DESC). El dinero real lo decide Nico.

**Qué cuenta existe y con qué reglas:** `config/propfirms/canon_cuentas.json` (139 fichas: futuros, CFD, cripto, capital propio y capital ajeno). Cada ficha dice si se leyó en la página oficial, si viene de terceros o si es vieja.
**Con qué se calcula:** `python -m edgelab cuenta` (saldo fijo) y `config/propfirms/cuentas_saldo_fijo.json`. La rotación (varias cuentas, recompra, retiro) está en las dos carpetas de estudio.
**Estudios:** `docs/research/canon_props_intradia_20261225/` y `docs/research/canon_swing_20261225/`. Reemplazan, para precios y reglas, a los `catalogo_*.json` y a los informes de noviembre y diciembre.

## Qué va en cada lugar
| Estrategia | Dónde | Por qué |
|---|---|---|
| T+R+Z; o, sólo con reglas propias, ORB de NQ | Lucid Flex 50K, 1 micro de cada una | Es el único plan que da cerca de cero sin ventaja y no pide mensualidad |
| CRIPTO_COMBO **sola** | HyroTrader un paso, **una sola cuenta**, 12 % de volatilidad | Rinde bastante más por dólar que en propio. Al 15 % sus peores días tocan el límite diario |
| T+R+Z, segunda opción | FundedNext Stellar 2-Step de 15K o 25K, **una sola**, a mano, 0,05 a 0,07 lotes de NDX100 por regla cada 10K (es CFD: 1 lote = 10 USD el punto, 0,20 lotes = 1 MNQ) | Pérdida fija y precio bajo, pero fondeada no deja operar lo mismo en otra cuenta. Falta ver el spread de la apertura (`docs/research/fundednext_stellar_20261228/`) |
| T+R+Z en FTMO | Todavía no | Falta comparar el robot de MT5 en demo |
| IBS_US2 y PÁNICO | Capital propio | En pruebas de fondeo pierden 8 de cada 10 veces a mitad de ventaja |
| TEMPORADA_INTL4 | ETF en capital propio | El costo del CFD supera lo que rinde |

## Por bolsillo, a MITAD de la ventaja medida
Futuros intradía, Lucid Flex 50K, a 12 meses:

| Bolsillo | Cuentas | Neto medio (mediana) | Pierde | Sin ventaja, medio |
|---:|---:|---:|---:|---:|
| 200 | 1 | 760 (−195) | 0,66 | +15 |
| 500 | 1 | 1.164 (407) | 0,39 | 0 |
| 1.000 | 2 | 2.329 (813) | 0,39 | 0 |
| 2.500 | 5 | 5.822 (2.033) | 0,39 | −2 |
| 5.000 | 10 | 9.131 (5.018) | 0,32 | −632 |

Cripto, HyroTrader un paso, a 24 meses (con 200 USD, plan Core y COMBO sola):

| Bolsillo | Cuenta | COMBO + RUPTURA: medio (mediana), pierde | COMBO sola: medio, pierde | Sin ventaja, medio |
|---:|---:|---:|---:|---:|
| 200 | 10K Core | | 590, 0,26 | +173 |
| 500 | 10K | 1.578 (1.466), 0,11 | 823, 0,32 | +323 |
| 1.000 | 25K | 3.981 (3.706), 0,11 | 2.116, 0,31 | +871 |
| 2.500 | 50K | 8.240 (7.582), 0,06 | 4.849, 0,22 | +2.046 |
| 5.000 | 100K | 16.856 (15.414), 0,06 | 10.415, 0,19 | +4.871 |

**Corrección del mismo día:** RUPTURA_NY no se repitió en datos que no la eligieron (BTC y ETH 2013–2019: −3 pb netos). No hay que contar con la columna del medio. El 2027-01-02 se leyó en REP y HOLDOUT: +8,3 pb netos (p 0,24), cero en HOLDOUT, y su cifra de DESC estaba inflada (K88). Queda afuera de la cuenta. Cuenta de 10K, 500 USD, 24 meses, COMBO a mitad (cálculo aparte):

| Cartera | Medio (mediana) | Pierde |
|---|---:|---:|
| COMBO sola, 15 % de volatilidad | 940 (780) | 0,31 |
| **COMBO sola, 12 %** | **1.040 (858)** | **0,20** |
| COMBO sola, 10 % | 797 (601) | 0,25 |
| COMBO + RUPTURA a un cuarto, 15 % | 1.459 (1.332) | 0,17 |
| COMBO + RUPTURA sin ventaja, 15 % | 1.192 (1.016) | 0,21 |

El 12 % se eligió entre cuatro tamaños ya mirados; lo respalda el motivo: al 15 % hay dos días con mínimo de −4,2 %, contra un límite de −4 %. RUPTURA ayuda sobre todo porque achica el peso de COMBO.

**Cuidado con la segunda tabla:** da ganancia media aun sin ventaja, por la forma de las reglas. Esa parte depende de que la firma pague siempre. Si cierra al mes 9, el caso de 500 USD baja de 1.578 a 352.

## Quemar más o quemar menos
- **Futuros (Lucid):** reservar 5 pruebas por cuenta simultánea. De 1 a 5, la chance de perder baja de 0,77 a 0,36. De 6 a 8 suma unos 90 USD. Después no suma nada.
- **Quemar por operar más grande es peor:** de 1 a 2 micros, la chance de perder pasa de 0,40 a 0,78.
- **Ir demasiado despacio también pierde:** en FTMO, con 0,4 % por operación casi no se quema nada y pierde 0,44; con 0,75 a 1 % se queman unas 3 a 6 cuentas en dos años y pierde cerca de 0,15.
- **Varias cuentas con lo mismo no reparten riesgo:** multiplican el monto. Diez juntas con 1.000 USD pierden 0,47; tres, 0,14.
- **Retiro:** apenas se puede. Recompra: enseguida, con tope de reserva. En FTMO, sumar una cuenta por cada cobro.

## Verificación aparte (2026-12-25)
Dos simuladores escritos de nuevo, sin importar los de los estudios:
| Caso | Estudio | Cálculo aparte |
|---|---:|---:|
| Lucid, 500 USD, mitad: medio y pierde | 1.164 y 0,39 | 1.291 y 0,40 |
| Lucid, sin ventaja | 0 y 0,77 | 44 y 0,75 |
| Hyro COMBO + RUPTURA, 500 USD, mitad | 1.578 y 0,11 | 1.639 y 0,13 |
| Hyro, sin ventaja | 323 y 0,49 | 372 y 0,48 |
| Hyro, cierra al mes 9 | 352 | 401 |

## Antes de comprar algo
1. Los precios de Lucid son de terceros: mirarlos en la página de compra. A precio de lista la chance de perder sube a cerca de 0,5.
2. T, R y Z vienen de un producto comercial: preguntar por escrito a la firma si acepta ese robot.
3. Nunca dos cuentas en contra, ni con el mismo COMBO en dos cuentas Hyro.
4. FTMO desaprueba comprar y quemar muchas cuentas.
5. Desde el 15-dic Topstep vende a altas nuevas de Argentina sólo los Challenges.
