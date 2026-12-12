# Catálogo de condiciones baratas para la ronda 2 — resultado de la corrida M1 (2026-12-12)

Estado: RESULTADO — calibración descriptiva del PROCESO, no prueba. Mide cuán seguido ocurre cada condición y cuánto se repite entre
mercados; no lee retornos ni desenlaces, no evalúa ninguna estrategia y no suma al contador global ni a TRIAL_REGISTRY.
North Star sha256 (`preflight.north_star_sha256`): 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Lectura en dos preguntas: no aplica. No hay hipótesis evaluada ni salida de `decidir`; es un insumo para elegir condiciones de la ronda 2.
Frecuencia: no aplica en R/mes (no hay operaciones); la frecuencia medida es la de cada condición, en episodios independientes por mes.

Cómo: Kaggle, cuaderno privado `edgelab-catalogo-condiciones-20261212` (versión 1, sin internet), dataset `edgelab-nt8-m1-futuros`.
Script en `script_kaggle_enviado.py`, generado por `tools/kaggle_catalogo_condiciones_20261212.py`; salida completa en
`CATALOGO_CONDICIONES.json`. Sólo meses DESC de A5 hasta 2026-07-31 (68 tramos, 3060 días hábiles): el filtro se aplica al leer el
parquet y un assert por mercado corta si entra una vela de otro mes; el VIX se recorta a DESC antes de leer valores (2960 días).
El script trae huellas sha256 de sus tramos y fuentes, y pasó ese control. 14 mercados, 288 s. Empalmes de contrato ajustados por suma a
nivel sesión con el criterio conservador de `roll_nt8` (K68).

`apto` = episodios efectivos por mes ≥ 4 (mapa de potencia del PR 211: 4/mes ≈ 0,65 de potencia), 1–4 «solo canasta amplia», < 1 «raro».
Para las condiciones por mercado, episodios efectivos = suma de episodios de la canasta × N_efectivo / mercados (N_efectivo de la
matriz phi entre mercados de esa condición).

## Condiciones por mercado

| Condición | Tasa base | Episodios/mes por mercado | phi dentro / entre clases | N_ef de 14 | Episodios ef./mes (14) | Veredicto |
| --- | --- | --- | --- | --- | --- | --- |
| abre_fuera_rango | 0,38 | 5,2 | 0,47 / 0,09 | 8,1 | 40,7 | apto |
| cierre_extremo | 0,23 | 3,8 | 0,39 / 0,05 | 9,5 | 35,2 | apto |
| gap_grande | 0,24 | 3,7 | 0,51 / 0,13 | 7,2 | 24,9 | apto |
| racha_3 | 0,23 | 2,5 | 0,35 / 0,05 | 10,0 | 24,4 | apto |
| compresion_nr7 | 0,16 | 2,5 | 0,39 / 0,14 | 8,6 | 21,4 | apto |
| noche_estrecha | 0,20 | 2,8 | 0,51 / 0,14 | 7,3 | 20,7 | apto |
| max_10 | 0,19 | 2,0 | 0,46 / 0,06 | 8,4 | 17,7 | apto |
| min_10 | 0,17 | 1,9 | 0,54 / 0,09 | 7,3 | 14,4 | apto |
| lejos_media | 0,15 | 1,5 | 0,44 / 0,08 | 8,5 | 12,2 | apto |
| expansion_rango | 0,04 | 0,7 | 0,52 / 0,16 | 6,7 | 4,6 | apto (justo) |
| vol_sube | 0,08 | 0,5 | 0,56 / 0,22 | 5,8 | 3,2 | solo canasta amplia |
| vol_baja | 0,27 | 0,4 | 0,52 / 0,22 | 6,0 | 2,4 | solo canasta amplia |
| vol_alta | 0,23 | 0,3 | 0,65 / 0,30 | 4,4 | 1,2 | solo canasta amplia |

Por clase (episodios efectivos/mes): con una sola clase llegan a 4 sólo las condiciones de apertura y posición rápidas. Ejemplos:
abre_fuera_rango 7–14 en cada clase; cierre_extremo 6–11; gap_grande 5–10; compresion_nr7 4–7; max_10 3–5 (Rates 2,7); racha_3 3,5–7.
En Rates (ZN, ZB) el N_ef de la clase es 1,2–1,5, así que casi nada pasa de 4 con esa clase sola.

## Condiciones comunes (VIX)

| Condición | Días/mes | Episodios/mes | Veredicto |
| --- | --- | --- | --- |
| vix_invertido (VIX9D > VIX) | 5,6 | 1,5 | solo canasta amplia (desde 2011: 2233 días) |
| vix_alto (percentil 80 de 252 días) | 4,6 | 0,6 | raro |

Las de calendario y macro se toman de `RESULTADO_CALENDARIO.md` y `CALENDARIO.json`: esa medición limita las de eventos a la
cobertura del calendario canónico (desde 2008). Esta corrida las repite sobre las sesiones de mercado con ceros antes de 2008, y por eso
da algo menos (por ejemplo cal_tier1 4,4 episodios/mes en vez de 4,9); sólo se usan acá para la redundancia.

## Redundancia (phi promedio sobre mercados, |phi| ≥ 0,4)

- cal_tier1 ~ cal_tier1_0830: 0,70
- cal_semana_opex ~ cal_vto_trimestral: 0,55
- cal_opex ~ cal_viernes: 0,45
- gap_grande ~ abre_fuera_rango: 0,44
- cal_nfp ~ cal_viernes: 0,40

Ningún par de régimen de volatilidad y posición pasa 0,4: las condiciones por mercado miden cosas distintas entre sí.

## Lectura para la ronda 2

1. Las condiciones de apertura y posición (abre_fuera_rango, cierre_extremo, gap_grande, racha_3, compresion_nr7, noche_estrecha,
   max_10/min_10, lejos_media) dan potencia suficiente en una canasta de dos clases o más y, varias, dentro de una sola clase.
2. Los regímenes de volatilidad (vol_alta, vol_baja, vix_alto) duran semanas (persistencia ≈ 0,9): sirven como filtro que parte la
   muestra, no como evento. Como evento dan menos de 4 episodios por mes aun con los 14 mercados.
3. Los eventos macro sueltos (FOMC, IPC, NFP) son raros: < 1 episodio por mes. Sólo cal_tier1 junto llega a 4.
4. Entre pares redundantes conviene elegir uno: cal_tier1 en vez de cal_tier1_0830, y gap_grande o abre_fuera_rango, no los dos.

Aporte al referente: más hipótesis con potencia suficiente por el mismo presupuesto de pruebas, sin gastar datos de validación.
