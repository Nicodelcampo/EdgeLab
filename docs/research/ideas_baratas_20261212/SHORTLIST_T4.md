# Ideas baratas, tanda T4 — reglas que pasaron la puerta × condiciones del catálogo (2026-12-12)

Estado: LISTA PRE-REGISTRADA (ver PREREGISTRO_T4.md). Nada medido todavía.

Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando». Releer el catálogo de condiciones del PR 216 contra las reglas que ya pagan
2 × costo da celdas nuevas sin inventar reglas: cada una es una madre que ya pasó la puerta, operada sólo cuando se da una condición.
Definición congelada: `edgelab/generador_prior/ideas_baratas_t4.py`.

## Cuentas
- 18 madres (16 pares regla × clase de la tanda 2, el gotobi del yen y el hueco de CME) × 11 condiciones = 198 cruces.
- No se declaran 44 (la condición define a la madre, o no aplica a la clase o a la hora); casi la madre 3 (ρ > 0,7);
  raros 64 (< 1 evento por mes en la canasta); se miden 87. Ninguno cae por costo: filtrar no cambia el costo por evento.
- Número efectivo de pruebas (participación de autovalores sobre la matriz ρ declarada): 18.0 las madres solas, 60.2 con
  las celdas, 42.2 agregadas por esta tanda. Es una cota alta: no descuenta la correlación entre madres de la misma clase.
- Prior sumado 3.84 (sobreestimado por la misma razón); ninguna confirmable; 24 celdas con mecanismo publicado o de terceros.
- Con las cuatro tandas: 202 celdas pre-registradas (40 + 72 + 3 + 87), ≈ 94 pruebas efectivas contra las ≈ 84 que busca la cartera débil.

## Celdas por madre (condición, ρ con la madre, eventos por mes)

- `EXTREMO10_TEND_K5__YEN` (9): cierre_extremo 0.59 4.5, racha_3 0.63 5.1, lejos_media 0.63 5.1, compresion_nr7 0.40 2.0, gap_grande 0.49 3.1, noche_estrecha 0.45 2.6, vol_alta 0.48 2.9, vol_baja 0.52 3.5, vol_sube 0.28 1.0
- `RACHA_REV_K10__YEN` (8): cierre_extremo 0.59 2.9, extremo_10 0.67 3.8, lejos_media 0.39 1.3, compresion_nr7 0.40 1.3, gap_grande 0.49 2.0, noche_estrecha 0.45 1.7, vol_alta 0.48 1.9, vol_baja 0.52 2.3
- `EXTREMO10_TEND_K10__METALES` (8): cierre_extremo 0.59 2.2, racha_3 0.63 2.5, lejos_media 0.63 2.5, compresion_nr7 0.40 1.0, gap_grande 0.49 1.5, noche_estrecha 0.45 1.3, vol_alta 0.48 1.4, vol_baja 0.52 1.7
- `CIERRE_EXTREMO_CONT_K10__YEN` (8): racha_3 0.59 2.9, extremo_10 0.60 3.0, lejos_media 0.39 1.3, compresion_nr7 0.40 1.3, gap_grande 0.49 2.0, noche_estrecha 0.45 1.7, vol_alta 0.48 1.9, vol_baja 0.52 2.3
- `GAP_CONT_K10__YEN` (8): cierre_extremo 0.48 1.9, racha_3 0.48 1.9, extremo_10 0.60 3.0, lejos_media 0.39 1.3, compresion_nr7 0.40 1.3, noche_estrecha 0.45 1.7, vol_alta 0.48 1.9, vol_baja 0.52 2.3
- `FUERA_RANGO_CONT_K10__YEN` (8): cierre_extremo 0.48 1.9, racha_3 0.48 1.9, extremo_10 0.60 3.0, lejos_media 0.39 1.3, compresion_nr7 0.40 1.3, noche_estrecha 0.45 1.7, vol_alta 0.48 1.9, vol_baja 0.52 2.3
- `ESTIRADO_REV_K10__METALES` (7): cierre_extremo 0.48 1.4, racha_3 0.63 2.5, compresion_nr7 0.40 1.0, gap_grande 0.49 1.5, noche_estrecha 0.45 1.3, vol_alta 0.48 1.4, vol_baja 0.52 1.7
- `ESTIRADO_REV_K5__YEN` (7): cierre_extremo 0.48 2.3, racha_3 0.63 4.0, compresion_nr7 0.40 1.6, gap_grande 0.49 2.4, noche_estrecha 0.45 2.0, vol_alta 0.48 2.3, vol_baja 0.52 2.7
- `RACHA_REV_K5__EUROPA` (6): cierre_extremo 0.59 2.8, extremo_10 0.67 3.6, lejos_media 0.39 1.2, compresion_nr7 0.40 1.3, vol_alta 0.48 1.8, vol_baja 0.52 2.2
- `EXTREMO10_TEND_K3__EUROPA` (6): cierre_extremo 0.59 2.2, racha_3 0.63 2.6, lejos_media 0.63 2.6, compresion_nr7 0.40 1.0, vol_alta 0.48 1.5, vol_baja 0.52 1.7
- `CIERRE_EXTREMO_CONT_K5__EUROPA` (6): racha_3 0.59 2.8, extremo_10 0.60 2.9, lejos_media 0.39 1.2, compresion_nr7 0.40 1.3, vol_alta 0.48 1.8, vol_baja 0.52 2.2
- `ESTIRADO_REV_K3__EUROPA` (4): cierre_extremo 0.48 1.1, racha_3 0.63 2.0, vol_alta 0.48 1.1, vol_baja 0.52 1.4
- `GOTOBI__USDJPY` (2): extremo_10 0.60 1.4, vol_baja 0.52 1.1

Las del hueco de CME y las de SHOCK_REV quedan todas raras: la madre tiene pocos eventos y cualquier filtro la deja bajo 1 por mes.

## Fuera antes de medir
- vix_invertido entero: el libro ya refutó la estructura de VIX como filtro (F-CRASH-VIX-INVERTIDA-REFUTADO y
  F-FILTROS-CONTEXTO-SIN-FILTRO, NO_REPETIR) y ATR y VIX cuentan como una sola mejora; eran 13 celdas que pasaban las puertas.
- ESTIRADO_REV × extremo_10 en las tres clases: el estiramiento casi siempre es un máximo o mínimo de 10 días (ρ 0,77).
- abre_fuera_rango (redundante con gap_grande), vix_alto y las 13 de calendario y macro del catálogo.

## Cómo medirlas
Las mide el hilo del generador (ronda 2), sólo en DESC y dentro de Kaggle: la madre tal como está en `ideas_baratas_t2.py` (o T1, T3) y
la condición con `catalogo_condiciones` v1 sobre la serie del propio mercado. Cada celda se reporta contra cero y contra su complemento
(los eventos de la misma madre sin la condición). REP sólo después de reportar DESC.
