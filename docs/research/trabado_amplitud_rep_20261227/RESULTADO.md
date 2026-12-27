# Trabado con amplitud en 13 futuros: replica en REP (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`TRABADO_AMPLITUD_REP_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/regla_fija.py`, `docs/research/trabado_amplitud_rep_20261227/leer.py`, `docs/research/trabado_amplitud_rep_20261227/verificar.py`.

**Veredicto: REPLICA según el criterio fijado: neto 0,069 R por operación en REP (p 0,0861; hacía falta 0,10 o menos) contra 0,0966 en DESC. LORD++, que pide 0,010937333410740489, no rechaza: no está confirmada.**

Lectura en dos preguntas: ¿gana? Sí, por poco margen: 1,1059 R por mes, Sharpe 0,79, entre −0,23 y 1,8. Sin las 10 mejores operaciones queda 0,0115 R. ¿De dónde? De las dos condiciones: las demás noches movidas de los mismos mercados dan −0,0887 R (p placebo 0,0025).

## Neto en R por operación; decide sólo la primera fila
| Corte | Ops | Neto | t | 5 min tarde | Costo adverso | Sin 10 mejores |
|---|---|---|---|---|---|---|
| **REP (decide)** | 561 | 0,069 | 1,34 | 0,0724 | 0,0431 | 0,0115 |
| DESC | 2.030 | 0,0966 | 3,32 | 0,0922 | 0,0692 | 0,0742 |
| REP, sólo oro | 69 | 0,0579 | 0,46 | 0,066 | 0,0375 | −0,2592 |
| DESC, sólo oro | 155 | 0,092 | 0,99 | 0,1043 | 0,0741 | −0,1131 |
| REP, sin oro | 492 | 0,0705 | 1,3 | 0,0733 | 0,0439 | 0,0063 |
| DESC, sin oro | 1.875 | 0,0969 | 3,21 | 0,0912 | 0,0688 | 0,0736 |
| REP, índices | 220 | 0,122 | 1,32 | 0,139 | 0,1015 | −0,0138 |
| REP, divisas | 110 | 0,134 | 1,31 | 0,119 | 0,1043 | −0,0611 |
| REP, metales | 156 | 0,0066 | 0,07 | 0,0132 | −0,0223 | −0,1409 |
| REP, energía | 75 | −0,052 | −0,46 | −0,0674 | −0,0817 | −0,3349 |
| REP, comprar | 303 | 0,0667 | 0,96 | 0,0859 | 0,0412 | −0,0146 |
| REP, vender | 258 | 0,0717 | 0,94 | 0,0567 | 0,0454 | −0,0517 |
| REP hasta 2015 | 174 | 0,1321 | 1,29 | 0,1259 | 0,103 | −0,0254 |
| REP 2016 a 2019 | 157 | −0,0247 | −0,26 | −0,0206 | −0,0583 | −0,1839 |
| REP desde 2020 | 230 | 0,0852 | 1,14 | 0,0949 | 0,067 | −0,0214 |
| REP, todas sin tope | 887 | 0,0508 | 1,05 | 0,0649 | 0,0254 | 0,0117 |
| REP, 3 o 4 condiciones | 136 | −0,0487 | −0,5 | −0,0234 | −0,0744 | −0,2161 |
| REP, 0 a 2 condiciones | 216 | 0,1393 | 1,82 | 0,1412 | 0,115 | 0,0146 |

## Qué se aprendió
- Oro y resto dan parecido: la ventaja no viene del oro. Con tan pocas operaciones el oro solo no permite decidir.
- Las cuatro condiciones se dieron vuelta en REP, igual que en las divisas al contado: el filtro se descarta.
- Ganan índices y divisas; metales queda en cero y energía pierde. Es descriptivo: no se quitan mercados mirando REP.
- El tramo 2016 a 2019 es flojo en DESC y negativo en REP. Desde 2020 gana en los dos.
- Rehecha con otro código, coincide en 561 de 561 operaciones, con la misma hora y lado y una diferencia máxima de 0,0 R.

## Límites
- Potencia declarada: 0,74 con el efecto de DESC y 0,38 con la mitad.
- La peor caída fue de −22,6 R en REP y −37,5 R en DESC: obliga a arriesgar poco por operación.
- El efecto depende de pocas operaciones grandes: sin las 10 mejores de REP casi desaparece.
- El costo es estimado, no medido con órdenes reales.

## Sin medir
- HOLDOUT (sellado).
- Operación en papel o en vivo.

Frecuencia: 16,03 operaciones por mes en REP y 16,64 en DESC, en unos 10 días por mes.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
