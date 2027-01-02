# Pre-registro: doble_pico_rep_holdout_20261227 (`DOBLE_PICO_METALES`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-27
Etapa del embudo: EF4 (**una sola lectura conjunta de `REP` y `HOLDOUT`** de A5, bajo A6-2; `TERMINAL >= 2026-10-01` sellado). Autorizada por Nico el 2026-12-27: «Si y luego abrilo y holdout también», en respuesta a «¿Paso el doble pico por ese control antes de abrir su REP?».
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: F-ORO-DOBLE-PICO, F-PLATA-NOCHE-DOBLE-PICO, F-ORO-MADRUGADA-PICOS-POR-DELANTE, F-MESETA-NO-ES-REPLICA; `oro_picos_versiones_20261227`; `canasta_total_rep_holdout_20261226` (ORO_MADRUGADA sin filtro, ya leída).
Cambio respecto a falla previa: ORO_MADRUGADA sin filtro dio +0,097 ATR en REP y −0,021 en HOLDOUT. Acá sólo se opera con doble pico por delante, filtro elegido en DESC y nunca mirado en esos meses, y se suma la plata.
Potencia previa: remuestreo de los 111 meses DESC a 85, p <= 0,05: 0,97 con el efecto medido, 0,51 con la mitad, 0,24 con un cuarto, 0,04 sin efecto.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** arriba de los máximos (o abajo de los mínimos) donde el precio ya giró dos veces, en épocas distintas, se juntan los stops de quienes operaron contra ese nivel. Un movimiento de la noche que ya va hacia ahí los obliga a cerrar a favor del movimiento.
- **Cómo podría refutarse:** neto <= 0 en los meses nuevos, o que con doble pico no rinda más que sin él.

## Regla congelada (código en `SELLOS.json`)

- **Oro desde Shanghái:** si de 19:00 a 15:00 de Shanghái se movió más de 0,3 ATR, se sigue. Si ese día no hay operación, **oro a las 03:00** de Nueva York, por lo que se movió desde las 18:00.
- **Plata a las 03:00,** igual.
- **Doble pico:** picos de giro de 15 minutos a menos de 0,25 ATR por delante, de las últimas 5 sesiones (8 velas por lado) **y** de 6 a 15 sesiones atrás (4 velas por lado). Cada cuenta tiene que superar la mediana de las operaciones DESC anteriores de esa pata (mínimo 60).
- Stop 0,75 ATR de 20 sesiones. Salida 16:30. Costo de MGC y SIL.
- **Unidad: el día,** promedio de los metales que operan. 1 R son 0,75 ATR.
- En DESC, con el corte causal: 332 días, neto +0,152 R por día (t 3,6), 3,0 días por mes.

## Control previo de evidencia independiente (`CONTROL.json`, sólo DESC)

- **Elegir en unos meses y medir en otros:** el mejor de 253 filtros elegido en la mitad de los meses conserva +0,164 R de +0,222 en la otra, y supera a no filtrar (+0,059) el 96 % de las veces.
- **Azar:** repitiendo toda la búsqueda con los resultados barajados, p 0,0007.
- **En contra:** los 253 filtros se parecen (correlación mensual mediana 0,80). Oro y plata, los 59 días que operan juntos, casi son lo mismo (0,82).

## Decisión declarada antes de leer

- Decide REP y HOLDOUT juntos: `A_FAVOR` si neto > 0, p mensual <= 0,05 y neto con costo adverso > 0; `NO_CONCLUYE` si neto > 0 sin llegar; `EN_CONTRA` si neto <= 0.
- **Aunque dé `A_FAVOR`, es orientativa:** los días del oro son parte de los que ya leyó la regla sin filtro. No habilita dinero real por sí sola.
- **Descriptivo, no decide:** REP y HOLDOUT por separado, oro y plata, épocas, lados y cinco minutos tarde.
- No se ajusta nada después de leer ni se leen vecinas. El nivel de LORD++ se publica aparte.
- Lo esperado en 85 meses: unos 254 días; entre +5 y +33 R con la mitad del efecto, entre −14 y +13 R sin efecto.

## Lo que hay que saber para auditarla

- **Selección:** el filtro se eligió entre 22 versiones y 21 parejas; la plata se destacó entre 14 mercados y dos horas. El control no descuenta la elección de la plata ni la de la hora.
- **`leer.py simulacro`** recorrió toda la lectura con meses DESC en lugar de los nuevos. Al leer se exige que DESC reproduzca `OPS_DESC.csv.gz`.

K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
Diagnóstico de mecanismo: no aplica — una regla fija, sin grilla en esta campaña.
Pregunta 1: neto mensual en REP y HOLDOUT juntos contra cero, una prueba; LORD++ aparte.
Pregunta 2: exceso sobre el placebo: noches movidas de los mismos metales sin doble pico.
Encaje: cuenta=intradia_prop; ops_mes=3.0; ops_rep=254; potencia_rep=0.51; bruto_sd=0.2
Frecuencia: ~3 días por mes, por debajo del mínimo de 4. Va con excepción sólo para esta campaña (`config/necesidades.json`), por orden directa de Nico.
