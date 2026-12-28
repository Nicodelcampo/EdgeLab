# Pre-registro: acompanadas_rep_holdout_20261228 (`RUPTURAS_ACOMPANADAS`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-28
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-28: «Si» a «¿Leo una vez REP y HOLDOUT para T y ORB_NQ acompañadas?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-T-Y-ORB-ACOMPANADAS (PISTA_VIVA); `grupo_rupturas_20261228`; `confluencia_20261119`.
Cambio respecto a falla previa: `confluencia_20261119` probó que Som, Franklin, RQ5 y RQ6 se confirmaran entre ellas y no ganó neto. Acá las que operan son T y ORB_NQ, que no estaban, y las otras sólo avisan.
Potencia previa: remuestreo de los meses DESC a 105 meses nuevos con la decisión de abajo: 0,99 con la diferencia medida, 0,59 con la mitad, 0,04 si estar acompañada no cambia nada.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** cada regla sigue el movimiento de la mañana con un aviso distinto. Si otra ya entró para el mismo lado y no la sacaron, el movimiento empezó antes y nadie lo dio vuelta: hay más operadores del lado contrario obligados a cerrar.
- **Cómo podría refutarse:** que las acompañadas no ganen neto, o no rindan más que las solas.

## Regla congelada (`PLAN.json`, `leer.py`; código y datos en `SELLOS.json`)
- Operan T (módulo sin cambios) y ORB_NQ (su ficha), en NQ.
- **Acompañada:** al abrir el minuto de entrada hay al menos otra regla del grupo (Som al cierre, Franklin, RQ5 de fábrica, ORB_NQ, T) que entró en un minuto anterior, no cerró y, sumando, va para el mismo lado.
- Neto en rangos medios de 20 días, con el costo de hoy.
- DESC: 2.339 acompañadas a +0,0482 (t 5,7) contra −0,0057 en las 1.209 solas; diferencia dentro de cada regla +0,0569. Desde 2018, +0,0623 contra +0,0095.

## Decisión, escrita antes de leer
- Deciden REP y HOLDOUT juntos, todos los años, T y ORB_NQ juntas.
- `A_FAVOR`: las acompañadas ganan neto con p <= 0,05, siguen ganando con costo adverso, y rinden más que las solas dentro de cada regla con p <= 0,05 (meses enteros remuestreados).
- `EN_CONTRA`: no ganan, o no rinden más que las solas.
- `NO_CONCLUYE`: lo demás.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, cada regla, antes y desde 2018, por año.
- No se ajusta nada después de leer ni se prueban otras compañeras.

| Si la verdad es | A_FAVOR | NO_CONCLUYE | EN_CONTRA |
|---|---|---|---|
| la diferencia medida | 99 % | 1 % | 0 % |
| la mitad | 59 % | 38 % | 3 % |
| no cambia nada | 4 % | 46 % | 50 % |

## Qué ya se había visto
- T, ORB_NQ, Som, Franklin y RQ5 ya se leyeron enteras en REP y HOLDOUT. **Que ganen no es noticia; lo nuevo es la diferencia entre acompañadas y solas**, que nunca se calculó ahí. Es evidencia más débil que una virgen.
- La condición estaba escrita antes de medir en DESC, pero T y ORB_NQ se eligieron entre ocho tablas después de ver que eran las que más mejoraban: su diferencia está inflada (en las ocho juntas era +0,043).
- En otras diez reglas que siguen el movimiento el efecto fue débil (+0,014, t 1,8).

## Avisos
- `leer.py ensayo` descarta sin mirar todo lo que no sea DESC. Al leer se exige que DESC reproduzca las 2.339 operaciones.
- `verificar.py` rehace aparte, desde velas crudas, los minutos, los precios y quién estaba abierto; en DESC dio lo mismo.
- Las operaciones quedan sólo en local; se publican totales.
- En la cuenta prop la mejora no estaba clara en DESC: `A_FAVOR` no habilita dinero real por sí solo.

K68: excluye — la sesión de un empalme roll_nt8 y la siguiente.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por operación de las acompañadas, con costo adverso.
Pregunta 2: diferencia contra las solas de la misma regla.
Encaje: cuenta=intradia_prop; ops_mes=16.6; ops_rep=1742; potencia_rep=0.59; bruto_sd=0.15
Frecuencia: unas 16,6 operaciones acompañadas por mes entre las dos; desde 2018, unas 20.
Lectura en dos preguntas: la primera es si las acompañadas ganan neto; la segunda, si ganan más que las solas.
