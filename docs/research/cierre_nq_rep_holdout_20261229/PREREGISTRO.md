# Pre-registro: cierre_nq_rep_holdout_20261229 (`CIERRE_NQ_CON_TENSION`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-29
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-29: «Si y pásame la curva» a «¿Abro REP y HOLDOUT juntos, una sola vez, para la regla del cierre del Nasdaq?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-CIERRE-NQ-CON-TENSION-SUMA-A-T-Y-ORB (PISTA_VIVA); F-EOD-MOM-M1-FRICCION; F-FLUJO-OBLIGADO-CIERRE-EXISTE-NO-PAGA.
Cambio respecto a falla previa: `F-EOD-MOM-M1-FRICCION` siguió la última media hora todos los días y el costo se la comió. Acá se opera sólo con tensión en las opciones y desde las 15:02, y los días sin tensión quedan como comparación.
Potencia previa: remuestreo de los meses DESC a 35 meses nuevos con la decisión de abajo: 0,89 con lo medido, 0,41 con la mitad, 0,16 con 30 %, 0,04 si la tensión no deja nada.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** con el VIX alto, quienes vendieron opciones y los fondos que controlan su riesgo tienen que comprar o vender a favor del día antes de las 16:00.
- **Cómo podría refutarse:** que con tensión no gane neto, o no rinda más que en los días sin tensión.

## Regla congelada (`PLAN.json`, `leer.py`; código y datos en `SELLOS.json`)
- A las 15:00 de Nueva York se mira si el Nasdaq subió o bajó desde las 09:30.
- **Tensión:** el VIX de la última rueda publicada antes de hoy cerró sobre 22, o el VIX9D cerró sobre el VIX.
- Entra para ese lado en la apertura de las 15:02, stop de 118 puntos, sale en la apertura de las 15:55. Un micro, neto de costos.
- DESC desde 2020: 375 operaciones, +23,36 USD (t 3,1), contra −3,00 en los 504 días sin tensión.

## Decisión, escrita antes de leer
- Deciden REP y HOLDOUT juntos, desde 2020.
- `A_FAVOR`: con tensión gana neto con p <= 0,05, sigue ganando con costo adverso, y rinde más que sin tensión con p <= 0,05 (meses enteros remuestreados).
- `EN_CONTRA`: no gana, o no rinde más que sin tensión.
- `NO_CONCLUYE`: lo demás.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, por año, 2012-2019, compras y ventas, y la suma con T y ORB_NQ.
- No se ajusta nada después de leer ni se prueban otros niveles u horas.

| Si la verdad es | A_FAVOR | NO_CONCLUYE | EN_CONTRA |
|---|---|---|---|
| lo medido | 89 % | 10 % | 0 % |
| la mitad | 41 % | 51 % | 7 % |
| 30 % | 16 % | 58 % | 25 % |
| nada | 4 % | 42 % | 55 % |

## Qué ya se había visto
- Esta regla nunca se leyó en REP ni en HOLDOUT. Los meses sí se usaron con otras reglas del Nasdaq (T, ORB_NQ y varias más), así que se sabe cómo fueron en general.
- Codex la eligió entre muchas en DESC y con esa cuenta no pasaba la corrección: es esperable que afuera rinda bastante menos.
- Empieza en 2020 porque de 2012 a 2019 dio cero en DESC. Ese corte se eligió mirando los datos.

## Avisos
- `leer.py ensayo` sólo opera DESC. Al leer se exige que DESC reproduzca las 375 operaciones.
- `verificar.py` rehace aparte, desde velas y VIX crudos, el lado, la tensión, el stop y el precio; en DESC dio lo mismo.
- `A_FAVOR` no habilita dinero real por sí solo: sola no alcanza para una cuenta prop, sirve al lado de T y ORB_NQ.

K68: excluye — la sesión de un empalme roll_nt8 y la siguiente.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por operación con tensión, con costo adverso.
Pregunta 2: diferencia contra los días sin tensión, misma regla.
Encaje: cuenta=intradia_prop; ops_mes=8.2; ops_rep=285; potencia_rep=0.41; bruto_sd=0.18
Frecuencia: unas 8,2 operaciones por mes desde 2020.
Lectura en dos preguntas: la primera es si gana neto con tensión; la segunda, si gana más que sin tensión.
