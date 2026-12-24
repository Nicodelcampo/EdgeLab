# Pre-registro: canasta_4p_rep_20261222 (`CANASTA_INTRADIA_4P`, `5` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-22
Etapa del embudo: EF3 (`DESC` y **una sola lectura de `REP`** de A5, autorizada por Nico el 2026-12-22; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `buscar "poscierre noche indices"`, `"yen volatilidad VIX 6J"` y `"rebalanceo fin de mes ES ZN"`. Parientes: F-POSCIERRE-NOCHE-INDICES, F-YEN-DESINFLE-VOL, F-YEN-CHOQUE-SPY, F-REZAGO-FIN-MES-INDICES (las cuatro patas), F-JAPON-NOCTURNO-A-INDICES-US.
Cambio respecto a falla previa: no viene de una falla. Son reglas nuevas, elegidas sólo en DESC; ninguna se leyó en REP.
Potencia previa: con el efecto de DESC (t mensual 4,15) y 42 meses de REP, 0,83 a p <= 0,10; con la mitad del efecto, 0,44.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** cada pata cobra por dar liquidez a un flujo distinto: ventas después del cierre del contado, cobertura en yenes que se desarma cuando baja el miedo, ajuste del yen tras un choque de acciones y compra de acciones rezagadas por carteras que rebalancean a fin de mes.
- **Cómo podría refutarse:** canasta con neto <= 0, o p > 0,10, en REP.

## Reglas congeladas (`FICHAS.json`, motor `edgelab/sdk/fichas.py`)

- **`POSCIERRE`:** comprar MES, MNQ, MYM y M2K a las 18:30 NY y salir 09:25, en el índice que cayó más de 0,12 ATR20 entre 15:55 y 16:45. Sin stop.
- **`YEN_VOL`:** comprar 6J de 18:30 a 15:55 tras el primer cierre en que se desinfla un pico de volatilidad (señal `DESINFLE_VOL`). Stop 1 ATR20.
- **`YEN_CHOQUE`:** 6J de 18:30 a 15:55 tras un movimiento de SPY de 2 desvíos o más: compra si subió, vende si cayó. Stop 1,5 ATR20.
- **`REZAGO`:** comprar los cuatro índices de 18:30 a 15:55 en las últimas 7 sesiones del mes si el ES quedó más de 1 desvío por debajo del ZN en ese mes. Sin stop.
- **Primaria, la única que decide, `CANASTA` (`unir_patas`):** 1 R por día, repartido en partes iguales entre las patas activas ese día y, dentro de cada pata, entre sus mercados.
- Las cuatro patas por separado son descriptivas: no deciden ni se eligen después.

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- Si replica, queda PISTA_VIVA y pasa a papel como canasta completa; no entra a cartera ni a dinero real sin decisión de Nico. Sólo un rechazo de LORD++ permitiría decir «confirmado».
- Si no replica, no se arma otra canasta con las patas que salgan bien en REP. La lectura no se repite ni se ajusta la regla.

## Lo que hay que saber para auditarla

- **Selección:** las patas salieron de 29.851 variantes en DESC. El Sharpe 1,20 de DESC está inflado; lo razonable es esperar la mitad o menos.
- **Las dos del yen comparten parte del mecanismo:** correlación mensual 0,42 en DESC.
- **Familia de LORD++ nueva:** la regla que se prueba es la canasta, que no pertenece a ninguna familia ya leída.
- **Percentiles:** la volatilidad y SPY usan su historia continua, como en vivo. Los precios de futuros usan sólo sesiones DESC y REP.
- **Las señales no miran la sesión que operan:** `tests/test_fichas.py::test_las_cuatro_patas_nuevas_no_miran_la_sesion`.

K68: excluye — la sesión con empalme y la siguiente quedan afuera.
Diagnóstico de mecanismo: no aplica — cuatro reglas fijas y su canasta, sin grilla en esta campaña.
Pregunta 1: neto mensual de la canasta en REP contra cero, con BH (q = 0,10) en DESC sobre las 5 y LORD++ en REP.
Pregunta 2: exceso sobre la misma canasta con los calendarios corridos juntos a otras fechas (`unir_patas`).
Encaje: cuenta=intradia_prop; ops_mes=7.0; ops_rep=290; potencia_rep=0.83; bruto_sd=0.13
Frecuencia: ~7 días de operación por mes; ~290 en REP.
