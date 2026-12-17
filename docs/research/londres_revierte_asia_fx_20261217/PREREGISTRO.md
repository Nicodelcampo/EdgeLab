# Pre-registro: londres_revierte_asia_fx_20261217 (`FX_LONDRES_REVERSION`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). `F-ORB30-RR1-Y-EUROPA-REFUTADOS` (NO_REPETIR): ruptura de la sesión europea en M15, no reversión. `TOKIO_APERTURA_FX_*`: apertura de Tokio, no de Londres. `U1_6E/6B_GRILLA`: grillas de zonas de precio, otro mecanismo. `F-FABRICA-FRECUENTE-PROP-V4`: el fixing de Londres (16:00 Londres) no paga; esto es la apertura. Origen: idea ID32 de `../frentes_props_20261217/PROPUESTA_25_IDEAS_LOTE2_GEMINI_20261217.md` (triage: LIMPIA).
Cambio respecto a falla previa: reversión (no ruptura) del tramo asiático cuando abre Londres, en futuros de euro y libra, con la operación cerrada antes de la apertura de NY.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento 6E 6B --ventana 03:05-09:30`: bruto necesario 0,11 (6E) y 0,16 (6B) desvíos (HAY_LUGAR).
Potencia previa: (conteo sin resultados, con la herramienta) DESC 1.788 operaciones en 137 meses (13,1/mes), REP 502 en 41 meses (12,2/mes); costo mediano 0,06 R. Con 6E y 6B correlacionados (≈ 1.100 efectivas en DESC, ≈ 300 en REP) y neto 0,06 R (bruto 0,12): t ≈ 2,0 en DESC y ≈ 1,0 en REP; con bruto 0,20 R, t ≈ 4,6 y ≈ 2,4.
Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=502; bruto_sd=0.16

## Regla (fija)
1. Mercados 6E y 6B (M1 NT8 sin ajuste), contrato completo con su costo canónico; canasta de los dos, una prueba.
2. Asia = log(apertura 03:00 / apertura 18:00 NY de la víspera), dentro de la misma sesión CME. Hay evento si |Asia| queda en el tercio superior de las 250 sesiones previas (umbral causal; reemplaza 0,50 ATR20 de la ficha con una frecuencia parecida).
3. Entra a la apertura de las 03:05 NY en contra de Asia y sale a la apertura de las 09:30 NY. Sin stop (la ficha pide 1,25 ATR20 diario; en 6,5 h casi no se toca).
4. 1 R = desvío del retorno 03:05 → 09:30 de las 120 sesiones previas del mismo mercado.

## Costos
`costos.friccion_rt_puntos` de 6E y 6B, base y adverso.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 1, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan.
- REP: una sola lectura y sólo si está nominada. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** euro y libra tienen poca profundidad en la sesión asiática; un movimiento grande sin noticias europeas deja precio desalineado que los bancos de Londres corrigen cuando abren.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que revertir Asia rinda igual los días con Asia chica (placebo `NADA`: entonces es una reversión general de la mañana, no de la extensión asiática).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 1 prueba.
Pregunta 2: exceso sobre la misma operación los días con Asia chica (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: unas 13 operaciones por mes (dos mercados).
