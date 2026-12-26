# Pre-registro: canasta_total_rep_holdout_20261226 (`CANASTA_TOTAL`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-26
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-26: «Estimo que se deberían abrir todas las anteriores como si fueran una canasta. […] Hace 1 estrategia conjunta con todas y abrila. Calcula la correlación entre ellas».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `config/estrategias.json`; `panico_rep_holdout_20261226`, `orb_contexto_nq_holdout_20261226`, `ruptura_previa_nq_rep_20261226`; `canasta_4p_rep_20261222`.
Cambio respecto a falla previa: la canasta de 4 patas del 22-dic no ganó en REP con otras reglas. Ésta junta 15 reglas casi independientes, que solas no tenían potencia para leerse.
Potencia previa: remuestreo de los 143 meses DESC a 105 meses, p <= 0,05: 1,00 con el efecto medido, 0,87 con la mitad, 0,58 con un tercio, 0,03 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** cada pata cobra por otro motivo (liquidez tras caídas, seguro caro en opciones, reapertura de metales, exceso de energía, calendario de la Fed y de fin de mes). Si varias son ciertas a medias, juntas se ven aunque ninguna se vea sola.
- **Cómo podría refutarse:** resultado <= 0 en los meses nuevos, o que no supere a las mismas patas operando en otras fechas.

## Regla congelada (`FICHAS.json` sha256 `0c9e2afc86212674…`; `PESOS.json` `ff7822eb42a5f548…`; código y datos en `SELLOS.json`)

- **15 patas sin leer, las que deciden:** NOCHE_ARRIBA, IBS_CON_MIEDO, IBS_SESION, REVERSION_DE_DIA, DEVUELVE_CON_MIEDO, SKEW25, PCR30, PRIMA_QQQ, METALES_03, ORO_MADRUGADA, ENERGIA_AL_REVES, SIGUE_FED, TESTIMONIO, TESOROS_FIN_MES y TERCER_VIERNES.
- **3 patas ya leídas hoy,** sólo en la canasta completa descriptiva: ORB_NQ (con costo de MNQ), RUPTURA_PREVIA y PANICO.
- **Afuera:** DEVUELVE y METALES_02 (sus operaciones contienen a las de otra pata), YEN_PAGO (falta el dato) y las que ya gastaron HOLDOUT antes de hoy (IBS_US2, C2VZ, PRE_FOMC).
- **Peso:** riesgo parejo. Cada pata se divide por el desvío de su resultado mensual en DESC y el total se lleva a 10 % anual de desvío en DESC. No se eligió entre esquemas de pesos ni se sacó ninguna pata por su resultado.
- Dentro de una pata, el día es el promedio de sus mercados. Una operación de varios días cuenta si entra y sale en el mismo bloque.
- En DESC: 18,9 % por año a 10 % de desvío, Sharpe 1,89, correlación mensual media 0,05.

## Decisión declarada antes de leer

- Decide la canasta de las 15 sin leer, en REP y HOLDOUT juntos: `A_FAVOR` si el total es > 0, p mensual <= 0,05 y el resultado con costo adverso > 0; `NO_CONCLUYE` si es > 0 sin llegar; `EN_CONTRA` si es <= 0. Por A6-2 no confirma ni cambia tamaño por sí sola.
- **El veredicto es de la canasta entera.** Los números por pata son descriptivos: no se eligen ganadoras con ellos ni se cambian los pesos.
- **Descriptivo:** canasta completa de 18, REP y HOLDOUT por separado, tramos de años, resultado sin cada pata, y correlaciones en toda la historia y en los meses nuevos.
- Lo esperado: 14 a 23 % por año con el efecto medido, 4 a 14 % con la mitad. Con selección tan amplia, lo razonable es la mitad o menos.

## Lo que hay que saber para auditarla

- **Selección:** cada pata se eligió en DESC entre muchas ideas. El Sharpe de 1,89 está inflado. Ocho de las 15 patas ya eran pistas débiles, con t menor que 2 en su ficha.
- **Los meses no son del todo vírgenes:** REP se leyó para IBS por sesión, y HOLDOUT para el IBS del Dow y el Russell. Las demás patas no se leyeron.
- **Las opciones llegan a diciembre de 2025:** en 2026 esas tres patas no operan.
- **Operaciones de varios días:** NOCHE_ARRIBA, IBS_CON_MIEDO y TESOROS_FIN_MES cruzan noches; no entran en una cuenta que obliga a cerrar todos los días.
- **Antes de registrar** no se mostró ni guardó nada de REP ni de HOLDOUT; el ensayo publica sólo DESC.

K68: excluye — sesión con empalme roll_nt8, la siguiente y las que siguen a un hueco.
Diagnóstico de mecanismo: no aplica — una canasta fija, sin grilla en esta campaña.
Pregunta 1: resultado mensual de la canasta en REP y HOLDOUT juntos contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: las mismas patas en igual cantidad de días sin señal.
Encaje: cuenta=swing_prop; ops_mes=30; ops_rep=3100; potencia_rep=0.87; bruto_sd=0.15
Frecuencia: ~30 días de pata por mes en DESC; ~3.100 en 105 meses.
