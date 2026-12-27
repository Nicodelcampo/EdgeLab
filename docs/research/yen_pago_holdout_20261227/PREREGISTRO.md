# Pre-registro: yen_pago_holdout_20261227 (`YEN_PAGO_JAPON`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura de `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Si», en respuesta a «¿Abro una sola vez el HOLDOUT del yen, con la regla congelada?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `yen_pago_rep_20261226` (REP +0,131 R, p 0,12); F-YEN-PAGO-REP-NO-CONCLUYE; F-YEN-PAGO-BANCOS-Y-STOP; F-YEN-PAGO-6J-REAL; F-YEN-PAGO-EN-CUENTA.
Cambio respecto a falla previa: ninguno en la regla. REP no concluyó por falta de operaciones; HOLDOUT tiene casi el doble.
Potencia previa: remuestreo de los 137 meses DESC a 60 meses, p <= 0,05: 0,90 con el efecto medido, 0,62 con el 70 % (lo que dio REP), 0,36 con la mitad, 0,01 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** los importadores japoneses compran sus dólares en el fix de Tokio de las 09:55 los días de pago; terminado ese pedido, el yen se recupera.
- **Cómo podría refutarse:** neto <= 0 en HOLDOUT, o un neto que no supere al de los demás días a la misma hora.

## Regla congelada (`yen_pago_rep_20261226/FICHAS.json`; código y datos en `SELLOS.json`)

- 6J. El día 25 (o el hábil anterior en Japón) y el último hábil japonés del mes. Compra 09:55 de Tokio, vende 02:00 de Nueva York. Stop de 0,5 rangos medios de 20 sesiones. 1 R es el stop.
- **Las dos fechas juntas.** En REP el día 25 no ganó; no se separa por eso, porque sería elegir mirando REP.

## Decisión declarada antes de leer

- `A_FAVOR`: neto > 0, p mensual <= 0,05 y neto con costo adverso > 0. `NO_CONCLUYE`: neto > 0 sin llegar. `EN_CONTRA`: neto <= 0. Por A6-2 no la pone en una cuenta por sí sola. LORD++ se publica aparte.
- No se ajusta nada después de leer ni se leen vecinos. Tramos de años, día 25 contra último hábil y el total de los tres bloques son descriptivos.
- Lo esperado: hasta 116 operaciones; entre +10 y +27 R con el efecto medido, entre 0 y +17 R con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** elegida en DESC tras 39 cortes. El efecto de DESC está inflado.
- **Qué se sabía de HOLDOUT:** sólo la cantidad de fechas de pago (116; 40 desde 2020). Ningún precio ni resultado de esta regla.
- **El ensayo** reproduce las 290 operaciones ya publicadas de DESC y REP. La lectura vuelve a exigirlo.
- **Reloj:** en 2020 hay días de septiembre y octubre con la hora corrida; no se corrige.
- **Excepción de frecuencia:** 1,6 operaciones por mes contra un mínimo de 4 (`excepciones` en `config/necesidades.json`).

K68: excluye — sesión con cambio de contrato, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en HOLDOUT contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: la misma compra a la misma hora los días sin pago.
Encaje: cuenta=intradia_prop; ops_mes=1.6; ops_rep=116; potencia_rep=0.62; bruto_sd=0.2
Frecuencia: ~1,6 operaciones por mes; hasta 116 en 60 meses de HOLDOUT.
