# Pre-registro: ruptura_previa_nq_holdout_20261226 (`RUPTURA_PREVIA_NQ`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF4 (**una sola lectura de `HOLDOUT`** de A5 desde 2020, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Correla en el holdout».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `docs/research/ruptura_previa_20261225/EXPLORACION.md`; ORB_CONTEXTO en REP (`orb_contexto_nq_rep_20261223`, positivo sin llegar al corte); F-RUPTURA-NQ-MESETA-DESDE-2020-POR-COSTO; F-NQ-LARGOS-APERTURA-A5; F-PREAPERTURA-INTENTO0 y F-ATRAS-M1-V2V4-REFUTADA (otra regla sobre el rango previo).
Cambio respecto a falla previa: las reglas de preapertura descartadas usaban otra entrada y no pedían contexto. Acá sólo se opera con 2 de 3 contextos, stop corto y salida por VWAP.
Potencia previa: remuestreo de los 46 meses DESC a 21 meses, p <= 0,05: 0,81 con el efecto medido, 0,34 con la mitad, 0,06 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** a las 09:30 entra el flujo grande del contado. Si ayer no avanzó, el VIX está tranquilo y la noche ya empujó, quedan posiciones por ajustar y la ruptura del rango previo sigue.
- **Cómo podría refutarse:** neto <= 0 en HOLDOUT, o un neto que no supere a la misma ruptura en días sin contexto.

## Regla congelada (`FICHA.json`; hashes de ficha, código y datos en `SELLOS.json`)

- NQ, costo de MNQ. Rango de 09:00 a 09:15 NY; desde las 09:30, primer cierre de 15 minutos fuera del rango, hasta 330 minutos después. Entra en el minuto siguiente, a favor.
- Al menos 2 de 3 contextos conocidos a las 09:30: ayer de ida y vuelta, VIX sin salto, noche a favor.
- Stop de 0,15 del rango medio de 20 sesiones. Sale con dos cierres de 15 minutos del otro lado del VWAP, o 15:55.
- Desde 2020-01-01, como la ficha. No se opera la sesión con cambio de contrato ni la siguiente.
- **Historia:** rango medio y contextos se calculan con todas las sesiones anteriores, como en vivo. Así DESC da 429 operaciones (9,3 por mes), neto +0,327 R y Sharpe 1,79; con los cortes de DESC daba 316, +0,386 R y 1,89.

## Decisión declarada antes de leer

- `A_FAVOR`: neto > 0, p mensual <= 0,05 y neto con costo adverso > 0. `NO_CONCLUYE`: neto > 0 sin llegar. `EN_CONTRA`: neto <= 0.
- Por A6-2 la lectura es informativa: no confirma ni cambia tamaño por sí sola. Si es A_FAVOR pasa a papel; si es EN_CONTRA la regla se archiva.
- No se ajusta nada después de leer ni se lee HOLDOUT con vecinos (otro rango, vela, stop, contexto, salida o índice). El nivel de LORD++ se publica aparte.
- Lo esperado: unas 197 operaciones y entre +29 y +98 R si el efecto fuera el medido; entre −2 y +66 R con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** elegida en DESC entre muchas variantes, y el año 2020 se eligió mirando. El efecto medido está inflado.
- **HOLDOUT no es del todo virgen:** otra regla de compras de la apertura del NQ (`NQ_LARGOS_APERTURA`) ya se leyó en estos meses. Ésta, no.
- **Antes de registrar** sólo se contaron las operaciones de HOLDOUT (197 en 405 sesiones), sin calcular ni mostrar resultados.
- **REP no se lee:** Nico pidió HOLDOUT. Queda sin usar para esta regla.
- **Costo:** el deslizamiento en la apertura no está medido.

K68: excluye — sesión con empalme roll_nt8, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en HOLDOUT contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: la misma ruptura en días con 0 o 1 contexto.
Encaje: cuenta=intradia_prop; ops_mes=9.3; ops_rep=197; potencia_rep=0.81; bruto_sd=0.16
Frecuencia: ~9,3 operaciones por mes; ~197 en 21 meses de HOLDOUT.
