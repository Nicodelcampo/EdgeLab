# Salto o vela con balance: en REP y HOLDOUT no alcanza (resultado, 2026-12-27)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`SALTO_VELA_REP_HOLDOUT_20261227`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/regla_fija.py`, `docs/research/salto_vela_rep_holdout_20261227/leer.py`, `docs/research/salto_vela_rep_holdout_20261227/verificar.py`, `docs/research/salto_vela_rep_holdout_20261227/cuentas_nuevos.py`.

**Veredicto: NO_CONCLUYE: neto 0,0489 % por día en REP y HOLDOUT (p 0,2324) contra 0,2704 en DESC. Un minuto tarde queda 0,0082. LORD++ no rechaza. No se opera.**

Lectura en dos preguntas: ¿gana? Casi nada: 0,5642 % por mes, Sharpe 0,24, entre −0,31 y 0,77. Desde 2017 pierde (−0,0266). ¿De dónde? Del balance, pero no alcanza: la misma regla en acciones sin balance da −0,0859 (p placebo 0,0025). El balance mejora el resultado y no cubre con margen el costo.

## En % por día; decide sólo la primera fila
| Corte | Operaciones | Días | Bruto | Neto | t | Un minuto tarde | Con 0,15 % de costo | Sin los 10 mejores días |
|---|---|---|---|---|---|---|---|---|
| **REP y HOLDOUT (decide)** | 4.357 | 1.245 | 0,1163 | 0,0489 | 0,74 | 0,0082 | −0,0337 | −0,0331 |
| DESC | 6.148 | 1.693 | 0,3346 | 0,2704 | 4,42 | 0,2503 | 0,1846 | 0,2039 |
| REP | 1.847 | 492 | 0,1506 | 0,0833 | 0,89 | 0,0089 | 0,0006 | −0,0587 |
| HOLDOUT | 2.510 | 753 | 0,094 | 0,0265 | 0,29 | 0,0077 | −0,056 | −0,1071 |
| Nuevos hasta 2010-06 | 556 | 277 | 0,2431 | 0,1698 | 0,91 | 0,2347 | 0,0931 | −0,1829 |
| Nuevos 2010-07 a 2016 | 1.089 | 361 | 0,1506 | 0,0833 | 0,76 | −0,03 | 0,0006 | −0,106 |
| Nuevos desde 2017 | 2.712 | 607 | 0,0381 | −0,0266 | −0,33 | −0,0724 | −0,1119 | −0,138 |
| Nuevos desde 2020 | 1.903 | 405 | 0,0376 | −0,0217 | −0,2 | −0,0688 | −0,1124 | −0,1852 |
| Nuevos, comprar | 2.570 | 994 | 0,1294 | 0,0614 | 0,74 | 0,0593 | −0,0206 | −0,0391 |
| Nuevos, vender | 1.787 | 859 | 0,0936 | 0,0271 | 0,3 | −0,0949 | −0,0564 | −0,086 |
| Nuevos, salto | 1.471 | 785 | 0,0637 | 0,0002 | 0,0 | −0,0204 | −0,0863 | −0,1189 |
| Nuevos, vela | 2.886 | 1.023 | 0,1095 | 0,0404 | 0,51 | −0,0293 | −0,0405 | −0,0695 |

## Qué se aprendió
- Queda menos de un quinto del neto de DESC. La diferencia entre DESC y los meses nuevos tiene t 2,46: es la inflación por haber elegido la regla entre unas 80 variantes, o suerte, pero no un problema de datos.
- Los datos son comparables: DESC, REP y HOLDOUT tienen parecidas operaciones por mes (41, 44 y 38), tamaño de movimiento, costo, stops y proporción de compras. Los meses DESC aislados, preparados igual que los nuevos, rinden como el resto de DESC o mejor.
- Que 20 de 23 años de DESC fueran positivos no protegió: todos eran de los meses que eligieron la regla.
- Cuenta de Trade The Pool de 100.000 con estos meses: 640 USD por año en todo el período y −403 desde 2020 (`CUENTAS_LEIDA.csv`), contra 2.639 en DESC. No se compra.
- Rehecha con otro código, coincide en 4.356 de 4.357 operaciones nuevas, con diferencia máxima de 0,0 %.

## Límites
- Potencia declarada: 0,99 con el efecto de DESC, 0,60 con la mitad, 0,21 con un cuarto. Se descarta un efecto como el de DESC; uno chico no.
- Costo estimado, no medido. La lista de balances sólo tiene empresas que siguen cotizando.
- REP compartía días con la ruptura con balance, ya leída.

## Sin medir
- Operación en papel o en vivo.

Frecuencia: 11,53 días y unas 40 operaciones por mes en REP y HOLDOUT; 11,21 días en DESC.
Diagnóstico de grilla: una regla fija; sin elección de parámetros en esta campaña.
K68: no aplica — acciones al contado; los días de división se sacan.
