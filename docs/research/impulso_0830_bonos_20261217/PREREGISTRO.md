# Pre-registro: impulso_0830_bonos_20261217 (`IMPULSO_POST_MACRO`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar` (2026-12-17). `IMPULSO_POST_MACRO_6E/ES/GC/NQ`: 216 pruebas, sin candidatas (seguir el impulso del dato en monedas, índices y oro). `F-POST-FOMC-CONTINUACION-NO` (NO_REPETIR): 10 sesiones tras el FOMC en ZN/ZB, 8 eventos por año. `F-SUBASTA-TESORO-24H` (NO_REPETIR): subastas, ventanas de 24 h. Nunca se midió el impulso de las 08:30 dentro del día en bonos. Origen: idea ID04 de `../frentes_props_20261217/PROPUESTA_25_IDEAS_GEMINI_20261217.md` (triage: LIMPIA).
Cambio respecto a falla previa: el mismo mecanismo de la familia en el mercado donde el dato macro es la noticia principal (bonos), dentro de la sesión y con ≈ 9 operaciones por mes; la familia nunca se probó en ZN/ZB.
Puerta previa (sin mirar ganancias): `python -m edgelab movimiento ZN ZB --ventana 08:45-15:00`: ZN 0,34 desvíos de bruto necesario (JUSTO), ZB 0,28 (HAY_LUGAR). La idea ID28 (alivio 13:05–15:55) quedó afuera en esta misma puerta: ZN 0,65 (NO_ALCANZA).
Potencia previa: (conteo sin resultados, con la herramienta) DESC 1.237 operaciones en 137 meses (9,0/mes), REP 336 en 42 meses (8,0/mes); costo mediano 0,17 R. Con bruto 0,34 R (neto 0,17) y ZN/ZB muy correlacionados (≈ 700 observaciones efectivas en DESC, ≈ 190 en REP): t ≈ 4,5 en DESC y ≈ 2,3 en REP. Con bruto 0,25 R no pasa el doble del costo.

## Regla (fija)
1. Mercados ZN y ZB (M1 NT8 sin ajuste), contrato completo con su costo canónico; canasta de los dos, una prueba.
2. Impulso = log(apertura 08:45 / apertura 08:25 NY). Hay evento si |impulso| queda en el cuartil superior de |impulso| de las 250 sesiones previas (umbral causal, sin la sesión actual). Cambio declarado frente a la ficha (0,40 ATR20): un umbral por cuantil da la misma frecuencia esperada (≈ 1 de cada 4 días) sin elegir un número.
3. Entra a la apertura de las 08:45 en la dirección del impulso y sale a la apertura de las 15:00 NY. Sin stop: la ficha pide 1,25 ATR20 diario, que en 6 h de bonos casi nunca se toca; la cuenta prop se evalúa aparte.
4. 1 R = desvío del retorno 08:45 → 15:00 de las 120 sesiones previas del mismo mercado.

## Costos
`costos.friccion_rt_puntos` de ZN y ZB, base y adverso (spread real medido: 1 tick). El neto adverso tiene que ser > 0.

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 1, bruto ≥ 2 × costo, neto adverso > 0, p de placebo ≤ 0,10 y las operaciones medidas encajan (`encaje.verificar_medido`).
- REP: una sola lectura y sólo si está nominada. `REPLICA` si neto > 0 y p ≤ 0,10.
- Si el neto 2022–2026 es ≤ 0, no se opera aunque replique.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** tras el dato de las 08:30 los operadores rápidos fijan el primer precio, pero aseguradoras, fondos de renta fija y quienes cubren duración rehacen sus posiciones durante la sesión; si el ajuste es lento, el impulso de los primeros 15 minutos sigue hasta la tarde.
- **Cómo podría refutarse:** neto ≤ 0 en DESC o REP, neto adverso ≤ 0, o que seguir la dirección 08:25–08:45 rinda igual los días sin impulso grande (placebo `NADA`, entonces no es el dato).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 1 prueba.
Pregunta 2: exceso sobre la misma operación los días sin impulso grande (`NADA`, 400 sorteos de igual cantidad).
Encaje: cuenta=intradia_prop; ops_mes=9; ops_rep=336; bruto_sd=0.34
Frecuencia: unas 9 operaciones por mes (dos mercados, ≈ 5 días por mes).
