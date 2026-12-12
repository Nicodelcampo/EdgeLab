# Lote 7 de la ronda 2: lectura REP única de las celdas NT8 de las tandas T1 y T2 (2026-12-12)

Estado: PLAN DE CORRIDA, escrito y commiteado antes de leer REP. No agrega pruebas: las 32 celdas ya están contadas en `IDEAS_BARATAS_T1`
(40) e `IDEAS_BARATAS_T2` (72), cuyos pre-registros (`PREREGISTRO.md`, `PREREGISTRO_T2.md`, PR 224) declaran las etapas EF2 (DESC) y
EF3 (REP) y la regla de decisión. Este documento sólo fija cómo y cuándo se lee REP, después de haber visto DESC (`RESULTADO_LOTE6_DESC.md`).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Rama `claude/generador-ronda2-20261211` (PR 211).

## Una sola lectura
- REP de estas celdas se lee **una vez**: una corrida de `python tools/kaggle_ideas_baratas_desc_20261212.py --bloque REP` en un notebook
  privado de `nicolasbuttaro` sobre `edgelab-nt8-m1-futuros`. Si la corrida falla por un error de ejecución (no por el resultado), se
  relanza el mismo script y el fallo queda anotado acá; nunca se relanza con cambios después de ver un número de REP.
- Mismo código, mismas 32 celdas, misma semilla (20261212), mismos umbrales y costos que el lote 6. Lo único que cambia son los tramos
  que el lector deja pasar: sesiones hábiles con `a5_bloque == "REP"` hasta el 2026-09-30 (39 tramos; el embargo queda afuera), con su
  huella verificada dentro del notebook. Nada de DESC cambió después de mirarlo: ninguna celda se agrega, se saca ni se ajusta.
- Quedan fuera, como en el lote 6 y por los mismos motivos: `PRE_FERIADO__ES_RTY` (su REP queda para quien implemente esa regla),
  `RUPTURA_SEMANAL__CANASTA9`, `VIX_ALTO__ES` y `VIX_ALTO__RTY` (el VIX está en el dataset, según el hilo de ideas baratas, pero sumarlo
  sería código nuevo después de ver DESC). Las celdas fuera de NT8 (USDJPY, cruces del yen, DAX, CAC) son de otro lector.

## Regla de decisión (la del pre-registro, sin cambios)
- Cartera débil definitiva de la tanda: `cartera_debil_uso.elegibles` y `armar_cartera` con las medidas de DESC **y** REP juntas y π de
  `presupuesto.prior`; sale a `CARTERA_DEBIL.json` del forward y el freno por celda decide en vivo. No se confirma ninguna celda: ninguna
  tiene potencia para eso (pre-registro, β 0,07–0,27).
- Refutaciones del pre-registro, en DESC+REP: media igual peso ≤ 0 con IC 95 % que excluye +0,02 R; lote B contra su placebo de momento;
  ninguna celda en la cartera.
- IBS en índices (ES, YM, RTY, EMD) es la transferencia sin tocar de la regla de NQ (F-ATH-IBS-NQ-REPLICA) y comparte mecanismo con
  Carril 2: en la cartera y en FACTORES cuenta como pata de esa familia (dependiente), no como evidencia nueva.
- La lectura por clase de activo se repite en REP, descriptiva, con las mismas reglas que en el lote 6.

Justificación económica: la de cada celda en los pre-registros (provisión de liquidez tras sesión vendedora en IBS, rolo de fondos de
materias primas, temporada de resultados, reversión y continuación de corto plazo).
Cómo podría refutarse: las refutaciones del pre-registro de arriba, con DESC+REP.
Antecedentes: los de `PREREGISTRO.md` y `PREREGISTRO_T2.md`; resultado DESC en `RESULTADO_LOTE6_DESC.md`.
Potencia previa: la de los pre-registros (`presupuesto.potencia_lapiz` por celda); sin potencia de confirmación, decide el valor esperado.
Diagnóstico de mecanismo: el del lote 6 (tenencias por regla y número efectivo), repetido en REP.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC y REP, filtro dentro de Kaggle), §3 (fricción canónica), K68 (empalmes excluidos).
Frecuencia: la del lote 6, entre 0,1 y 2,9 operaciones por mes por celda; ≈ 31 por mes sumando todas.
Lectura en dos preguntas: completada en `RESULTADO_LOTE7_REP.md` (REP leído una vez, 2026-12-12): 1 GANA de 32, cartera de 3 celdas, refuta el placebo del lote B.
