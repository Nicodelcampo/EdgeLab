# Banda de ruido del Nasdaq con arrastre: en REP queda en cero (resultado, 2026-12-22)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`BANDA_NQ_REP_20261222`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `docs/research/banda_nq_rep_20261222/regla.py`, `edgelab/sdk/regla_fija.py`.

**Veredicto: SIN_POTENCIA. Pasa de 0,1991 R (Sharpe 1,63) en DESC a 0,0047 R (Sharpe 0,04, p 0,4885) en REP; LORD++ no rechaza (nivel 0,010937333410740489). El efecto entero de DESC queda a unos 2 errores estándar: es poco compatible con REP; uno chico no se descarta.**

Lectura en dos preguntas: ¿gana? No se puede afirmar. El bruto cae a 0,0591 R, casi igual al costo (0,0544 R). ¿De dónde? En REP el placebo de hora y lado al azar da −0,0631 R (p placebo 0,1845): si queda algo de dirección, alcanza sólo para pagar el costo.

## DESC y REP
| Bloque | Ops | Bruto R | Neto R | R por mes | Sharpe | p | p placebo | Aciertos |
|---|---|---|---|---|---|---|---|---|
| DESC | 871 | 0,2581 | 0,1991 | 2,8904 | 1,63 | 0,0001 | 0,0025 | 0,4 |
| REP | 241 | 0,0591 | 0,0047 | 0,0634 | 0,04 | 0,4885 | 0,1845 | 0,353 |

## Qué se aprendió
- Cuarta lectura de REP que no confirma en estas tandas. El patrón se repite: p muy baja en DESC, elegida entre muchas ideas, y casi nada afuera.
- Que el resultado de DESC sea robusto a datos corregidos y a NinjaTrader prueba el cálculo, no la ventaja.
- La misma idea en RQ5 ya daba poco en HOLDOUT: la señal de la banda parece débil, y el filtro de tendencia con arrastre no la mejora.

## Límites
- 18 meses de REP; potencia 0,77 con el efecto de DESC y 0,37 con la mitad.
- El veredicto automático dice SIN_POTENCIA porque el neto es apenas positivo; con costo adverso es negativo.
- No es independiente de RQ5, ya leída en REP y HOLDOUT.

## Sin medir
- HOLDOUT (sellado).
- Operación en vivo o en papel.

Frecuencia: 14,52 operaciones por mes en DESC y 13,39 en REP.
Diagnóstico de grilla: una regla fija declarada; sin elección de parámetros en esta campaña.
K68: excluye nada — cada operación abre y cierra en la misma sesión.
