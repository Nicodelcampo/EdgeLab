# Pre-registro — IMP-ESF-PICOS Asimetría de Esfuerzo Interno y Picos como Objetivo (2026-12-02)

Estado: preregistrado
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — aplican K1–K56 (causalidad K48, potencia K49, K32 pre-registro antes de P&L, K33 costos estimados declarados en CL, custodia A5 estricta < 2025-08-01).
North Star (`docs/NORTH_STAR.md`): sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Protocolo: `EF2` / A5 estricto (`DESC <= 2018-12-31`, `REP 2019-01-01..2025-07-31`, `HOLDOUT >= 2025-08-01` sellado e intocable).

Antecedentes: `tools/antecedentes.py` (`PICOS_DEFENDIDOS`, `LUXIMB_HVN`, `LUXIMB_HVN2`, `HFT_RUPTURA`, `F-HFT-RUPTURA-RASGOS-SIN-EFECTO`, `F-STOP-GRANDE-FRENTE-A-FRICCION`).

Cambio respecto a falla previa:
1. Contra `F-HFT-RUPTURA-RASGOS-SIN-EFECTO` y estudios previos de clusters HFT (`[NO_REPETIR]`): no se evalúan clusters HFT ni pendientes de EMA9/21 como filtro en zonas HFT; aquí se mide directamente la asimetría esfuerzo-resultado entre piernas M5 consecutivas (`L1` vs `L2`) usando tres métricas objetivas: recorrido interior (`sum(H - L)`), volumen acumulado y cantidad de velas.
2. Contra reglas de stop micro en M1: toda entrada impone piso estructural `>= 0,60 * ATR20_D1` (fricción esperada `<= 0,08 R`) y compara explícitamente direcciones opuestas (`CONT` vs `FADE`/`REV`) más target en picos confirmados `PICOS_TGT_ESF_ALTO` contra su control sin esfuerzo `PICOS_CTRL`.

Potencia previa: Evaluación agregada sobre 5 futuros M1NT8 ortogonales (`NQ, ES, GC, CL, 6E`, 2006/2008–2025-07; `conteo = 85` celdas totales <= 500 de K4). Se declara uso de spread estimado 1 tick para `CL` (K33). Criterio mínimo por celda: `n >= 30`, fricción `<= 0,08 R`, superación de control pareado y del p95 del nulo de búsqueda.

Diagnóstico de mecanismo: `tablas.py explorar` compara todas las celdas frente a su control (`PICOS_CTRL`, `_FADE`, `_REV`) y los filtros de esfuerzo (`path_alto`, `path_bajo`, `vol_alto`, `velas_altas`) y distancia a picos (`dist_lejos`, `dist_media`), evaluando calibración en `edgelab.metasimu.confianza_v3` (`M = 85`) en `DESC`.

- **Justificación económica:** Según la ley esfuerzo-resultado (Wyckoff/microestructura intradía), un movimiento de retroceso `L2` que consume mucho mayor volumen, número de velas o recorrido interno (`sum(H - L)`) que el impulso previo `L1` refleja absorción activa o acumulación de liquidez; inversamente, un impulso `L1` de alto esfuerzo seguido de retroceso con bajo recorrido interno (`<= 0,65x`) refleja falta de oferta contraria. Además, cuando el impulso parte desde una serie de picos previos confirmados (`>= 2` extremos cercanos), esa zona actúa como liquidez objetivo al revertir con esfuerzo elevado.
- **Cómo podría refutarse:** (a) Si `REV_ESF_ALTO_CONT` y `_FADE` empatan con el azar (`|t| < p95` nulo), mostrando que la asimetría de recorrido/volumen/velas no predice dirección; (b) si `PICOS_TGT_ESF_ALTO - PICOS_CTRL <= 0` en cualquier tramo de distancia `dist_picos_atr`.

## Definiciones e hipótesis a explorar (`85` celdas totales)
1. `REV_ESF_ALTO_CONT` vs `REV_ESF_ALTO_FADE` (`L2` con `>= 1,5x` recorrido interno, volumen o velas).
2. `IMP_ESF_ALTO_CONT` vs `IMP_ESF_ALTO_REV` (inversa: `L1` dominante y `L2` con `path_ratio <= 0,65`).
3. `PICOS_TGT_ESF_ALTO` vs `PICOS_CTRL` (objetivo en cluster de picos confirmados tras impulso alejado y reversión con esfuerzo elevado).
