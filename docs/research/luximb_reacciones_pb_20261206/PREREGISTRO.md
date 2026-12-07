# LXR-PB: retroceso a zona LUX-IMB dentro de una secuencia de reacciones, con el pico como objetivo (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO. Se commitea antes de correr sobre datos de mercado.
- **Autor:** Claude, a pedido de Nico: «corré distintos análisis del estilo edgelab sobre distintas versiones, para buscar
  oportunidades de rentabilidad con alta frecuencia de operaciones… parametrizar distancia de alejamiento, de acercamiento, y de
  punto de entrada. con los picos como objetivo».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `LUXIMB_REACCIONES` (nueva, independiente de LUX-IMB M1–M11, IMPULSOS, AREAS-EXP-1/U1). **Etapa:** EF2 en DESC (tamiz),
  EF3 en REP (réplica única).
- **Herramientas:** `edgelab/research/luximb_reacciones.py` (detector, paridad con el visor) y `tools/luximb_reacciones_pb.py`.

Antecedentes (historial revisado):
- LUX-IMB M1–M11 y VI coincidentes (`luximb_parity_20261020/LUXIMB_MEDIDO_Y_NO_MEDIDO.md`): la reacción a una zona AISLADA (toque,
  penetración, fade, SL/TP, franjas) no tiene efecto. Nada de eso medía reacciones encadenadas dentro de una tendencia.
- U1-CRUZADO y U1-B: la selección entre muchas celdas cae en datos nuevos. Por eso: grilla chica, decisión previa, REP una vez.
- Observación de Nico en el visor (S&P 500 CFD, 2026-12-06): en tendencia el precio reacciona zona tras zona. Regla «idea del visor →
  primero la regla exacta con entrada realista y costos»: esto es esa medición.

Antecedentes: «retroceso zona luxalgo OG VI tendencia secuencia reacciones pico objetivo continuacion» — familias parecidas: HFT_CLUSTERS_INFO, HFT_RUPTURA, HFT_RUPTURA_OTROS, DOBLE_RETROCESO_ES; NO_REPETIR: F-SELECCION-EN-GRILLAS-GRANDES, F-OP2-CONTINUACION-CLUSTER, F-REBOTE-NIVEL-SESION-B, F-OP1-FADE-NIVEL-LIMPIO, F-ORB-EMA20-NQ-STOP-OPUESTO; PALANCA: F-STOP-GRANDE-FRENTE-A-FRICCION; código: edgelab/research/luximb_reacciones.py, tools/luximb_reacciones_pb.py (ficha de `tools/antecedentes.py`, 2026-12-06)

Cambio respecto a falla previa:
- **F-SELECCION-EN-GRILLAS-GRANDES:** 54 celdas (no cientos de miles como DOBLE-RETROCESO), una sola regla económica, FDR BH y réplica
  única en REP; la mejor celda no se elige por P&L.
- **F-OP2-CONTINUACION-CLUSTER / F-REBOTE-NIVEL-SESION-B / F-OP1:** aquéllas operaban el PRIMER regreso a un nivel o cluster aislado
  con stop y objetivo fijos (X). Acá el objeto es otro: una zona LUX-IMB **dentro de una secuencia ya confirmada de reacciones a
  favor** (estado de tendencia observado), con entrada límite y objetivo en el pico (estructura), no en X.
- **F-ORB-EMA20:** no es ruptura de rango de apertura ni filtro de media.
- **F-STOP-GRANDE-FRENTE-A-FRICCION (fricción en R declarada):** stop estructural ≈ 2–6 u; en ES u ≈ 1–2,5 pts → fricción esperada
  ≈ 0,1–0,3 R por operación, por encima del 0,08 R que pide la palanca. Se corre igual porque el pedido es alta frecuencia; la tensión
  frecuencia/fricción queda declarada y se reporta la fricción en R medida. Si no hay nominadas, la conclusión incluye esto.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: selección. 54 celdas, decisión por FDR (BH, q 0,10) en DESC; nunca por P&L máximo aislado.
- K60: muestra fija, partición A5; HOLDOUT A5 y TERMINAL no se leen (`exigir_sin_holdout_no_abierto`).

## Espacio de eventos (regla de población) y la elección
Enumerado antes de elegir: (1) creación de la zona; (2) aproximación; (3) primer toque; (4) toque n-ésimo; (5) invalidación;
(6) expiración; (7) confluencia; (8) estado continuo (zonas vivas debajo/encima). **Se elige:** el primer retroceso a una zona viva
**dentro de un estado de tendencia** definido por reacciones previas (mezcla de 2/3 con estado 8). Justificación: es exactamente lo
que Nico vio; las otras familias de evento ya se midieron solas (M1–M11) sin efecto. Refutación de la población: el placebo de
zonas desplazadas da lo mismo (la zona no importa, sólo el retroceso en tendencia).

