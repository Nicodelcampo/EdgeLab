# Pre-registro: gex_regimen_intradia_20261217 (`GEX_REGIMEN`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `F-GEX-DIA-TENDENCIA-REV` (PISTA_VIVA): con GEX bajo los días son más grandes y las reglas de tendencia ganan; con GEX alto pierden (AUC REP 0,553–0,555, 4/4 índices, no pasa BH sobre 21 por potencia). Sólo se probó como filtro de T/Franklin/SOM. `F-DIA-TENDENCIA-NO-ANTICIPABLE` y `F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS` (NO_REPETIR): precio, volumen, DIX y calendario no anticipan el día de tendencia; GEX es la excepción. Origen: idea ID01 de `../frentes_props_20261217/PROPUESTA_25_IDEAS_GEMINI_20261217.md` (triage: LIMPIA).
Cambio respecto a falla previa: regla propia sobre el régimen de GEX (seguir la primera hora con gamma baja, revertirla con gamma alta) en lugar de filtrar otras reglas; nada de precio o volumen como predictor.
Aviso de REP: los meses REP de 2011–2025 ya se leyeron con GEX en `F-GEX-DIA-TENDENCIA-REV` (clasificación del día de tendencia, no esta regla). Una réplica acá pesa menos que una réplica virgen; si replica, la confirmación es el HOLDOUT de la familia.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento ES NQ YM RTY --ventana 10:30-15:55`: bruto necesario 0,03–0,07 desvíos (HAY_LUGAR).
Potencia previa: (conteo sin resultados, con la herramienta) `GEX_BAJO_SIGUE`: DESC 756 operaciones en 102 meses (7,4/mes), REP 194 en 32 meses; `GEX_ALTO_REVIERTE`: DESC 411 (4,0/mes), REP 132. Costo 0,04 R. Con cuatro índices muy correlacionados (≈ 1/3 efectivas) y un efecto de 0,10 R por operación: t ≈ 1,6 en DESC para `GEX_BAJO_SIGUE` y ≈ 1,2 para `GEX_ALTO_REVIERTE`; hace falta ≈ 0,20 R para t ≈ 3. Potencia baja para efectos chicos: se declara antes.

## Regla (fija)
1. Mercados: ES, NQ, YM, RTY (M1 NT8 del mini); se opera el micro (MES, MNQ, MYM, M2K) con su costo canónico.
2. GEX (SqueezeMetrics, `data/dix/DIX_squeezemetrics_20261212.csv`) de la última fecha anterior a la sesión (K61); percentil causal contra las 250 fechas previas.
3. Primera hora = log(apertura 10:30 / apertura 09:30). Sólo cuentan los días con |primera hora| en el tercio superior de las 250 sesiones previas (umbral causal; reemplaza 0,35 ATR20 de la ficha con una frecuencia parecida).
4. `GEX_BAJO_SIGUE`: GEX ≤ percentil 20 → entra a las 10:30 a favor de la primera hora. `GEX_ALTO_REVIERTE`: GEX ≥ percentil 80 → entra en contra. Sale a las 15:55 NY. Sin stop (la ficha pide 1,5 ATR20 diario; en 5 h casi no se toca).
5. 1 R = desvío del retorno 10:30 → 15:55 de las 120 sesiones previas del mismo mercado.

## Costos
`costos.friccion_rt_puntos` de los micros, base y adverso.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 2, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan.
- REP: una sola lectura y sólo de las nominadas. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** con gamma negativa los dealers de opciones cubren comprando en las subas y vendiendo en las bajas, y estiran el movimiento de la mañana; con gamma positiva alta hacen lo contrario y lo frenan.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que la misma operación (seguir o revertir una primera hora grande) rinda igual con GEX intermedio u opuesto (placebo `NADA`: entonces no es la gamma).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 2 pruebas.
Pregunta 2: exceso sobre la misma operación los días de primera hora grande con otro GEX (`NADA`, 400 sorteos de igual cantidad).
Encaje: cuenta=intradia_prop; ops_mes=4; ops_rep=132; bruto_sd=0.07
Frecuencia: `GEX_BAJO_SIGUE` ≈ 7 operaciones por mes, `GEX_ALTO_REVIERTE` ≈ 4 (cuatro índices).
