# FORWARD-EPROCESO: vigilancia semanal con e-proceso del motor V3-C, Tesoros fin de mes y la fábrica de primas sobre el diario sellado (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO — firmado por Nico el 2026-12-11 («si firmá»): aprobó las cotas, los umbrales y el drawdown de corte tal como
están abajo. Falta, en este orden (en Kaggle, `docs/forward/KAGGLE_FORWARD.md`): (1) `forward_eproceso.calibrar` (sólo datos de desarrollo DESC+REP) y commit
de `CALIBRACION.json`, que queda congelado (la herramienta no lo reescribe); (2) `python tools/registro_global.py preregistrado
forward_eproceso_20261211 FORWARD_EPROCESO 7 docs/research/forward_eproceso_20261211/PREREGISTRO.md` y commit; (3) recién ahí el primer
`correr`, que se niega sin el paso 2 (K51).
Paso 1 hecho el 2026-12-11: `CALIBRACION.json` sha256 `cfefff1eaf36753f59ebdca88dfc5a2a05004feddfbc3bd0bc55cc8570375426`, calculada en
Kaggle (notebook privado `edgelab-forward-desarrollo` v3, commit `7ea02551`) sobre los datos de desarrollo reconstruidos
(`MANIFIESTO_DESARROLLO_KAGGLE.json`, última fecha 2026-09-30). En la misma corrida, el caché del pozo V3-C reconstruido reprodujo la
cartera 2026 oficial pieza por pieza (`POZO_V3C_KAGGLE.json`). Ninguna pata dio error.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Etapa EF5 (forward). Familia nueva `FORWARD_EPROCESO`. Pruebas: 7 (una por pata; edge y futilidad de cada pata son un solo
  procedimiento secuencial con dos hipótesis). Runner pre-registrado de HOLDOUT-A4: es el único que lee los diarios ≥ 2026-10-01.
- Herramientas: `tools/forward_diario_sellado.py` (fuente diaria sellada y versionada en Kaggle) y `tools/forward_eproceso.py`
  (e-procesos de `edgelab/funnel/secuencial.py` vía `regimen_forward.vigilar`). Dónde corren (cambio operativo del 2026-12-11, a pedido
  de Nico de no usar su PC; no cambia ningún parámetro): el diario vive en su propio dataset privado sellado `edgelab-diario-sellado` y
  ambas corren en un notebook de Nico (`tools/kaggle_forward_semanal.py`); la calibración, en Kaggle sobre los datos de desarrollo
  (< 2026-10-01) reconstruidos con los mismos descargadores del repo (`tools/kaggle_armar_desarrollo.py`: Yahoo v8 con corte en la
  fuente, y la tasa de `cboe_volatility_daily` del dataset privado de M1), congelados como salida versionada de ese notebook; el
  notebook semanal adjunta esa misma salida. Desviación declarada: sin el caché del metasimulador en Kaggle, la paridad del motor
  contra el caché queda SIN_CACHE hasta que el caché esté ahí. La herramienta calcula y calibra además `IDX_REVERSION_CORTA`, que es
  una hipótesis aparte con su propio pre-registro y familia (`forward_reversion_indices_20261211`): no es una pata de esta familia ni
  entra en su BH de 7, y sólo se calcula si su pre-registro está contado.
- Pedido de Nico: item 4 del handoff (`docs/research/HANDOFF_PLAN_NICO_20261211.md`) y acción 4 del plan de generadores («forward automático
  con e-proceso para toda la cola»); aprobó el handoff completo el 2026-12-11 («Si con todas y con lo que requiera kaggle»).
Cambio respecto a falla previa: el forward de las piezas de ETF dependía de que alguien bajara Yahoo a mano y no tenía fuente versionada
(el plan de generadores lo marcó como causa de que nada llegue a forward medido); ahora la fuente es append-only en el espejo sellado y la
medida corre sola después del ritual. No reutiliza ninguna regla invalidada: las patas son las de la foto mensual vigente.

## Qué se mide (decidido antes de mirar)
Siete patas, cada una una serie diaria en exceso de caja desde 2026-10-01, congeladas con el código del commit de la foto mensual:
1. **MOTOR_V3C**: las 10 piezas de la cartera V3-C del año, igual peso (2026: `motor_v3c_20261208/RESULTADO.json`; 2027: `CARTERA_2027.json`
   de `tools/motor_v3c_regenerar_20270101.py`), con `_rules_etf_d1_v2` + `backtest_single_v2` sobre la serie empalmada (precio ajustado de
   desarrollo hasta 2026-09-30 y retorno total del diario sellado encadenado). Exceso de caja K66: r1 − p·rf.
2. **TESOROS_FIN_MES_LARGO**: 50/50 TLT e IEF del cierre del antepenúltimo día hábil al cierre del último; 5 pb ida y vuelta; sólo meses
   cerrados.
