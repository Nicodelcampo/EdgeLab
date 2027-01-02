# Pre-registro: miedo_gigantes_rep_holdout_20261227 (`MIEDO_GIGANTES_EN_CORTO`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Pero capaz el 3r factor es real a partir de 2019. Abrí rep y holdout de la mejor regla».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-MIEDO-CON-GIGANTES-EN-CORTO-NO (NO_REPETIR, se reabre por decisión de Nico); `cadenas_causales_20261227`.
Cambio respecto a falla previa: la regla falló en 2010-2019. La hipótesis nueva es que el efecto existe sólo desde 2019, y por eso se lee sólo desde el 2019-02-01, donde se eligió.
Potencia previa: remuestreo de los meses DESC: 0,45 con el efecto medido, 0,13 con la mitad, 0,01 sin efecto. **Es baja:** un «no concluye» es el desenlace más probable aunque haya ventaja.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** fuera de bolsa, el intermediario vende en corto para darle acciones a quien compra. Mucha venta en corto en las gigantes en un día de miedo quiere decir que alguien grande está comprando la caída. Desde 2019 creció el volumen fuera de bolsa y el de opciones de muy corto plazo.
- **Cómo podría refutarse:** que pierda neto, o que los demás días de miedo rindan igual o más (entonces el tercer factor no agrega).

## Regla congelada (`PLAN.json`; código y datos en `SELLOS.json`)

- Víspera con el futuro del VIX a 30 días contra VIX en el tercio más bajo de 250 sesiones, y el promedio de venta en corto de las ocho gigantes en el tercio más alto.
- Compra 09:31, vende 15:55, stop de 0,4 rangos de sesión. Un micro en cada uno de NQ, ES, RTY e YM. Costo de hoy.
- **Unidad: el día**, suma de los cuatro, en dólares de hoy.
- En DESC desde febrero de 2019: 112 días, +319,52 USD por día (t 1,85). El informe de exploración dice 109 días y +333,54 porque dejaba afuera tres días en que faltaba NQ.

## Decisión declarada antes de leer

- Deciden REP y HOLDOUT juntos. `A_FAVOR` si gana neto con p <= 0,05 (meses enteros remuestreados) **y** t >= 1,645, sigue ganando con costo adverso y rinde más que los demás días de miedo. `EN_CONTRA` si el neto es <= 0 o si los demás días de miedo rinden igual o más. `NO_CONCLUYE` en el resto.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, por índice, por año, mediana y resultado sin los cinco mejores días.
- No se ajusta nada después de leer ni se leen vecinos (otros tercios, última hora, con caída de ayer).
- Lo esperado: unos 84 días.

## Lo que hay que saber para auditarla

- **Selección:** salió de una búsqueda de unas 3.450 casillas en DESC; su efecto está inflado.
- Los precios de REP y HOLDOUT de estos índices ya se usaron en otras reglas; la combinación de miedo y cortos no se calculó nunca ahí.
- `leer.py ensayo` carga sólo resultados de DESC. Al leer se exige que DESC reproduzca los 112 días.

K68: excluye — la sesión con empalme roll_nt8 y la siguiente a un hueco no operan.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por día en REP y HOLDOUT juntos, con costo adverso.
Pregunta 2: diferencia contra los demás días de miedo y contra comprar todos los días.
Encaje: cuenta=intradia_prop; ops_mes=8.2; ops_rep=330; potencia_rep=0.45; bruto_sd=0.06
Frecuencia: ~2,1 días por mes, ~8,2 operaciones por mes entre los cuatro índices.
