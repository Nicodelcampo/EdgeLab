# IBS por sesión, PRE_FOMC y TEMPORADA en FTMO Swing (resultado, 2026-12-16)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`FTMO_SWING_SIN_SWAP_20261216`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ftmo_swing_sin_swap_20261216.py`, `tools/spread_cfd_indices_20261216.py`.

**Veredicto: NO_APTA en FTMO. La señal aguanta los costos del CFD, pero la cuenta no: con la ventaja a la mitad casi nunca se cobra dentro del año y se pierde plata en evaluaciones**

Lectura en dos preguntas: ¿gana? La señal sí: IBS por sesión Sharpe 1,28 (p 0,0000) y combo 1,14 (p 0,0007); pasan las dos con BH. No es evidencia nueva: esos días ya se habían visto. ¿De dónde? Del IBS. En CFD rinde parecido o algo mejor que en futuros (Sharpe 1,28 contra 1,11), porque el spread medido cuesta menos que el costo canónico de futuros. Desde 2016 PRE_FOMC (p 0,09) y TEMPORADA (p 0,23) solas no se distinguen de cero con estos costos.

## Señal neta, DESC+REP (media mensual en ATR; el combo, en unidades de su escala)
| Serie | Media | t | Sharpe | p | Meses + |
|---|---|---|---|---|---|
| IBS, costo CFD | 0,3323 | 5,03 | 1,28 | 0,0000 | 66% |
| IBS, costo futuros | 0,2912 | 4,39 | 1,11 | 0,0000 | 64% |
| IBS, doble costo | 0,3013 | 4,55 | 1,16 | 0,0000 | 64% |
| Combo | 0,1149 | 3,23 | 1,14 | 0,0007 | 67% |
| Combo, doble costo | 0,0768 | 2,15 | 0,76 | 0,0147 | 66% |
| PRE_FOMC desde 2016 | 0,0376 | 1,33 | 0,47 | 0,0926 | 33% |
| TEMPORADA desde 2016 | 0,1196 | 0,72 | 0,26 | 0,2293 | 36% |

## Cuenta FTMO de dos pasos
| Serie y ventaja | Neto 12 m (USD) | Neto 24 m | P(cobrar en 12 m) | Evaluaciones en 24 m | Meses al primer cobro |
|---|---|---|---|---|---|
| Combo 6 % vol, a la mitad (elegido) | −796 | −634 | 0,009 | 1,84 | 19,4 |
| Combo 10 % vol, a la mitad | −938 | 204 | 0,129 | 4,18 | 14,8 |
| IBS solo 15 % vol, a la mitad (elegido) | −383 | 1.528 | 0,241 | 5,19 | 13,2 |
| IBS solo 15 % vol, sin ventaja | −1.355 | −1.497 | 0,106 | 5,53 | 14,2 |
| IBS solo 15 % vol, ventaja medida | 1.316 | 6.513 | 0,441 | 5,01 | 11,1 |
| IBS solo 20 % vol, ventaja medida | 2.413 | 8.365 | 0,578 | 8,65 | 9,2 |

## Qué se aprendió
- Spread medido, ida y vuelta en pb: US30 1,1, US500 1,32, US100 1,75, US2000 2,01.
- TEMPORADA no sirve en CFD: costo 0,108 R por operación contra 0,075 R que rinde, por el swap de toda la semana.
- El combo es peor cuenta que el IBS solo: las otras dos patas agregan riesgo y casi nada de ganancia.
- El límite diario ya mira los cuatro índices juntos, minuto a minuto: la coincidencia de las cuatro patas está adentro del resultado.
- Sólo si la ventaja futura fuera entera la medida, el IBS solo al 20 % de volatilidad pasaría (P de cobrar en 12 meses 0,578). No es el criterio fijado y no cambia el veredicto.

## Límites
- Spreads de Dukascopy, no de FTMO.
- La ventaja a la mitad es un supuesto prudente, no una estimación.
- El precio del plan de un paso no está verificado; sólo se informa.

## Sin medir
- IBS por sesión con el spread propio de FTMO.
- IBS en ETF con señal 15:50 y ejecución al cierre (faltan datos intradía de XLK, XLF, EFA, EEM y el resto).

Frecuencia: 2.285 tramos de IBS en 186 meses; 66% de meses positivos. Combo: 96 meses, 67% positivos.
Diagnóstico de grilla: reglas congeladas, cero perillas; las volatilidades son simulación de cuenta.
K68: excluye: se descarta toda ventana con empalme.