3–7. **Las cinco familias de la fábrica de primas** de `forward_mensual.FABRICA_PRIMAS`, con su función y parámetros por defecto y la serie
   `net_1x`. Desviaciones declaradas: sin patas CME (el diario sellado no trae futuros; afecta a CALENDARIO_FLUJOS y ESTAC_METALES_ENERGIA) y
   la tasa corta del forward es ^IRX del diario sellado en lugar de DTB3.

Paridad (integridad antes que interpretación): las piezas del motor recalculadas sobre la serie empalmada deben reproducir el r1 − p·rf del
caché de desarrollo en las filas DESC+REP (tolerancia 1e-5). Si no, la pata queda PARIDAD_FALLA y no se lee.

## Cómo se lee (e-proceso por pata, válido en todo momento)
- x_t = retorno diario de la pata / σ de desarrollo (DESC+REP, `CALIBRACION.json`, congelada antes del primer forward).
- Cotas ±b con b = max(8; 1,5 × el mayor |x| de desarrollo). Un día fuera de cota detiene la pata con LIMITE_VIOLADO (no se recorta).
- EDGE si el e-valor de H0: E[x] ≤ 0 llega a 20 (α 0,05). SUSPENDER_FUTILIDAD si el de H0: E[x] ≥ μ_útil llega a 10 (α 0,10), con μ_útil =
  0,30/√252 (Sharpe útil de LECTURA-A1). SUSPENDER_DRAWDOWN si el drawdown acumulado en unidades de σ pasa 1,5 × el peor de desarrollo.
  Si no, SIN_DECIDIR.
- Salida semanal: `docs/research/forward_eproceso_20261211/FORWARD_<HASTA>.json` con estados, e-valores, n, Sharpe del forward y sha256
  de cada diario; nunca precios ni retornos diarios.
Pregunta 1: el e-proceso es la versión secuencial de «¿gana?»: serie neta en exceso de caja contra cero, sólo días de forward (nunca usados
para elegir), familia BH de 7 patas al leer el corte de 12 meses con `lectura_dos_preguntas.leer_familia` (q 0,10).
Pregunta 2: no aplica en la vigilancia semanal (no hay placebos en forward); en el corte de 12 meses se repite la pregunta 2 de cada
pata con sus hermanos NULO_SIM y NULO_DIR del generador recalculados sobre la misma serie empalmada.

## Antecedentes, lectura previa, potencia, diagnóstico y frecuencia
Antecedentes: «forward e-proceso» — `regimen_forward_20261119` (mismo `vigilar` sobre T, R, SOM, Franklin), `motor_v3c_20261208`
(cartera y selector), `tesoros_fin_de_mes_20261130`, `fabrica_primas_prop_20261206` y `_v2`, `fabrica_frecuente_prop_v4_20261206`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0 (gobernanza), §2 (sólo DESC+REP para calibrar), §3 (K66 exceso de caja, K68 roll).
Potencia previa: simulación con retornos t(5) diarios y cota 8σ (mediana de días hábiles hasta cruzar): EDGE con Sharpe real 2,0 → 661
días (≈ 2,6 años); 1,5 → 980; 1,0 → 1.703 (≈ 6,8 años); 0,5 → sólo 54 % cruza en 24 años. FUTILIDAD con Sharpe real −0,5 → 2.009 días;
−1,0 → 980; con Sharpe 0 casi nunca. El e-proceso es una baranda que vale en todo momento, no una decisión rápida: las decisiones de
tamaño siguen siendo las de cada edge (p. ej., Tesoros «12 m de forward ≤ 0») y el drawdown de corte.
Diagnóstico de mecanismo: no aplica — sin grilla ni perillas; una configuración por pata, congelada en la foto mensual.
Frecuencia: motor ≈ 9–10 entradas por mes; Tesoros 1 operación por mes; familias según su rebalanceo (3, 5 o 21 días). No hay variante más
frecuente que compita: se miden las reglas tal como están congeladas.

## Justificación económica
Cada pata ya tiene su justificación en su resultado (selector entre reglas publicadas, compra de fin de mes por extensión de índices,
primas de riesgo). Este pre-registro no agrega una hipótesis: asegura que el forward de esas piezas se mida con una fuente que no se puede
reescribir y con una regla de parada válida aunque se mire cada semana.

## Cómo podría refutarse
Por pata: SUSPENDER_FUTILIDAD o SUSPENDER_DRAWDOWN la saca del forward hasta que Nico decida; LIMITE_VIOLADO o PARIDAD_FALLA la invalidan
como medida (se corrige la fuente o el código y se re-registra). La infraestructura misma se refuta si la ingesta reescribe un día guardado
(los tests lo prohíben) o si la paridad con el caché falla en el motor.
