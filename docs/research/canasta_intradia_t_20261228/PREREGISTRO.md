# Pre-registro: canasta_intradia_t_20261228 (`CANASTA_TRZ`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-28
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5 desde 2020, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-28: a «¿armo la canasta con DESC, REP y HOLDOUT, sin usar nada desde octubre?» respondió «Si y determina si conviene t original o esta».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `combinaciones_intradia_20261227`; `t_siete_causas_20261228`; F-FUNDEDSYNC-SIN-HOLDOUT-A5-PARA-VARIANTES-B; F-FTMO-DOS-FASES-TRZ-INTRADIA.
Cambio respecto a falla previa: ninguna falla previa de T+R+Z; es la primera vez que la canasta la elige una cuenta fija y no una persona.
Potencia previa: remuestreo de los meses DESC: 1,00 con la ventaja medida, 0,75 con la mitad, 0,05 si no hay ventaja.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** las reglas entran por motivos y a horas distintas en la apertura del Nasdaq, donde hay flujos obligados. Si cada una tiene algo de ventaja y pierden en días distintos, juntas dan una cuenta más pareja.
- **Cómo podría refutarse:** que T, R y Z juntas no ganen fuera de DESC, o que sean menos parejas que T sola.

## Regla congelada (`PLAN.json`, `leer.py`, `patas_trz.py`)
- T, R y Z en NQ sin cambios, un micro cada una. Las eligió en DESC desde 2020 una cuenta fija entre 383 combinaciones de ocho reglas (`IDEAS.md`).
- Dólares por día, al precio de hoy (28.402,75) y con el costo de hoy.
- DESC desde 2020: +1.840 USD por mes (t 5,6; Sharpe 2,96). Está inflado: es lo elegido entre 383. Eligiendo con la mitad de los años, la elegida quedó en los puestos 20 y 65 de 383 en la otra mitad.

## Qué se vio y qué no
- T, R, Z, Som, Franklin y V ya se vieron en REP y HOLDOUT por separado y en estudios de cartera; ORB_NQ y RUPTURA_PREVIA tienen sus lecturas gastadas. T con causas se leyó hoy.
- Por eso esta lectura es más débil que una virgen: dice si la canasta aguanta, no descubre nada.
- El último holdout no se usa. Se vieron curvas de octubre a diciembre de nueve reglas antes de este trabajo y por eso no se eligió a mano.

## Decisión, escrita antes de leer
- `A_FAVOR`: T+R+Z gana neto con p ≤ 0,05 (meses enteros remuestreados), sigue ganando con costo adverso y su Sharpe supera al de T sola.
- `EN_CONTRA`: no gana neto.
- `NO_CONCLUYE`: lo demás.
- **T original o con causas, dentro de la canasta:** conviene con causas sólo si, en REP y HOLDOUT, sube el Sharpe, deja más en 12 meses de Lucid Flex 50K con la mitad de la ventaja, y la cuenta no pierde más de 5 puntos más seguido. Si falla una, original. En DESC da original: Sharpe 3,04 contra 2,96 y +170 USD, pero pierde 44 % contra 36 %.
- Se informan también las ocho juntas y cada pata, sin decidir nada con ellas.

- `leer.py ensayo` carga sólo resultados de DESC. Al leer se exige que DESC reproduzca estos números.

K68: excluye — la sesión de un empalme roll_nt8 y la siguiente.
Diagnóstico de mecanismo: no aplica — reglas fijas, sin grilla en esta campaña.
Pregunta 1: neto por día de T+R+Z con costo adverso.
Pregunta 2: si juntarlas la hace más pareja que T sola y cuánto pone cada una.
Encaje: cuenta=intradia_prop; ops_mes=22; ops_rep=705; potencia_rep=0.75; bruto_sd=0.19
Frecuencia: unos 19 días con operación por mes.
Lectura en dos preguntas: la primera es si la canasta gana neta; la segunda, si es más pareja que T sola.
