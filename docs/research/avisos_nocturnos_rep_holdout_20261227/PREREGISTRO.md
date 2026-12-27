# Pre-registro: avisos_nocturnos_rep_holdout_20261227 (`AVISOS_NOCTURNOS_INDICES`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Si» a «¿autorizás leer REP y HOLDOUT una sola vez para comprobar si un solo aviso tampoco gana ahí?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-UN-SOLO-AVISO-NOCTURNO-NO-PAGA; `avisos_tamano_20261227`, `tendencia_en_rebanadas_20261227`, `miedo_unico_20261226`.
Cambio respecto a falla previa: no viene de una falla. Las ocho reglas ya se leyeron en REP y HOLDOUT por separado; lo nuevo es separar las noches por cantidad de avisos.
Potencia previa: remuestreo de los 109 meses DESC a 80 meses: 0,92 con el efecto medido, 0,48 con la mitad, 0,06 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** quien vende cobertura o baja riesgo tras una caída deja al índice barato de noche. Cuando varias medidas distintas lo marcan a la vez, la presión es mayor; una sola puede ser ruido.
- **Cómo podría refutarse:** que un aviso solo rinda igual o más por contrato que dos o más, o que un aviso solo gane de forma clara.

## Regla congelada (`FICHAS.json`, sha256 `451dfc1bf658dedd…`; código y datos en `SELLOS.json`)

- Ocho reglas que compran el índice de noche: IBS_SESION, PANICO, SKEW25, PCR30, PRIMA_QQQ, TESTIMONIO, PRE_FOMC y C2VZ, cada una con su entrada, salida y stop de catálogo. Un contrato por regla.
- **Unidad: la noche**, neto promedio por contrato, en rangos medios de sesión (ATR). Desde 2011. Costo de MES de hoy en proporción al precio.
- **Decide ES solo.** NQ, YM y RTY son descriptivos: se mueven con ES.
- En DESC: dos o más +0,138 (467 noches), uno −0,002 (883), diferencia +0,139.

## Decisión declarada antes de leer

- Decide REP y HOLDOUT juntos, la diferencia por noche entre dos o más y uno. `A_FAVOR` si la diferencia es > 0 con p <= 0,05 (meses enteros remuestreados) y dos o más gana neto con costo adverso; `EN_CONTRA` si la diferencia es <= 0 o si un aviso solo gana con p <= 0,05; `NO_CONCLUYE` en el resto.
- **Aunque dé `A_FAVOR`, es orientativa:** los meses no son vírgenes para ninguna de las ocho reglas. No habilita dinero por sí sola.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, dos épocas, años, los otros tres índices, cada regla sola o acompañada, y comprar 18:30 a 15:55 según 0, 1, 2 o 3 avisos.
- No se ajusta nada después de leer ni se leen vecinos (otro mínimo de avisos, otra lista de reglas). El nivel de LORD++ se publica aparte.
- Lo esperado: unas 343 noches con dos o más y 648 con uno.

## Lo que hay que saber para auditarla

- **Selección:** que un aviso solo no paga se vio en DESC, en las mismas noches que eligieron las reglas. El resultado por separado de las ocho en REP y HOLDOUT ya es público, así que el promedio general no es una sorpresa; el reparto por cantidad de avisos no se calculó nunca ahí.
- **`leer.py ensayo`** carga sólo resultados de DESC. En la lectura se exige que DESC reproduzca `avisos_tamano_20261227/PROPIAS.csv`.
- Es la primera lectura de esta familia, pero hereda las de sus ocho reglas.

K68: excluye — la sesión con empalme roll_nt8 y la siguiente a un hueco no operan.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto por noche con dos avisos o más, con costo adverso, en REP y HOLDOUT juntos.
Pregunta 2: diferencia contra las noches con un solo aviso y contra comprar todas las noches sin aviso.
Encaje: cuenta=capital_propio; ops_mes=10.6; ops_rep=850; potencia_rep=0.92
Frecuencia: ~4,4 noches por mes, ~10,6 operaciones por mes con dos avisos o más.
