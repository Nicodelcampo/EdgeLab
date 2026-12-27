# Pre-registro: acciones_balance_rep_20261227 (`ACCIONES_CON_BALANCE`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF3 (**una sola lectura de `REP`** de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados). Autorizada por Nico el 2026-12-27: «Si» a «¿Abro REP una sola vez para la ruptura con balance?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-ACCIONES-RUPTURA-CON-BALANCE; F-ACCIONES-NIVELES-Y-CONFIRMACION-NO; F-ACCIONES-PICOS-HACIA-EL-STOP; `acciones_en_juego_intradia_20261225`.
Cambio respecto a falla previa: los filtros técnicos elegidos en la misma tanda no pasaron meses nuevos. Éste no mira precios: separa por un hecho publicado antes de operar.
Potencia previa: remuestreo de los 151 meses DESC a 42 meses, p <= 0,10: 0,73 con el efecto medido, 0,36 con la mitad, 0,09 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el balance cambia el valor de la empresa y los fondos grandes tardan horas en ajustar su posición; la ruptura señala hacia dónde.
- **Cómo podría refutarse:** neto <= 0 en REP, o un neto que no supere al de las demás rupturas del día, sin balance.

## Regla congelada (código y datos en `SELLOS.json`)

- Acciones de EE. UU. de más de 5 dólares y 30 millones por día. Las 20 con más volumen relativo en los primeros 5 minutos, y de ésas las que presentaron el 8-K de resultados (2.02) después de las 09:30 de la rueda previa y antes de las 09:30 de hoy.
- Compra si se rompe el máximo de la vela de 09:30 a 09:35 y esa vela subió; vende si se rompe el mínimo y bajó. Entrada al tocar, de 09:35 a 15:55.
- Stop de 1 ATR de 14 días. Plana al cierre. No vende en corto si la regla SSR lo impide.
- **Unidad: el día**, promedio de sus operaciones. **1 R es 1 %.** En DESC desde 2004-09: 1.895 días, neto +0,193 %, t 3,5; un minuto tarde +0,074 %.

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- **Para llamarla operable** hace falta además neto > 0 entrando un minuto tarde. Se informa aparte y no cambia el veredicto.
- Descriptivo, no decide: tres épocas, comprar y vender, exceso contra el S&P, sin los 10 mejores días.
- No se ajusta nada después de leer ni se leen vecinos. Sólo un rechazo de LORD++ permitiría decir «confirmado».
- Lo esperado en 42 meses: unos 520 días y +102 % sumado con el efecto medido; la mitad con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** era secundaria entre 11 combinaciones y 330 variantes. El efecto está inflado.
- **Costo estimado:** `edgelab/costos.py` no tiene acciones. Medio spread por punta (estimado de los precios), comisión y deslizamiento: 6,4 pb en promedio. No hay cotizaciones.
- **Sesgo de la lista de balances:** sólo empresas que siguen cotizando hoy; favorece a las compras.
- **REP recortado:** los balances empiezan en 2004-09 y los precios terminan en 2026-03: 42 de los 48 meses.
- **REP de acciones no se leyó nunca.** Los precios de esos meses ya sirvieron de pasado para niveles y ATR, sin resultados. La bajada de REP se hace después de registrar.
- **Verificación en DESC:** `leer.py` repite el resultado de la exploración, calculado por otro camino.

K68: no aplica — acciones al contado; los días de división se sacan.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre las rupturas del mismo grupo de acciones sin balance.
Encaje: cuenta=capital_propio; ops_mes=12.5; ops_rep=520; potencia_rep=0.73; bruto_sd=0.13
Frecuencia: ~37 operaciones por mes, en ~12,5 días.
