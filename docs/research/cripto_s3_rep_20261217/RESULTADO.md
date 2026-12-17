# S3 (rebote tras liquidación, cripto 1 h) en la réplica ampliada (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CRIPTO_S3_REP_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/kaggle_cripto_s3_rep_20261217.py`.

**Veredicto: NO_REPLICA: P1 da t −0,62 (p una cola 0,732) contra el umbral 1,2816, y el bruto no cubre el costo. P2 (aporte al combo) no se prueba por secuencia fija.**

Lectura en dos preguntas: ¿gana? No. En 802 eventos y 19 meses, bruto −0,06 pb, costo 17,0 pb, neto −17,06 pb por evento. En DESC había dado bruto 44,2 y neto 29,9 pb. ¿De dónde? De nada atribuible a la señal: el bruto queda por debajo del placebo de momento (11,58 pb, misma moneda y hora sin señal). Por tramo, 2020 repite el DESC (bruto 50,57 pb, t 0,93) y 2021–2026 lo invierte (bruto −42,77 pb, t −1,33).

## Réplica ampliada, pb por evento
| Tramo | Eventos | Meses | Bruto | Costo | Neto | t diario | Meses + |
|---|---|---|---|---|---|---|---|
| 2020 (DESC+REP, no visto por S3) | 367 | 7 | 50,57 | 20,43 | 30,14 | 0,93 | 0,57 |
| REP 2021–2026 | 435 | 12 | −42,77 | 14,1 | −56,87 | −1,33 | 0,5 |
| Total | 802 | 19 | −0,06 | 17,0 | −17,06 | −0,62 | 0,53 |

## Qué se aprendió
- Lo que se cobraba en DESC no aparece en los meses de réplica 2021–2026: el rebote de 6 h tras la caída de 4 desvíos se vuelve pérdida.
- 2020 sí rebota, pero con 7 meses, 79 % de la ganancia en dos meses y una sola moneda en marzo: no alcanza para sostener la pista.
- La potencia declarada era 0,28; aun así el signo en la réplica 2021–2026 es contrario, no sólo débil.

## Límites
- Costo binance_taker modelado (no medido por evento); el resultado es negativo ya en bruto, así que no depende del costo.
- P2 no se midió: la pregunta de canasta queda sin responder porque S3 no pasó primero.

## Sin medir
- Aporte de S3 al CRIPTO_COMBO (P2): no se midió por secuencia fija.

Frecuencia: 42,2 eventos por mes en la réplica ampliada.
Diagnóstico de grilla: regla congelada del DESC, cero perillas.
K68: no aplica — perpetuos cripto, sin empalme de vencimientos.
