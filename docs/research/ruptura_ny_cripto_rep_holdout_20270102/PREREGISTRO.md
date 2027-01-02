# Pre-registro: ruptura_ny_cripto_rep_holdout_20270102 (`RUPTURA_NY_CRIPTO`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2027-01-02
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2027-01-02: «Si» a «¿Abro una sola vez REP y HOLDOUT de la ruptura de Nueva York en BTC y ETH?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-RUPTURA-NY-BTC-ETH (EN_SEGUIMIENTO); F-RUPTURA-NY-BTC-ETH-V2 (EN_SEGUIMIENTO, 2013-2019 sin ventaja); F-COMBO-MAS-RUPTURA-NY (EN_SEGUIMIENTO); F-RUPTURA-NY-FUNDING-BAJO-V2 (NO_REPETIR, no se usa el filtro).
Cambio respecto a falla previa: ninguno en la regla. En 2013-2019 dio −3,0 pb netos (371 operaciones); acá se pregunta por 2020-2026, los años con perpetuos líquidos y fondos de Estados Unidos.
Potencia previa: remuestreo de los meses DESC a 35 nuevos con la decisión de abajo: 0,72 con lo medido, 0,26 con la mitad, 0,10 con un cuarto, 0,04 si no hay nada.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** a las 09:30 entra el dinero de Estados Unidos. Si BTC ya se movió mucho más que lo normal para esa hora, quien cubre opciones, liquida o copia la tendencia del día tiene que seguir comprando hasta el cierre.
- **Cómo podría refutarse:** que no gane neto, o que comprar a la misma hora otro día del mismo año dé lo mismo.

## Regla congelada (`PLAN.json`, `leer.py`; código en `SELLOS.json`)
- Cada día, sábados y domingos incluidos, se toma el precio de las 09:30 de Nueva York en BTC y ETH (perpetuos USDT de Binance).
- Zona normal de cada hora: la media de los movimientos absolutos de los 14 días anteriores desde las 09:30.
- Cada media hora, de 10:30 a 16:00: si el precio subió más de dos veces la zona, compra en la vela siguiente. Una entrada por día y moneda.
- Sale a las 17:00, o en la vela siguiente a un cierre de 15 minutos por debajo del precio de las 09:30.
- Costo de 12 pb por ida y vuelta más 1 pb por cada corte de funding; costo adverso de 20 pb.
- Los 14 días anteriores pueden ser de cualquier bloque: entran sólo como pasado de la zona.
- DESC: 370 operaciones, +36,0 pb netos.

## Decisión, escrita antes de leer
- Deciden REP y HOLDOUT juntos, las dos monedas juntas.
- `A_FAVOR`: gana neto con p <= 0,05 (meses enteros remuestreados), sigue ganando con costo adverso, y supera con p <= 0,05 a comprar y vender a las mismas horas en días al azar del mismo año y de los mismos bloques.
- `EN_CONTRA`: no gana neto, o no supera a los días al azar.
- `NO_CONCLUYE`: lo demás.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, por moneda y por año.
- No se ajusta nada después de leer. No se leen otras horas, otros umbrales, cortos ni el filtro de funding.

## Qué ya se había visto
- La regla se eligió entre 436 variantes (q 0,15). Sin sus diez mejores operaciones DESC baja de 36 a 12,5 pb, y BTC solo dio 0,11 de Sharpe desde 2024. Lo esperable afuera es bastante menos que 36 pb.
- En 2013-2019 no ganó. En altcoins de 2018-2021 dio +25 pb (t 1,3), pero se mueven con BTC.
- La regla nunca se leyó en REP ni en HOLDOUT. Esos meses sí se usaron con otra regla cripto (CRIPTO_COMBO, correlación −0,04).

## Avisos
- `leer.py ensayo` sólo baja y opera DESC, y reproduce día por día la serie publicada.
- `verificar.py` rehace todo con velas de 5 minutos y otra cuenta.
- `A_FAVOR` no habilita dinero real por sí solo.

K68: no aplica — perpetuos, sin cambio de contrato.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por operación, con costo adverso.
Pregunta 2: exceso sobre comprar a las mismas horas en días al azar del mismo año.
Encaje: cuenta=cripto_prop; ops_mes=8.0; ops_rep=260; potencia_rep=0.26; bruto_sd=0.22
Frecuencia: unas 8 operaciones por mes entre las dos monedas.
Lectura en dos preguntas: la primera es si gana neto; la segunda, si la ruptura vale más que la hora.
