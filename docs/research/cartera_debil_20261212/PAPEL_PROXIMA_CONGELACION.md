# Papel para la próxima congelación de la cartera débil (2026-12-12)

Estado: REGISTRO DE PAPEL. No cambia la cartera congelada ni su tamaño.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Cartera vigente: `docs/research/forward_eproceso_20261211/CARTERA_DEBIL.json` (v2, congelada una sola vez el 2026-12-12, PR 221). Este archivo no la toca: `cartera_debil_uso.congelar` se niega a pisarla y la regla es no recongelar por una variante.
Máquina: `PAPEL_PROXIMA_CONGELACION.json`, en esta misma carpeta.

## Línea de papel: IBS con umbral de entrada 0,20 en YM (`IBS_U20__YM`)

- Qué es: la madre IBS (compra a las 15:55 de Nueva York si la IBS de 09:31 a 15:55 es menor que 0,10; vende a las 15:55 del primer día con IBS mayor que 0,5; tope de 10 sesiones) con un solo cambio: el umbral de entrada pasa de 0,10 a 0,20. Sólo en YM.
- De dónde sale: lote 9 de la ronda 2, familia `IDEAS_BARATAS_VARIANTES_L9`, 34 pruebas contadas en el registro global antes de correr. Plan `docs/research/ideas_baratas_20261212/LOTE9_VARIANTES_DESC.md`; resultado `RESULTADO_LOTE9_VARIANTES_DESC.md` (sha256 del texto de `leer` `b0c1147c…`), ambos en el PR 211 (rama `claude/generador-ronda2-20261211`, commit `fec590031`).
- Números DESC (REP no se leyó): 352 operaciones, 2,44 por mes, +0,122 R neto por operación, +0,298 R por mes, t 2,76, IC90 del Sharpe +0,41 a +1,25, GANA, nominada por BH a q 0,10. Contra su madre `IBS__YM` (199 operaciones, +0,130 R por mes, NO_CONCLUYENTE), pareado por mes: +0,168 R por mes, IC 95 % +0,043 a +0,292.
- Por qué sólo YM: en ES y NQ la variante también gana, pero su diferencia con la madre cruza 0 (ES −0,069 a +0,216; NQ −0,039 a +0,293), así que la regla del plan deja a la madre como pata. En EMD y RTY no gana.
- Cómo entra al papel: pata dependiente de la familia IBS (Carril 2), no evidencia independiente. Peso 0, sin tamaño. Se registra día a día al lado de la cartera, con el mismo motor del forward y los mismos ticks de YM.
- Qué cambia en la próxima congelación: si el forward la sostiene, `IBS_U20__YM` reemplaza a YM dentro de `IBS__INDICES` (no se suma: comparten casi todas las entradas). El peso lo vuelve a fijar la regla de la cartera con DESC+REP y el forward, no este registro.
- Código: `edgelab.generador_prior.forward_cartera_r2.ibs_u20_ym(F, desde, hasta)`, con la misma firma que `ibs_indices`. `ops_familia` toma `umbral`: con None es la madre congelada sin cambios (`forward_ideas_baratas.ops_ibs`); con 0,20 usa `_ibs_umbral`, que con el umbral de la madre da exactamente las mismas operaciones y el mismo corte (lo prueba `tests/research/test_forward_cartera_r2.py`). La línea está en `forward_cartera_r2.PAPEL`, no en `CELDAS`: el congelado no la ve.

## Pendiente de fuente: IBS en el DAX (`IBS__DAX`)

- Lote 8 de la ronda 2 (PR 211, commit `aa3e61b84`, sha256 del texto `a9595c88…`): 114 operaciones, 1,54 por mes, +0,216 R neto por operación, t 2,60, IC90 del Sharpe +0,40 a +1,69, GANA en DESC; π 0,1071, P(real) 0,54 en la cartera provisional.
- Estado: PENDIENTE_FUENTE. No entra ni al papel: el forward no tiene una fuente versionada del DAX (la medición usó Dukascopy y no hay espejo diario sellado). Antes de cualquier congelación hace falta una fuente diaria del DAX que cumpla la misma regla de completitud que el registrador de NT8 (o el contrato FDAX/FDXM en NT8 si la cuenta lo trae).
- Es otra pata dependiente de la familia IBS, igual que YM: no es una regla nueva.

## EMD

EMD va en su propio PR (227): suma el contrato al registrador diario de NT8. No se repite acá.

Frecuencia: la línea de papel de YM espera unas 2,4 operaciones por mes; el DAX, cuando tenga fuente, unas 1,5.
