# Pre-registro: ibs_dia_siguiente_rth_20261217 (`IBS_SESION_SIGUIENTE`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). IBS confirmado en Carril 2 (HOLDOUT A5 de la canasta, F-CANASTA-CARRIL2-HOLDOUT-A5) y transferido a ES/YM/RTY (F-IBS-INDICES-TRANSFIERE-REP), pero con noche: no apto para Lucid (F-LUCID-SIN-OVERNIGHT). `F-C2VZ-VENTAJA-NOCTURNA`: C2VZ partido en noche y día cobra todo de noche; IBS nunca se partió. Origen: punto 2 de `../frentes_props_20261217/QUE_MAS_PROBAR_20261217.md`.
Cambio respecto a falla previa: no es una regla nueva de señal; es la parte de la sesión regular del día siguiente de una señal confirmada, para saber si hay versión plana de noche.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento ES NQ YM RTY --ventana 09:35-15:55`: bruto necesario 0,03–0,06 desvíos (HAY_LUGAR).
Potencia previa: (conteo sin resultados, con la herramienta) DESC 817 operaciones en 141 meses (5,8/mes), REP 240 en 42 meses; costo mediano 0,04 R. Con 4 índices el mismo día (≈ 1/3 efectivas) y 0,10 R de bruto, t ≈ 1,6 en DESC y ≈ 0,9 en REP; con 0,15 R, t ≈ 2,4 y 1,3. Es una lectura de descomposición: un nulo acá dice «la ventaja del IBS es de noche», no que IBS no funcione.
Encaje: cuenta=intradia_prop; ops_mes=5.8; ops_rep=240; bruto_sd=0.06

## Regla (fija)
1. ES, NQ, YM, RTY (M1 NT8 sin ajuste), costo de MES, MNQ, MYM, M2K; canasta, una prueba.
2. IBS = (apertura 15:55 − mínimo 09:30–15:55) / (máximo − mínimo) de la sesión previa contigua (hueco ≤ 4 días, sin empalme en ninguna de las dos).
3. Si IBS < 0,10: compra la apertura de las 09:30 y vende la apertura de las 15:55 del mismo día. Una sola sesión (la regla de Carril 2 sigue hasta IBS > 0,5; acá sólo el primer día, plano de noche).
4. 1 R = desvío del retorno 09:30 → 15:55 de las 120 sesiones previas del mismo mercado.
5. Descriptivo, sin decisión: retorno de la noche previa (15:55 → 09:30) de las mismas señales, en la misma unidad, para partir el IBS en noche y día.

## Costos
`costos.friccion_rt_puntos` de los micros, base y adverso.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 1, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan.
- REP: una sola lectura y sólo si está nominada. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** el cierre en el mínimo del día viene de ventas forzadas o de liquidez agotada al final; la reversión puede seguir durante la sesión siguiente cuando vuelve la liquidez, no sólo en la noche.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, o que la sesión siguiente a un IBS bajo rinda igual que cualquier sesión (placebo `NADA`: entonces todo el IBS es noche).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 1 prueba.
Pregunta 2: exceso sobre la compra de la sesión regular los días sin señal (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: unas 6 operaciones por mes (cuatro índices).
