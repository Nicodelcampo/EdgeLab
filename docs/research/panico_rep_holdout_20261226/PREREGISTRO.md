# Pre-registro: panico_rep_holdout_20261226 (`PANICO_INDICES`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Dale» a «¿Congelo PÁNICO y abro REP y HOLDOUT juntos?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-PANICO-CAIDA-MAS-MIEDO-SESION; F-PANICO-INTENSIDAD-VIX; F-CAIDA-FUERTE-SESION; `caida_fuerte_rep_20261221`; `holdout_a6_ibs_donch_20261212`.
Cambio respecto a falla previa: comprar tras una caída fuerte, sola, perdió en REP (−0,057 R). Acá se exige además que el miedo esté caro, y sin miedo la caída tampoco ganaba en DESC.
Potencia previa: remuestreo de los 144 meses DESC a 105 meses, p <= 0,05: 0,97 con el efecto medido, 0,48 con la mitad, 0,03 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** tras una caída con la protección cara hay ventas obligadas (márgenes, control de volatilidad) y coberturas que se desarman; quien compra esa noche cobra por dar liquidez.
- **Cómo podría refutarse:** neto <= 0 en los meses nuevos, o un neto que no supere al de comprar en los días sin señal.

## Regla congelada (`FICHA.json`, sha256 `88177b8b52bf4503…`; código y datos en `SELLOS.json`)

- ES, NQ, YM y RTY. Al cierre de ayer, 3 o más de 10 motivos de caída y 2 o más de 4 de miedo (`edgelab/live_swing/devuelve_cierre.py`). Compra 18:05, vende 15:55 de Nueva York. Sin stop.
- **Unidad: el día**, promedio de los índices con señal. 1 R es el rango verdadero medio de 20 sesiones. Costo de micros. Toda la historia disponible, desde 2006.
- En DESC, con la historia continua: 234 días, 643 operaciones, neto +0,173 R por día, Sharpe 1,08.

## Decisión declarada antes de leer

- Decide REP y HOLDOUT juntos: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto con costo adverso > 0; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0. Por A6-2 no confirma ni cambia tamaño por sí sola.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, tramos de años, cada índice y la regla entera.
- No se ajusta nada después de leer ni se leen vecinos (otros umbrales de caída o miedo, otra salida, otro índice). El nivel de LORD++ se publica aparte.
- Lo esperado: unos 171 días; entre +18 y +42 R con el efecto medido, entre +3 y +26 R con la mitad.

## Lo que hay que saber para auditarla

- **Selección:** la combinación se escribió después de ver las parejas de motivos en DESC. El efecto está inflado. 2022 y 2023 pierden en DESC.
- **Los meses no son vírgenes para la idea:** en REP se leyó la caída fuerte (perdió) y la compra tras IBS bajo; en HOLDOUT se leyó IBS en YM, RTY y EMD, y la compra nocturna con volatilidad. La combinación, no.
- **Antes de registrar** no se calculó ni contó nada de REP ni de HOLDOUT; el ensayo muestra sólo DESC.
- **Verificación en DESC:** una versión rehecha desde los minutos coincide a un centésimo de R en 642 de 643 operaciones. Sale del repo sólo el calendario de cambios de contrato y huecos.
- El VIX3M tiene huecos antes de 2008: ahí ese motivo de miedo cuenta como no cumplido.

K68: excluye — sesión con empalme roll_nt8, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP y HOLDOUT juntos contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: la misma compra en días sin señal.
Encaje: cuenta=intradia_prop; ops_mes=4.5; ops_rep=469; potencia_rep=0.97; bruto_sd=0.24
Frecuencia: ~1,6 días por mes, ~4,5 operaciones de índice por mes; ~171 días en 105 meses.
