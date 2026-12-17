# Pre-registro: commodities_intradia_20261217 (`COMMODITIES_INTRADIA_FLUJOS`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). `F-ORO-INTRADIA-NO-PAGA-COSTO`: sólo oro. `F-ORB30-RR1-Y-EUROPA-REFUTADOS`: ruptura de 30 min 1:1 sin filtro de compresión asiática y sin cobre ni plata. `F-LONDRES-REVIERTE-ASIA-FX-NO` (hoy): la reversión de Asia en euro y libra no paga; acá es continuación de Londres tras Asia quieta, en materias primas. Origen: ideas ID05, ID27, ID60 e ID61 de `../frentes_props_20261217/PROPUESTA_25_IDEAS_GEMINI_20261217.md` y `PROPUESTA_12_IDEAS_INTRADIA_GEMINI_20261217.md` (triage: LIMPIA).
Cambio respecto a falla previa: Londres se sigue sólo cuando Asia estuvo comprimida (información nueva en Europa, no ruido), en tres materias primas, hasta el cierre del piso de NYMEX/COMEX.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento CL HG SI --ventana 08:35-14:30`: bruto necesario 0,06 (CL), 0,13 (HG) y 0,18 (SI) desvíos (HAY_LUGAR).
Potencia previa: (conteo sin resultados, con la herramienta) RELEVO_LONDRES_NY: DESC 575 operaciones en 128 meses (4,5/mes), REP 164 en 37 meses; costo mediano 0,06 R. Con 0,15 R de bruto, t ≈ 2,1 en DESC y ≈ 1,1 en REP. Las otras tres ideas se contaron con la misma herramienta y quedan afuera sin correr por frecuencia: CL_RETROCESO_GLOBEX (ID27) 1,7/mes y 44 en REP; CL_DESEQUILIBRIO_MANANA (ID60) 2,6/mes y 92; ORO_LIDERA_METALES (ID61) 2,8/mes y 103 (Gemini declaró 8 a 14/mes).
Encaje: cuenta=intradia_prop; ops_mes=4.5; ops_rep=164; bruto_sd=0.18

## Regla (fija)
1. CL, HG y SI (M1 NT8 sin ajuste, contrato completo con su costo canónico); canasta de los tres, una prueba.
2. Asia = rango máximo/mínimo de 18:00 (víspera) a 03:00 NY; comprimida si queda en el tercio inferior de las 250 sesiones previas.
3. Londres = log(apertura 08:00 / apertura 03:00); grande si |Londres| queda en el tercio superior de las 250 sesiones previas (reemplaza 0,40 y 0,45 ATR20 de la ficha).
4. Evento si Asia comprimida y Londres grande: entra a las 08:05 NY a favor de Londres y sale a la apertura de las 14:30. Sin stop (la ficha pide 1,5 ATR20 diario).
5. 1 R = desvío del retorno 08:05 → 14:30 de las 120 sesiones previas del mismo mercado.

## Costos
`costos.friccion_rt_puntos` de CL, HG y SI, base y adverso.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 1, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan.
- REP: una sola lectura y sólo si está nominada. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** si Asia no movió el precio, un movimiento grande en Londres trae información nueva (Europa, el dólar, inventarios) que los operadores de EE. UU. terminan de incorporar cuando abre el piso.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que seguir a Londres rinda igual sin la condición (placebo `NADA`: la misma dirección de Londres los demás días).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 1 prueba.
Pregunta 2: exceso sobre seguir a Londres los días sin la condición (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: unas 4,5 operaciones por mes (tres mercados).
