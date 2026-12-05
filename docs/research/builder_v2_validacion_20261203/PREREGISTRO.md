# BUILDER_V2_VALIDACION: los mecanismos del Builder SQX V2 (EURUSD H1) en 2012–2026, meses DESC de A5 (pre-registro, 2026-12-03)

Estado: PRE-REGISTRO — EF3 (réplica de mecanismos elegidos en otro período), escrito ANTES de que exista ninguna operación de 2012 en
adelante. Familia nueva `BUILDER_V2_VALIDACION` (padre `BUILDER_PILOTO`). **Pruebas:** 14 (una por mecanismo), familia BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-03), paso 3 tras el Mini-Builder v2: «validar los mecanismos del Builder V2 en EURUSD 2012–2025».
- Datos de entrada: los exporta la sesión local (SQX), tarea E de `docs/infra/HANDOFF_SESION_LOCAL_20261130.md`. El análisis lo corre la nube.

Cambio respecto a falla previa: el extractor de mecanismos (`tools/sqx_extraer_mecanismos.py`) promovía mecanismos con Sharpe OOS
negativo cuando no había Sharpe de nulos para comparar; se corrigió el 2026-12-03 y quedan 14 mecanismos PROMOVER (no 17). El Builder usó
2003-06 → 2008 para optimizar y 2009–2011 para rankear y comparar contra nulos: esos años quedan como desarrollo ya mirado. Acá se mide sólo
2012-01 → 2026-09, que nadie miró.

Antecedentes:
- `docs/research/builder_piloto_20261201/MECANISMOS_CANDIDATOS.md` (corrida real + 5 nulos, 1.000 estrategias por corrida, EURUSD H1).
- Piloto anterior: F-BUILDER-PILOTO-EURUSD-H1 (EN_SEGUIMIENTO), NO_CONCLUYENTE.
- Familias de ruptura en FX: F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES es otro mecanismo (calendario, no ruptura de rango).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K34: costos canónicos de `edgelab/costos.py` (EURUSD con la fricción de 6E, ≈ 2,1 pips por viaje); los costos de SQX van en 0.
- K58: Dukascopy en hora del servidor de SQX (EST+07); el día de cada operación se pasa a hora de Nueva York antes de asignarle el bloque A5.
- Holdout A5 (meses HOLDOUT) y TERMINAL (desde 2026-10-01) sin leer; los meses REP se leen una sola vez, sólo para los nominados.

Potencia previa: sin operaciones todavía (no se miró nada de 2012 en adelante). Estimación con las métricas del Builder: mediana de 203
operaciones por estrategia en 2009–2011 (≈ 68 por año) → ≈ 550 por estrategia en los ≈ 8,2 años DESC de 2012–2026. A nivel canasta del
mecanismo (diaria), un Sharpe anual real de 0,3 da t ≈ 0,9 (potencia ≈ 0,15); uno de 0,8 da t ≈ 2,3 (≈ 0,6). Sólo hay potencia para
efectos grandes: un nulo no mata un mecanismo. Al llegar las operaciones se corre `tools/potencia_previa.py` antes de abrir REP.

Diagnóstico de mecanismo: las estrategias de cada mecanismo vienen congeladas del Builder (sin re-optimizar). Por mecanismo: número de
estrategias y de clústeres independientes (ρ diaria ≤ 0,60), operaciones por mes y por año, y concentración (parte del P&L del mejor año).
Episodios: P&L por mes y por año de la canasta de cada mecanismo.

## Qué exporta la sesión local (sin cambiar nada de las estrategias)
1. Para cada uno de los 14 mecanismos PROMOVER, **todas** las estrategias de `BUILDER_V2_REAL` con esa firma (no sólo los 3 ejemplos), y las
   de las corridas nulas `BUILDER_V2_NULO_b1..b5` con la misma firma (control).
2. Backtest de cada una tal cual, EURUSD H1 Dukascopy, 2003-06-01 → 2026-09-29, costos en 0, 1 lote fijo.
3. CSV de operaciones por estrategia (hora de apertura y cierre, sentido, precios, stop inicial si SQX lo da) y el `.sqx` (o su XML).

## Prueba (una por mecanismo)
- Sólo operaciones cuyo día de apertura (Nueva York) es DESC de A5 y está entre 2012-01-01 y 2026-09-29.
- P&L neto por operación = bruto − fricción canónica de 6E. Serie diaria de cada estrategia; canasta del mecanismo = promedio de los
  clústeres (una estrategia representativa por clúster, la de mediana de Sharpe 2009–2011, sin mirar 2012+), cada uno escalado a la misma
  volatilidad con la volatilidad de 2009–2011.
- Estadístico: t de la media diaria de la canasta > 0, una cola, error estándar de Newey-West con 5 rezagos. BH q 0,10 sobre los 14.
- Control descriptivo: la misma canasta armada con las estrategias de los nulos que tienen esa firma (corridas sobre EURUSD real). Un
  mecanismo cuya canasta real no supera a la del nulo se marca «estructura de búsqueda», aunque pase BH.

## Cómo se lee
- **Nominado** (pasa BH y supera al control nulo) → una sola lectura de los meses REP de 2012–2026 con la canasta congelada; si confirma,
  potencia del forward antes de cualquier tamaño real.
- **No nominado** → el mecanismo no sobrevive fuera del período en que el Builder lo eligió; no se re-optimiza.

## Justificación económica
Las rupturas de máximos/mínimos recientes con órdenes stop en EURUSD H1 capturan la continuación de flujos de cobertura y de órdenes stop
acumuladas detrás de los extremos (el precio barre las órdenes y sigue). El filtro de bandas o de ATR separa rupturas desde compresión
(volatilidad que se expande) de rupturas en rango ancho. Es un mecanismo de momentum intradía documentado en FX (Osler 2003, 2005).

## Cómo podría refutarse
- Canastas con t ≤ 0 en 2012–2026: lo que el Builder encontró en 2003–2011 era ajuste a ese período.
- Canastas reales iguales a las de los nulos con la misma firma: la firma es un artefacto de la búsqueda genética, no un mecanismo.
