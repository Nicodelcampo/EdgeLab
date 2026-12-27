# Pre-registro: salto_vela_rep_holdout_20261227 (`ACCIONES_CON_BALANCE`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Si» a «¿Abro REP y HOLDOUT, una sola vez, para «salto o vela»?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-ACCIONES-BALANCE-SALTO-O-VELA; F-ACCIONES-SALTO-O-VELA-EN-CUENTA; F-ACCIONES-RUPTURA-CON-BALANCE-REP; F-BALANCE-CONTRA-Y-TARDE-NO; `acciones_balance_rep_20261227` (otra regla con balances, REP ya leído).
Cambio respecto a falla previa: los filtros técnicos de acciones no pasaron meses nuevos. Éste separa por un hecho publicado antes de operar.
Potencia previa: remuestreo de los 151 meses DESC a 108, p <= 0,05: 0,99 con el efecto medido, 0,60 con la mitad, 0,21 con un cuarto, 0,05 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el balance cambia el valor de la empresa y los fondos grandes tardan horas en ajustar su posición. El salto grande y la primera vela señalan hacia dónde.
- **Cómo podría refutarse:** neto <= 0 en los meses nuevos, o que no rinda más que la misma regla en acciones sin balance.

## Regla congelada (código en `SELLOS.json`)

- Acciones de EE. UU. de más de 5 dólares y 30 millones por día; las 40 con más volumen relativo en los primeros 5 minutos, y de ésas las que presentaron el 8-K de resultados (2.02) entre las 09:30 de la sesión previa y las 09:30 de hoy.
- **Salto:** si la apertura saltó más de 2,31 ATR contra el cierre previo, sigue el salto. **Vela:** si presentó ayer después de las 09:30, sigue la vela de 09:30 a 09:35. Si las dos apuntan al revés, no opera.
- Entrada a la apertura de 09:35. Stop de 1 ATR de 14 días. Plana al cierre. No vende en corto si la regla SSR lo impide.
- **Unidad: el día**, promedio de sus operaciones. **1 R es 1 %.** En DESC: 1.693 días, neto +0,270 % (t 4,4), un minuto tarde +0,250 %.

## Dos arreglos antes de congelar, vistos sólo en DESC

El verificador escrito aparte mostró que el código de la exploración tomaba como recién presentados balances de dos o más sesiones atrás el primer día de algunos meses, y que usaba presentaciones de 09:30 a 10:00, posteriores a la señal. Se corrigió para cumplir la regla escrita: DESC pasa de 6.230 a 6.148 operaciones y de +0,263 a +0,270 %. La lectura de REP de la ruptura usó el código sin corregir; no se relee.

## Decisión declarada antes de leer

- Decide REP y HOLDOUT juntos: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto > 0 entrando un minuto tarde; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, épocas, lados, salto y vela, con 0,15 % de costo, exceso contra el S&P, sin los 10 mejores días, y las mismas cuentas de `acciones_rentables_20261227`.
- No se ajusta nada después de leer ni se leen vecinas. Sólo un rechazo de LORD++ permitiría decir «confirmado».
- Lo esperado en 108 meses: unos 1.211 días. Sumado, entre +57 y +276 % con la mitad del efecto; entre −108 y +120 % sin efecto.

## Lo que hay que saber para auditarla

- **Selección:** quedó entre cinco reglas congeladas y cerca de 80 variantes. El efecto está inflado.
- **REP no es virgen del todo:** la ruptura con balance ya leyó esos meses, en parte las mismas acciones y días. HOLDOUT de acciones no se leyó nunca.
- **Costo estimado:** `edgelab/costos.py` no tiene acciones. Medio spread por punta (estimado de los precios), comisión y deslizamiento: 6,4 pb.
- **Sesgo de la lista de balances:** sólo empresas que siguen cotizando hoy; favorece a las compras.
- **Recorte:** de 2004-09 a 2026-03: 42 meses REP y 66 HOLDOUT. HOLDOUT se baja después de registrar.
- **Verificación en DESC:** otro código, vela por vela, coincide en 6.147 de 6.148 operaciones con diferencia cero.

K68: no aplica — acciones al contado; los días de división se sacan.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP y HOLDOUT juntos contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre la misma regla en acciones sin balance.
Encaje: cuenta=capital_propio; ops_mes=11.2; ops_rep=1211; potencia_rep=0.60; bruto_sd=0.13
Frecuencia: ~41 operaciones por mes, en ~11 días.
