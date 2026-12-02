# Pre-registro — ORB-V3-MEC Mecánica de Ruptura, Día Anterior y Consolidación (2026-12-02)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — aplican K1–K56 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF2` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`ORB_VARIANTES`, `ORB_RR_MENOR`, `ORB-V2-MC`, `F-ORB5-BRUTO-ESTABLE`, `F-ORB-EMA20-NQ-STOP-OPUESTO`, `F-REELS-20261108`, `F-STOP-GRANDE-FRENTE-A-FRICCION`, `F-SALIDA-TECNICA-REGALA-LA-GANANCIA`).

Cambio respecto a falla previa:
1. Contra `F-ORB5-BRUTO-ESTABLE`, `F-ORB-EMA20-NQ-STOP-OPUESTO` y `F-REELS-20261108` (`[NO_REPETIR]`): no se opera ORB desnudo ni pullback a EMA20 con stop micro en mecha de 5m; todo stop lleva piso estructural `>= 0,65 * ATR20_D1` (garantizando fricción `<= 0,08 R` en los 5 futuros) y salida al cierre nativo de sesión (`fin_t`, nunca salida técnica temprana).
2. A diferencia de `ORB-V2-MC` (basado en breakout inmediato o fade 30m), se testean mecánicas explícitas post-ruptura (`RETRO` con timeout `<= 45 min` y cancelación por sobre-extensión `> 0,75 ATR20`, `CONSOL` `>= 3` velas M5 en caja `< 0,35 ATR20` y `< 0,60 ATR20` del OR, mezcla condicional según día previo `d-1`) más filtros causales de geometría de vela (`vela_atr`, `mecha_contra_pct`), tipo de día previo y VWAP (`rasgos_comunes`).

Potencia previa: Evaluación agregada sobre 5 futuros M1NT8 ortogonales (`NQ, ES, GC, CL, 6E`, 2006/2008–2025-07; `conteo = 160` celdas totales <= 500 de K4). Se declara uso de spread estimado 1 tick para `CL` (K33). Meta mínima operativa por celda nominada: `n >= 30` sesiones, fricción `<= 0,08 R` y superación del nulo de búsqueda (`p95`) y control pareado `ORB_CTRL`.

Diagnóstico de mecanismo: cada perilla (`OR5/OR15/OR30`, vela `M1/M5`, `%` mecha, retroceso `RETRO` vs consolidación `CONSOL`, mezcla por día anterior `d-1`) genera una definición booleana propia comparada frente a `ORB_CTRL` en `tablas.py explorar` y filtrada con `edgelab.metasimu.confianza_v3` (`M = 160` celdas) por episodios `DESC`.

- **Justificación económica:** La ruptura inicial del rango de apertura suele atrapar ruido de barrido cuando ocurre tras días ya extendidos o con velas de mecha larga en contra, mientras que esperar confirmación estructural tras la ruptura (retroceso medido antes de sobre-extenderse o consolidación estrecha pegada al OR tras días comprimidos/inside) selecciona desequilibrios reales de inventario con capacidad de extenderse hasta el cierre nativo.
- **Cómo podría refutarse:** (a) Si ninguna de las 8 definiciones ni sus filtros `d-1`/VWAP supera a `ORB_CTRL` o al percentil 95 del nulo de búsqueda en `DESC`; (b) si la ventaja bruta colapsa bajo costos canónicos `1x/2x` (banda `C4` en Confianza V3).

## Definiciones e hipótesis a explorar (`160` celdas totales)
1. `OR5_M1_DIR`, `OR15_M5_DIR`, `OR30_M5_DIR` (temporalidad de rango + vela cerrada M1/M5).
2. `OR15_RETRO`, `OR30_RETRO` (retroceso `>= 35%`, timeout `45 min`, cancelación `> 0,75 ATR20`).
3. `OR15_CONSOL`, `OR30_CONSOL` (`>= 3` velas M5 en rango `< 0,35 ATR20` y distancia `< 0,60 ATR20`, `<= 60 min`, re-ruptura a favor).
4. `OR_MEZCLA_DIA` (diversificación condicional según día previo `d-1` comprimido vs tendencial).
5. Control pareado: `ORB_CTRL` + filtros causales (`prev_trend`, `prev_range`, `prev_inside`, `prev_compresion`, `prev_expansion`, `prev_cierre_ext`, `vela_grande`, `mecha_chica`, `mecha_grande` + VWAP de `rasgos_comunes`).
