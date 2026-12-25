# Cuentas y rotación: la fuente única

Vigente desde: 2026-12-25. Estado: EXPLORACIÓN (sólo DESC). El dinero real lo decide Nico.

**Qué cuenta existe y con qué reglas:** `config/propfirms/canon_cuentas.json` (139 fichas: futuros, CFD, cripto, capital propio y capital ajeno). Cada ficha dice si se leyó en la página oficial, si viene de terceros o si es vieja.
**Con qué se calcula:** `python -m edgelab cuenta` (saldo fijo) y `config/propfirms/cuentas_saldo_fijo.json`. La rotación (varias cuentas, recompra, retiro) está en las dos carpetas de estudio.
**Estudios:** `docs/research/canon_props_intradia_20261225/` y `docs/research/canon_swing_20261225/`. Reemplazan, para precios y reglas, a los `catalogo_*.json` y a los informes de noviembre y diciembre.

## Qué va en cada lugar
| Estrategia | Dónde | Por qué |
|---|---|---|
| T+R+Z y ORB (intradía NQ) | Lucid Flex 50K, 1 micro de cada una | Es el único plan que da cerca de cero sin ventaja y no pide mensualidad |
| CRIPTO_COMBO (con RUPTURA_NY, que es pista) | HyroTrader un paso, **una sola cuenta**, 15 % de volatilidad | Rinde unas 10 veces más por dólar que en propio |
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
