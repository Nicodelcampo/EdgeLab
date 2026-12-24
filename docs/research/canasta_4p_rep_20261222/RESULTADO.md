# Canasta de cuatro patas intradía: en REP no gana (resultado, 2026-12-22)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CANASTA_4P_REP_20261222`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/fichas.py`, `edgelab/sdk/senales.py`.

**Veredicto: NO_REPLICA. La canasta pasa de 0,0851 R por día (Sharpe 1,2) en DESC a −0,0053 R (Sharpe −0,07, p 0,5363) en REP. LORD++ no rechaza (nivel 0,010937333410740489).**

Lectura en dos preguntas: ¿gana? No. En 304 días de REP el bruto es 0,0277 R y el costo 0,033 R: queda en −0,0053 R netos, y −0,0195 con costo adverso. ¿De dónde? De nada propio de las señales: la misma canasta en otras fechas rinde 0,0176 R (p placebo 0,7107). En la pata del yen tras el desinfle, los días con señal dan 0,0534 R y los días sin señal 0,0532 R.

## DESC y REP (sólo la canasta decide; las patas son descriptivas)
| Regla | DESC neto R | DESC Sharpe | REP ops | REP neto R | REP Sharpe | REP p | REP p placebo |
|---|---|---|---|---|---|---|---|
| Canasta (primaria) | 0,0851 | 1,2 | 304 | −0,0053 | −0,07 | 0,5363 | 0,7107 |
| Noche tras caída después del cierre | 0,0513 | 0,76 | 447 | −0,0007 | −0,01 | 0,5072 | 0,2918 |
| Yen tras desinfle de volatilidad | 0,2028 | 0,97 | 95 | 0,0534 | 0,28 | 0,3051 | 0,4589 |
| Yen tras choque de SPY | 0,1763 | 0,68 | 54 | 0,015 | 0,06 | 0,4482 | 0,3042 |
| Índices rezagados a fin de mes | 0,1999 | 0,75 | 86 | −0,0662 | −0,23 | 0,6662 | 0,6783 |

## Qué se aprendió
- Juntar cuatro patas elegidas en DESC no protege de la selección: ninguna quedó en REP cerca de su resultado de DESC.
- Pasar verificadores con código propio y placebo dentro de DESC tampoco alcanzó: esas pruebas usan los mismos días que eligieron la regla.
- Es la tercera lectura de REP seguida que no se sostiene, después de caída fuerte e IBS con giro.

## Límites
- 42 meses de REP. El intervalo del Sharpe va de -1,19 a 0,67: descarta el efecto de DESC, pero no uno de la mitad.
- Las patas por separado tienen pocas operaciones: fin de mes, 26 días.

## Sin medir
- HOLDOUT (sellado).
- FC84 en cripto, que no formaba parte de esta canasta.

Frecuencia: 7,17 días de operación por mes en DESC y 7,24 en REP.
Diagnóstico de grilla: cuatro reglas fijas y su canasta; sin elección de parámetros en esta campaña.
K68: excluye — la sesión con empalme y la siguiente quedan afuera.
