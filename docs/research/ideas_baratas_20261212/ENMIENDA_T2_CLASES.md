# Enmienda a la tanda T2: canastas por regla × clase de activo (2026-12-12, antes de medir)

Estado: ENMIENDA AL PRE-REGISTRO (PREREGISTRO_T2.md). Nada medido todavía.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Por qué
El banco de tenencias (PR 218) mostró que, para tenencias multi-día fuera de índices, la cadena vigente no confirma nada y sólo E0
confirma, y sólo con la regla prespecificada probada en todos los contratos de la clase (canasta de clase, 0,12–0,24 desvíos, 0–4 %
de falsos). Medir la tanda 2 por regla × mercado deja celdas que nunca podrían confirmarse y multiplica pruebas correlacionadas.

## Qué cambia
- La unidad de prueba pasa a ser la canasta regla × clase × tenencia, con TODOS los contratos de la clase y peso igual:
  metales = GC, SI, HG; energía = CL, NG; yen = USDJPY, EURJPY, AUDJPY, GBPJPY; Europa = DAX, CAC 40. Las reglas de apertura siguen
  fuera de Europa. Las cuatro reglas que la tanda 1 ya tiene con 5 sesiones por mercado entran a su canasta de 5 sesiones (las celdas
  por mercado de la tanda 1 quedan como componentes, no como pruebas aparte).
- La puerta de costo se aplica a la canasta: bruto achicado ≥ 2 × costo medio de sus contratos (HG y NG suben el costo de metales y
  energía).
- La regla de cada celda, los datos, el filtro DESC/REP dentro de Kaggle, K68 y la salida `cartera_debil_uso.Medida` no cambian; la
  canasta suma las operaciones de sus contratos por día.

## Cuántas pruebas quedan
- Canastas declaradas: 78 (7 reglas × 4 clases × 3 tenencias, menos las aperturas en Europa).
- Pasan la puerta de costo: 29, en 16 pares regla × clase (Europa 13, yen 11, metales 4, energía 1; 10 sesiones 16, 5
  sesiones 9, 3 sesiones 4).
- El contador global no baja (es de sólo agregar): `IDEAS_BARATAS_T2_20261212` queda en 72 como cota superior y la tanda 1 en 40. Las
  pruebas efectivas de esta enmienda son 29 canastas más las 20 celdas del lote A de la tanda 1.

## Canastas que pasan la puerta

| Canasta | Contratos | Bruto achicado | Costo medio |
|---|---|---|---|
| `ESTIRADO_REV_K10__METALES` | GC, SI, HG | 0.017 | 0.0072 |
| `ESTIRADO_REV_K5__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.017 | 0.0075 |
| `ESTIRADO_REV_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.017 | 0.0053 |
| `ESTIRADO_REV_K3__EUROPA` | DAX, CAC | 0.017 | 0.0065 |
| `ESTIRADO_REV_K5__EUROPA` | DAX, CAC | 0.017 | 0.0050 |
| `ESTIRADO_REV_K10__EUROPA` | DAX, CAC | 0.017 | 0.0036 |
| `RACHA_REV_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.013 | 0.0053 |
| `RACHA_REV_K5__EUROPA` | DAX, CAC | 0.013 | 0.0050 |
| `RACHA_REV_K10__EUROPA` | DAX, CAC | 0.013 | 0.0036 |
| `EXTREMO10_TEND_K10__METALES` | GC, SI, HG | 0.017 | 0.0072 |
| `EXTREMO10_TEND_K5__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.017 | 0.0075 |
| `EXTREMO10_TEND_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.017 | 0.0053 |
| `EXTREMO10_TEND_K3__EUROPA` | DAX, CAC | 0.017 | 0.0065 |
| `EXTREMO10_TEND_K5__EUROPA` | DAX, CAC | 0.017 | 0.0050 |
| `EXTREMO10_TEND_K10__EUROPA` | DAX, CAC | 0.017 | 0.0036 |
| `SHOCK_REV_K5__METALES` | GC, SI, HG | 0.025 | 0.0101 |
| `SHOCK_REV_K10__METALES` | GC, SI, HG | 0.025 | 0.0072 |
| `SHOCK_REV_K10__ENERGIA` | CL, NG | 0.025 | 0.0094 |
| `SHOCK_REV_K3__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.025 | 0.0097 |
| `SHOCK_REV_K5__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.025 | 0.0075 |
| `SHOCK_REV_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.025 | 0.0053 |
| `SHOCK_REV_K3__EUROPA` | DAX, CAC | 0.025 | 0.0065 |
| `SHOCK_REV_K5__EUROPA` | DAX, CAC | 0.025 | 0.0050 |
| `SHOCK_REV_K10__EUROPA` | DAX, CAC | 0.025 | 0.0036 |
| `CIERRE_EXTREMO_CONT_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.013 | 0.0053 |
| `CIERRE_EXTREMO_CONT_K5__EUROPA` | DAX, CAC | 0.013 | 0.0050 |
| `CIERRE_EXTREMO_CONT_K10__EUROPA` | DAX, CAC | 0.013 | 0.0036 |
| `GAP_CONT_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.013 | 0.0053 |
| `FUERA_RANGO_CONT_K10__YEN` | USDJPY, EURJPY, AUDJPY, GBPJPY | 0.013 | 0.0053 |
