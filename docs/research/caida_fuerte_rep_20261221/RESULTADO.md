# Comprar los índices tras una caída fuerte del ES: no replica en REP (resultado, 2026-12-21)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`CAIDA_FUERTE_REP_20261221`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `edgelab/sdk/fichas.py`, `edgelab/sdk/senales.py`.

**Veredicto: NO_REPLICA. La primaria pasa de 0,1729 R por operación en DESC a −0,0568 R en REP (p 0,6979); LORD++ no rechaza (nivel 0,010937333410740489). Las dos secundarias también pierden en REP.**

Lectura en dos preguntas: ¿gana? No fuera de la muestra que la eligió. En REP el neto es −0,0568 R, Sharpe −0,26, y ya el bruto es negativo (−0,022 R): no es un problema de costo. ¿De dónde? En REP los días de señal rinden menos que los días sin señal (0,0136 R; p placebo 0,9751). La señal no aporta nada ahí; lo de DESC es compatible con haber elegido la mejor de muchas variantes.

## DESC y REP
| Regla | DESC neto R | DESC Sharpe | DESC p | REP ops | REP neto R | REP Sharpe | REP p | REP p placebo |
|---|---|---|---|---|---|---|---|---|
| Primaria, sin stop | 0,1729 | 1,12 | 0,0002 | 372 | −0,0568 | −0,26 | 0,6979 | 0,9751 |
| Con stop de 1,5 ATR | 0,0977 | 0,9 | 0,0014 | 372 | −0,044 | −0,3 | 0,7253 | 0,9975 |
| Sin los días de IBS | 0,1684 | 0,84 | 0,0038 | 262 | −0,0365 | −0,17 | 0,6398 | 0,818 |

## Qué se aprendió
- La potencia declarada era 0,81 a p <= 0,10 con el efecto de DESC: el nulo informa contra un efecto de ese tamaño, no contra uno de la mitad (0,42).
- Quitar los días de IBS no cambia la conclusión.
- Selección: 97 variantes de la línea en DESC; la p de DESC no era evidencia, como avisaba el pre-registro.

## Límites
- 42 meses de REP; las pérdidas se concentran en pocos meses de caída larga (2015-08, 2018, 2020-02).
- Los cuatro índices se mueven juntos: es casi una sola apuesta.
- No dice nada sobre IBS, que se leyó aparte y salió a favor.

## Sin medir
- Venta o cobertura en caídas largas.
- HOLDOUT (sellado, no se abre para una regla que no replicó).

Frecuencia: 9,39 operaciones por mes en DESC y 8,86 en REP, sumando los 4 índices.
Diagnóstico de grilla: tres reglas fijas declaradas; sin elección de parámetros en esta campaña.
K68: excluye — la sesión con empalme y la siguiente quedan afuera.
