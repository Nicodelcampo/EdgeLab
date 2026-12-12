# Réplica en REP del único nominado del lote 2: T-NQ sin noche estrecha (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `FILTROS_MASIVOS`, campaña `FILTROS_MASIVOS_REP_T_NOCHE`, 1 prueba. Etapa EF3 (réplica no mirada,
una sola lectura; HOLDOUT A5 y TERMINAL no se tocan). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Herramienta: `python tools/filtros_masivos_rep.py` → `RESULTADO_REP_T_NOCHE.json`.

Antecedentes: lote 2 (`RESULTADO_LOTE2.csv`): T-NQ sin `noche_estrecha` (rango 18:00–09:30 / ATR20 bajo su percentil 20 de 120)
nominado, único de 329 lados: n 1.983, media +0,055 R contra +0,015 de la madre (el lado con: −0,16), R mensual 0,83 vs 0,28,
t mensual 2,04, p 0,0002 (BH q 0,10). Causal: 0 % de operaciones entra antes de las 09:31. Coherente con otros lados de T no
nominados (T rinde más en días con movimiento: `vol_baja` sin, `gap_grande` con, `max_10` sin).
Potencia previa: REP tiene ~710 operaciones de T-NQ (contadas sin leer R); con cobertura 18,5 % y sd 1,12 R, MDE de con − sin ≈ 0,30 R
contra una diferencia de ~0,21 R en DESC: **la réplica tiene poca potencia**; un nulo NO refuta.
Diagnóstico de mecanismo: diferencia sin − con contra placebo de igual cobertura (permutación de bloques de 3 meses REP).
La condición se calcula con historia DESC + REP (nunca HOLDOUT) y se evalúa sólo en sesiones REP.
Frecuencia: ~11 operaciones/mes de T; el filtro deja afuera ~18 % de los días.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0, §4; regla congelada (mismo filtro, mismos parámetros, misma serie y costos).
Pregunta 1: ¿gana? T-NQ sin noche estrecha con media neta > 0 y t mensual > 0 en REP.
Pregunta 2: ¿de dónde? sin − con > 0 contra el placebo.

## Regla de decisión (fijada antes de correr)
- **CONFIRMA:** media sin > 0, t mensual > 0, diferencia > 0 con p < 0,05.
- **SIN_POTENCIA:** diferencia > 0 con p >= 0,05: sigue como pista, se mide en forward.
- **REFUTA:** diferencia <= 0.

## Justificación económica
T es una regla de apertura: necesita que el mercado se mueva después de las 09:30. Una noche sin rango anticipa un día sin
información nueva y sin recorrido, donde la apertura da señales falsas.

## Cómo podría refutarse
Diferencia de signo opuesto en REP, o media sin <= 0 (el filtro no salva a T aunque ordene).
