# Pre-registro: indices_tarde_opex_20261217 (`INDICES_TARDE_Y_OPEX`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). `F-EOD-MOM-M1-FRICCION`: sólo la última media hora. `F-ORB30-RR1-Y-EUROPA-REFUTADOS`: ruptura de la apertura. `F-RUPTURA-VIVE-DEL-DIA-DE-TENDENCIA`: las rupturas ganan en días de tendencia y nada los anticipaba; acá la condición es una compresión del mediodía con GEX bajo (sin cobertura de gamma que frene). `F-GEX-REGIMEN-DIRECCION-NO` (hoy): GEX no da dirección; acá sólo filtra. Origen: ideas ID58 e ID62 de `../frentes_props_20261217/PROPUESTA_12_IDEAS_INTRADIA_GEMINI_20261217.md` (triage: LIMPIA).
Cambio respecto a falla previa: ruptura de la tarde (12:30–14:00) de un rango de mediodía comprimido, con stop en el borde opuesto, no de la apertura ni de la última media hora.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento ES NQ YM RTY --ventana 12:30-15:55`: bruto necesario 0,04–0,09 desvíos (HAY_LUGAR).
Potencia previa: (conteo sin resultados, con la herramienta) RUPTURA_TARDE: DESC 715 operaciones en 100 meses (7,2/mes, desde 2012 por el GEX), REP 197 en 30 meses; costo mediano 0,05 R; 21 % salen por stop. Con 4 índices correlacionados (≈ 1/3 efectivas) y 0,15 R de bruto, t ≈ 2,1 en DESC y ≈ 1,1 en REP. OPEX_PIN (ID62) se contó y queda afuera sin correr: 3,9/mes y 126 en REP, y su mecanismo (gamma larga que revierte la primera hora) ya falló hoy en `gex_regimen_intradia_20261217`.
Encaje: cuenta=intradia_prop; ops_mes=7; ops_rep=197; bruto_sd=0.09

## Regla (fija)
1. ES, NQ, YM, RTY (M1 NT8 sin ajuste), costo de MES, MNQ, MYM, M2K; canasta, una prueba.
2. Mediodía = máximo y mínimo de 10:30 a 12:30 NY; comprimido si su rango queda en el tercio inferior de las 250 sesiones previas (reemplaza 0,25 ATR20 de la ficha). GEX de la fecha previa (SqueezeMetrics) con percentil de 250 días < 0,70.
3. Entre 12:30 y 14:00, el primer cierre de 5 minutos por encima del máximo o por debajo del mínimo del mediodía; entra a la apertura de la vela siguiente a favor; stop en el borde opuesto (la ficha pone tope 0,80 ATR20; con el mediodía comprimido el borde queda adentro); sale a la apertura de las 15:55.
4. 1 R = rango medio del mediodía de las 120 sesiones previas del mismo mercado.

## Costos
`costos.friccion_rt_puntos` de los micros, base y adverso.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 1, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan.
- REP: una sola lectura y sólo si está nominada. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** un mediodía quieto con poca gamma de los creadores de mercado acumula órdenes en los bordes; cuando se rompe, la cobertura no frena el movimiento y los flujos de la tarde (rebalanceos, cierres) lo extienden.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que la misma ruptura rinda igual tras un mediodía no comprimido (placebo `NADA`).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 1 prueba.
Pregunta 2: exceso sobre la misma ruptura tras un mediodía no comprimido (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: unas 7 operaciones por mes (cuatro índices).
