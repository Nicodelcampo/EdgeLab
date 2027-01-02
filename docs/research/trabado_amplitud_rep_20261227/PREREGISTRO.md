# Pre-registro: trabado_amplitud_rep_20261227 (`TRABADO_CON_AMPLITUD`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF3 (**una sola lectura de `REP`** de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados). Autorizada por Nico el 2026-12-27: «Dale» a «¿Abro REP una sola vez para la regla sin filtros, con dos operaciones por día?», y «Me refiero a esto que llega casi a 0,1 r con 17 ops».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-TRABADO-CON-AMPLITUD, F-TRABADO-CUATRO-CONDICIONES, F-AMPLITUD-DE-LA-NOCHE, F-ORO-DOBLE-PICO; `picos_mecanismo_20261227`, `trabado_filtros_20261227`.
Cambio respecto a falla previa: no viene de una falla. La regla salió de buscar por qué servían los picos del oro; no se leyó nunca en REP.
Potencia previa: remuestreo de los 122 meses DESC a 36 meses, p <= 0,10: 0,74 con el efecto medido, 0,38 con la mitad, 0,11 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** tras 10 a 20 sesiones de ida y vuelta casi nadie está puesto para un movimiento. Si de noche se mueven muchos mercados a la vez hay un motivo común, y los fondos que ajustan de día siguen ese lado.
- **Cómo podría refutarse:** neto <= 0 en REP, o un neto que no supere al de las demás noches movidas.

## Regla congelada (código en `SELLOS.json`)

- **Mercados:** ES, NQ, YM, RTY, EMD, GC, SI, HG, CL, NG, 6E, 6B y 6J, con el costo de su contrato micro donde existe.
- **Señal,** en cada hora en punto de 00:00 a 08:00 de Nueva York: **trabado** (cuarto más bajo de su historia; rango y eficiencia de 10, 15 y 20 sesiones), **noche movida** (mitad más alta de ese mercado a esa hora) y **amplitud** (tercio más alto de cuánto se mueven los otros 15 futuros).
- **Operación:** la primera hora que cumple, a favor de la noche. Stop 0,5 ATR de 20 sesiones. Salida 16:30. **Dos por día como máximo**, las primeras; a igual hora, la señal más fuerte.
- 1 R es la distancia al stop. Cada operación arriesga lo mismo.
- **Percentiles:** contra los días DESC anteriores. Rango y eficiencia usan todas las sesiones previas, como en vivo.
- En DESC: 2.030 operaciones, 16,6 por mes, bruto +0,162 R, neto +0,097 R, t 3,3; cinco minutos tarde +0,092.

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- **Descriptivo, no decide:** todas sin el tope de dos, familias, lados, tres épocas, cinco minutos tarde, costo adverso.
- **Dato secundario escrito de antes:** operaciones con 3 o 4 de las cuatro condiciones de `trabado_filtros_20261227` contra las de 0 a 2. En DESC, +0,160 contra +0,033 R, pero en divisas al contado dio al revés. No cambia el veredicto ni la regla; sólo si el signo se repite se sigue mirando.
- **Oro y el resto por separado** (pedido de Nico, agregado antes de leer REP): descriptivo. En DESC, oro +0,092 R (155 operaciones, t 1,0) y los otros 12 +0,097 (1.875, t 3,2). El oro solo trae unas 45 operaciones en REP: no alcanza para decidir.
- No se ajusta nada después de leer ni se eligen mercados con REP. Sólo un rechazo de LORD++ permitiría decir «confirmado».
- Lo esperado en 36 meses: unas 600 operaciones y +58 R con el efecto medido; la mitad con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** «trabado» y «amplitud» salieron de mirar estos mismos días, y los cortes de 48 combinaciones. El efecto está inflado.
- **Por qué no más activos:** sumar Nikkei y bonos baja el t de 3,3 a 2,5, y quitar el tope de dos lo baja a 2,9. Las operaciones del mismo día repiten la misma apuesta: siguen siendo 10 días por mes.
- **Los precios de REP ya sirvieron de pasado** para rangos y promedios, sin mostrar resultados. ORO_MADRUGADA y METALES_03 se leyeron antes en REP; comparten horario con las patas de metales (correlación 0,15 con la primera).
- **`leer.py ensayo`** repite las 3.042 operaciones de la exploración una por una, con la misma hora, lado y resultado. `leer.py simulacro` recorre toda la lectura usando meses DESC en lugar de REP.

K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: noches movidas de los mismos mercados sin las otras dos condiciones.
Encaje: cuenta=intradia_prop; ops_mes=16.6; ops_rep=600; potencia_rep=0.74; bruto_sd=0.14
Frecuencia: ~17 operaciones por mes, en ~10 días.