## Regla (ES M1, sesión CME sin overnight; unidades u = rango mediano por vela de la sesión anterior cargada, causal)
- **Detector** (fijo salvo ida/vuelta): pico fractal w = 3, vida de zona 240 min, penetración ≤ 1 u, casi-toque 0,25 u, ventanas de
  ida/vuelta 30 velas, separación ≤ 240 velas, tendencia exigida. LUX-IMB OG+VI de `parity_luximb.detect` sobre la sesión.
- **Tendencia activa** (lado alcista; bajista espejo): desde que se conoce la reacción n_act-ésima de una secuencia, mientras el
  precio no rompa el último pico de la secuencia y no pasen > 240 velas desde él.
- **Orden:** al cierre de cada vela con tendencia activa y sin posición, la zona viva más cercana por debajo del cierre y por encima
  del último pico de la secuencia, si el pico posterior (máximo desde la última reacción) está a ≥ `a`·u de su borde
  (acercamiento). Límite en `borde − e·u` (entrada). Si el pico está a < `v`·u de la entrada, no se opera (alejamiento).
  La orden vence a las 60 velas o si la tendencia se invalida.
- **Llenado:** sólo si el precio cruza la entrada por 1 tick (al precio de la orden o a la apertura si abre mejor).
- **Salidas:** objetivo = el pico (límite, exige cruce de 1 tick); stop = 1 tick más allá del último pico de la secuencia (al toque,
  con hueco a la apertura); si el stop queda a más de 3× el recorrido al objetivo, no se opera; tope de 120 velas; cierre de sesión.
  En la vela de llenado sólo cuenta el stop; si una vela toca stop y objetivo, cuenta el stop.
- **Costos:** `edgelab/costos.py`, ES base 0,8877 pts por viaje (escenario adverso 1,3877 reportado).
- **Grilla (54 celdas):** acercamiento a ∈ {1, 2, 4} u (también es la `ida` del detector), alejamiento v ∈ {1, 2, 4} u (también la
  `vuelta` del detector), entrada e ∈ {−0,5, 0, +0,5} u (negativo = antes del borde), reacciones previas n_act ∈ {1, 2}.

## Control del simulador (corrido ANTES de este pre-registro, sin datos de mercado)
`CONTROL_SINTETICO.json`: random walk con aperturas ruidosas (300 sesiones, 9 celdas, sin costos): bruto −0,09 a −0,27 pts/op,
2.400–6.800 ops. El simulador es **conservador** (llenado y objetivo con cruce de tick, stop al toque): penaliza ~0,1–0,3 pts frente
a un azar. Un edge tiene que superar eso más la fricción.

Potencia previa:
- DESC ≈ 1.600 sesiones de ES (2015 → 2026, 7 de cada 12 meses). Con ~5–15 ops por sesión y sd ~3 pts/op, el error estándar por
  sesiones de la media es ~0,05 pts → MDE ≈ 0,15 pts/op, muy por debajo de la fricción (0,89). Si no aparece, no es por falta de N.

Diagnóstico de mecanismo:
- **Placebo:** las mismas 54 celdas con cada zona desplazada 1–3 u (signo al azar, semilla = sesión). Si el real ≈ placebo, el
  resultado es del retroceso en tendencia, no de la zona.
- Lados largo/corto por separado y escenario adverso: diagnósticos, no deciden.

## 1. Justificación económica
- Los OG/VI son huecos de liquidez que deja el flujo agresivo. En tendencia, el flujo que los creó tiende a defender el precio al
  volver; si eso se repite pico tras pico (lo que Nico ve), comprar el retroceso a la zona siguiente con objetivo en el último pico
  captura la continuación con riesgo acotado por la estructura. Alta frecuencia: varias oportunidades por sesión.

## 2. Cómo podría refutarse
- **DESC:** p unilateral por bootstrap de sesiones de la media neta > 0 en cada celda; BH q 0,10 sobre las 54. Se nominan las celdas
  con q ≤ 0,10 y media > 0. **Si no hay nominadas: REFUTADA en ES** para este espacio de 54, y REP no se corre.
- **REP (una vez, sólo nominadas):** lote con Simes/BH a α 0,05 (`escalera.decidir_lote`). Confirma si rechaza; si no, NO_CONFIRMA.
- **Además, para ir a holdout o paper:** la celda confirmada debe superar al placebo en REP y seguir positiva con fricción adversa.
- No se cambia la grilla, los fijos ni el simulador después de ver DESC. Un bug encontrado después invalida la corrida y se
  relanza todo, documentado.

## 3. Contador
- 54 pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`, campaña `luximb_reacciones_pb_20261206`, familia `LUXIMB_REACCIONES`.

## Adenda 1 (2026-12-06, antes de cualquier resultado de mercado)
- **Corrida 1 descartada:** cargó 0 sesiones. `pd.to_datetime` parsea en µs y `// 10**9` colapsaba los minutos (todas las sesiones
  quedaban con < 200 velas). No produjo ninguna operación ni métrica de mercado. Fix: conversión a segundos independiente de la unidad.
  Se relanza la misma corrida sin otro cambio (1.696 sesiones DESC).
