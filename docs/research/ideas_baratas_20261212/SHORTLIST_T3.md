# Ideas baratas, tanda T3 — cripto de serie de tiempo, calendario y eventos (2026-12-12)

Estado: LISTA PRE-REGISTRADA (ver PREREGISTRO_T3.md). Nada medido todavía.

Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando». Cripto es la primera vía del ranking de monetización (cuenta propia) y casi
no correlaciona con los futuros de las tandas 1 y 2; el libro ya cubre la sección cruzada cripto, así que esta tanda prueba sólo ideas
de serie de tiempo, calendario y eventos. Definición congelada: `edgelab/generador_prior/ideas_baratas_t3.py`.

## Cuentas
- Declaradas 64 celdas: 19 de calendario y evento (lote A3) y 45 que llevan 5 reglas de la tanda 2 a mayores, 10 alts y el par
  ETH/BTC con tenencias de 3, 5 y 10 días (lote B3).
- Pasan la puerta de 2 × costo 3, todas del lote A3. Prior sumado 0,26 ideas reales esperadas; ninguna confirmable (β 0,045–0,105).
- Con las tres tandas: 115 celdas pre-registradas (40 + 72 + 3).

## Lista (3 celdas)

| # | Celda | Canasta | Bruto | Costo | Eventos/mes | Neto/mes | π | Familia de correlación |
|---|---|---|---|---|---|---|---|---|
| 1 | `CME_HUECO_K3__MAYORES` | BTC y ETH | 0.111 | 0.039 | 1.5 | 0.109 | 0.06 | cripto/MAYORES/cme |
| 2 | `LISTADO_CORTO_K20__NUEVOS` | listados nuevos contra BTC | 0.084 | 0.019 | 0.7 | 0.046 | 0.10 | cripto/NUEVOS/listado |
| 3 | `LISTADO_CORTO_K10__NUEVOS` | listados nuevos contra BTC | 0.084 | 0.026 | 0.7 | 0.040 | 0.10 | cripto/NUEVOS/listado |

Bruto y costo en desvíos del horizonte; las dos de listados son la misma idea con dos tenencias y la cartera débil se va a quedar con una.

## Lo que la puerta dice de cripto
La fricción de 20 a 50 pb ida y vuelta pesa en cripto igual que en futuros: con salida al día siguiente nada de calendario paga 2 × costo.
Las 45 reglas de precio del lote B3 fallan todas; para empatar haría falta sostener ≈ 39 días, que ya es horizonte de tendencia y el libro
lo tiene (F-CRIPTO-TENDENCIA-DECORRELACIONADA, F-DONCH-CRIPTO-M1, en seguimiento). Lo que pasa es lo que dura días y tiene un evento
claro: el hueco de CME y el corto de listados.

## Descartadas por costo antes de medir (61)
- Calendario: lunes largo, fin de semana con salida a 1 y 3 días, cambio de mes y antes del FOMC (mayores y alts), vencimiento de
  opciones de Deribit, sesión de Asia, BTC adelanta a las alts con 1 y 3 días y el hueco de CME con 1 día.
- FUNDING_PRE_LIQ__MAYORES (funding extremo antes de liquidaciones): costo 4 veces el bruto, y además roza la familia de funding que
  el libro ya descartó (F-CRIPTO-FUNDING-CARRY-PIT).
- Las 45 del lote B3.

## Por qué no hay ETFs
- Los ETF de bitcoin y ether al contado de EE. UU. tienen menos de 2 años de historia; no alcanzan para DESC y REP.
- Las ideas de calendario en ETF de índices, oro o bonos son las mismas que las tandas 1 y 2 ya midieron en sus futuros, con más
  correlación y no menos; sumarlas sólo agregaría pruebas sin agregar ideas.

## Cómo medirlas
El dataset `nicolasbuttaro/edgelab-cripto-pit-desarrollo` tiene meses reservados, así que nada se baja a la nube de Duet: el cuaderno
`tools/kaggle_ideas_t3_cripto.py DESC` arma un script autónomo que filtra los días DESC dentro de Kaggle antes de leer y verifica que no
quedó ninguna fila de otro bloque. Se probó con datos sintéticos (corre y cuenta eventos); falta correrlo en Kaggle sobre los datos
reales. Con REP se repite el mismo cuaderno con `REP` sólo después de reportar DESC.
