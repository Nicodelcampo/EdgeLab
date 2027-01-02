# Pre-registro: ruptura_balance_holdout_20261227 (`ACCIONES_CON_BALANCE`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura de `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Lee igual el holdout revisando que no haya errores», en respuesta a «su HOLDOUT sigue sin leer. No lo abriría ahora».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `acciones_balance_rep_20261227` (la misma regla, replicó en REP: +0,196 % por día, p 0,036); F-ACCIONES-SALTO-O-VELA-REP-HOLDOUT (otra regla con los mismos balances, no alcanzó).
Cambio respecto a falla previa: «salto o vela» entra a las 09:35 sin esperar; ésta espera la ruptura de los primeros 5 minutos.
Potencia previa: remuestreo de los 151 meses DESC a 66, p <= 0,05: 0,77 con el efecto medido, 0,33 con la mitad, 0,15 con un cuarto, 0,05 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el balance cambia el valor de la empresa y los fondos grandes tardan horas en ajustar su posición; la ruptura señala hacia dónde.
- **Cómo podría refutarse:** neto <= 0 en HOLDOUT, o que no rinda más que las rupturas del mismo grupo sin balance.

## Regla congelada (código en `SELLOS.json`)

- Acciones de EE. UU. de más de 5 dólares y 30 millones por día. Las 20 con más volumen relativo en los primeros 5 minutos, y de ésas las que presentaron el 8-K de resultados (2.02) entre las 09:30 de la sesión previa y las 09:30 de hoy.
- Compra si se rompe el máximo de la vela de 09:30 a 09:35 y esa vela subió; vende si se rompe el mínimo y bajó. Entrada al tocar, de 09:35 a 15:52.
- Stop de 1 ATR de 14 días. Plana al cierre. No vende en corto si la regla SSR lo impide.
- **Unidad: el día**, promedio de sus operaciones. **1 R es 1 %.** En DESC: 1.890 días, neto +0,200 % (t 3,6), un minuto tarde +0,083 %.

## Diferencias con lo leído en REP, vistas sólo en DESC

- **Balance recién presentado:** se usa el calendario completo de sesiones. El código de REP contaba como recientes algunos balances de dos o más sesiones atrás el primer día de ciertos meses. DESC pasa de 5.614 a 5.587 operaciones y de +0,193 a +0,200 %. REP no se relee: sus números quedan con ese defecto.
- **Última entrada:** el registro de REP decía 15:55; el código siempre cortó antes de 15:53. No se cambia el código.

## Decisión declarada antes de leer

- `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto > 0 entrando un minuto tarde; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0.
- **Descriptivo, no decide:** épocas, lados, exceso contra el S&P, con 0,15 % de costo y sin los 10 mejores días.
- Después de leer se revisan errores: rehacer con otro código, comparar los datos con DESC y contrastar precios extremos con otra fuente. Sólo se corrige un error demostrado, se informa con el número anterior a la vista y no se ajusta la regla.
- Sólo un rechazo de LORD++ permitiría decir «confirmado».
- Lo esperado en 66 meses: unos 826 días. Sumado, entre −7 y +173 % con la mitad del efecto; entre −90 y +78 % sin efecto.

## Lo que hay que saber para auditarla

- **HOLDOUT no es virgen del todo:** «salto o vela» ya leyó esos meses, con muchas de las mismas empresas y días, y no alcanzó. El resultado de esta regla no se conoce.
- **Selección:** era secundaria entre 11 combinaciones y 330 variantes en DESC. El efecto de DESC está inflado; el de REP no.
- **Costo estimado:** `edgelab/costos.py` no tiene acciones. Medio spread por punta (estimado de los precios), comisión y deslizamiento: 6,4 pb.
- **Sesgo de la lista de balances:** sólo empresas que siguen cotizando hoy; favorece a las compras.
- **Recorte:** de 2004-09 a 2026-03, 66 meses HOLDOUT.
- **Verificación en DESC:** otro código, vela por vela, coincide en las 5.587 operaciones con diferencia cero.

K68: no aplica — acciones al contado; los días de división se sacan.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en HOLDOUT contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre las rupturas del mismo grupo de acciones sin balance.
Encaje: cuenta=capital_propio; ops_mes=12.5; ops_rep=826; potencia_rep=0.33; bruto_sd=0.11
Frecuencia: ~37 operaciones por mes, en ~12,5 días.
