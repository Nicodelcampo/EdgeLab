# Pre-registro: trabado_amplitud_holdout_20261227 (`TRABADO_CON_AMPLITUD`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura de `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Si» a «¿Abro HOLDOUT una sola vez para esta misma regla?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-TRABADO-CON-AMPLITUD-REP; `picos_mecanismo_20261227`, `trabado_filtros_20261227`, `trabado_amplitud_rep_20261227`.
Cambio respecto a falla previa: no viene de una falla. En REP replicó: +0,069 R por operación, p 0,086.
Potencia previa: remuestreo a 54 meses, p <= 0,05: 0,76 con el efecto de DESC, 0,51 con el de REP, 0,22 con la mitad del de REP, 0,05 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** tras 10 a 20 sesiones de ida y vuelta casi nadie está puesto para un movimiento. Si de noche se mueven muchos mercados a la vez hay un motivo común, y los fondos que ajustan de día siguen ese lado.
- **Cómo podría refutarse:** neto <= 0 en HOLDOUT, o un neto que no supere al de las demás noches movidas.

## Regla congelada (la de `trabado_amplitud_rep_20261227/PREREGISTRO.md`, sin cambios; código en `SELLOS.json`)

- **Mercados:** ES, NQ, YM, RTY, EMD, GC, SI, HG, CL, NG, 6E, 6B y 6J, con el costo de su contrato micro donde existe.
- **Señal,** en cada hora en punto de 00:00 a 08:00 de Nueva York: mercado trabado, noche movida y amplitud, con los mismos cortes.
- **Operación:** la primera hora que cumple, a favor de la noche. Stop 0,5 ATR, salida 16:30, dos por día como máximo.
- **Percentiles:** contra los días DESC anteriores, igual que en REP.
- No se quitan metales, energía ni ningún otro mercado por lo visto en REP, y no se usa el filtro de cuatro condiciones.

## Decisión declarada antes de leer

- Decide sólo HOLDOUT: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto con costo adverso > 0; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0. Por A6-2 no confirma ni pone dinero por sí sola.
- La vara es más estricta que la de REP (0,10), como en las demás lecturas de HOLDOUT. Si p queda entre 0,05 y 0,10 se dice que habría pasado la de REP, sin cambiar el veredicto.
- **Descriptivo, no decide:** REP y HOLDOUT juntos, oro y resto por separado, familias, lados, épocas, años, cinco minutos tarde y todas las operaciones sin tope.
- No se ajusta nada después de leer, ni se leen vecinos. El nivel de LORD++ se publica aparte.
- Lo esperado en 54 meses: unas 870 operaciones; entre +11 y +106 R con el efecto de REP, entre −41 y +46 R sin efecto.

## Lo que hay que saber para auditarla

- **Selección:** la regla se eligió mirando DESC. REP no la eligió, y el efecto bajó de 0,097 a 0,069 R.
- **Los precios de HOLDOUT ya sirvieron de pasado** para rangos y promedios, sin mostrar resultados. ORO_MADRUGADA y METALES_03 leyeron antes HOLDOUT con otras reglas nocturnas en metales.
- **`leer.py ensayo`** recorre lo mismo con REP: devuelve las 561 operaciones y el p publicados. En cada corrida se exige que DESC reproduzca sus 2.030 operaciones.

K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en HOLDOUT contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: noches movidas de los mismos mercados sin las otras dos condiciones.
Encaje: cuenta=intradia_prop; ops_mes=16.6; ops_rep=870; potencia_rep=0.51; bruto_sd=0.14
Frecuencia: ~16 operaciones por mes, en ~10 días.
