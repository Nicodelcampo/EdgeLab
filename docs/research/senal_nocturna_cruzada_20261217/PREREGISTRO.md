# Pre-registro: senal_nocturna_cruzada_20261217 (`LEAD_LAG_NOCTURNO`, `5` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). `LEAD_LAG_GC_EUR` (432 pruebas, sin candidatas): por eso la idea ID29 (euro → metales y crudo) no entra. `F-IMPULSO-0830-BONOS-NO` (hoy): el impulso del dato no sigue en bonos; acá la señal es de otro mercado. `F-DERIVA-APERTURA-EUROPEA-APAGADA`, `F-LONDRES-REVIERTE-ASIA-FX-NO` (hoy): la noche del propio mercado no informa. Nunca se midió una señal nocturna de yen, Nikkei, cobre o crudo sobre la sesión regular de otro mercado. Origen: ideas ID51, ID52, ID55, ID56 e ID57 de `../frentes_props_20261217/PROPUESTA_12_IDEAS_INTRADIA_GEMINI_20261217.md` (triage: LIMPIA). 6J y NKD convertidos hoy con `python -m edgelab m1-a-parquet`.
Cambio respecto a falla previa: la señal viene de otro mercado con otro horario de información (Tokio, cobre de Asia, crudo, bonos antes de las 09:30), no del propio precio.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento`: índices 09:35–15:55 0,03–0,06 desvíos necesarios; ZN/ZB 08:45–15:00 0,34 y 0,28 (la ventana 08:35–15:00 es casi igual).
Potencia previa: (conteo sin resultados, con la herramienta) DESC/REP por regla: YEN 1.792/628 (24/mes, desde 2015); NIKKEI−ES 1.826/598 (24/mes, desde 2015); BONOS_PREAPERTURA 1.190/370 (9/mes); COBRE 1.060/269 (11/mes, desde 2012); CRUDO 1.448/379 (12/mes, desde 2009). Costo 0,03 R en índices y 0,17 R en bonos. Con mercados operados muy correlacionados (≈ 1/3 efectivas) y 0,10 R de efecto: t ≈ 2,3 en DESC para YEN y NIKKEI, ≈ 1,9 para BONOS y COBRE; CRUDO necesita ≥ 0,34 R de bruto (t ≈ 4 si lo tiene). BH sobre 5.
Encaje: cuenta=intradia_prop; ops_mes=9; ops_rep=269; bruto_sd=0.34

## Reglas (fijas)
Todas: hay evento si |señal| queda en el tercio superior de las 250 sesiones previas (umbral causal; reemplaza los 0,50–0,90 ATR20 de las fichas con una frecuencia parecida); entrada a la apertura de la vela indicada, salida a la apertura de la salida, sin stop (las fichas piden 1,25–1,5 ATR20 diario); 1 R = desvío de las 120 sesiones previas del tramo operado. Índices con costo de micros; ZN/ZB contrato completo.
1. `YEN_A_INDICES` (ID51): señal 6J 18:00 (víspera) → 08:30 NY; ES/NQ/YM/RTY 09:35 → 15:55 en contra del yen (yen fuerte → venta).
2. `NIKKEI_MENOS_ES_A_INDICES` (ID52): señal NKD menos ES 19:00 (víspera) → 02:00 NY; índices 09:35 → 15:55 a favor de la diferencia (ES converge a Tokio).
3. `BONOS_PREAPERTURA_A_NQ_RTY` (ID55): señal ZN 08:25 → 09:25 por el signo de la correlación diaria ES–ZN de las 60 sesiones previas; NQ y RTY 09:35 → 15:55 a favor.
4. `COBRE_A_RTY_YM` (ID56): señal HG 18:00 (víspera) → 09:00; RTY y YM 09:35 → 15:55 a favor del cobre.
5. `CRUDO_A_BONOS` (ID57): señal CL 18:00 (víspera) → 08:30; ZN y ZB 08:35 → 15:00 en contra del crudo.

## Costos
`costos.friccion_rt_puntos` del contrato operado (MES, MNQ, MYM, M2K, ZN, ZB), base y adverso.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 5, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan.
- REP: una sola lectura y sólo de las nominadas. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** cada señal resume información que llega antes en otro mercado (carry en yen, flujo de Tokio, tasas antes de la apertura, demanda industrial en el cobre, inflación en el crudo) y que los inversores de la sesión regular incorporan con demora.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que la misma operación rinda igual los días con señal chica (placebo `NADA`: entonces no es la señal).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 5 pruebas.
Pregunta 2: exceso sobre la misma operación los días con señal chica (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: 9 a 24 operaciones por mes según la regla.
