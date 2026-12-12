# Catálogo de condiciones — parte de calendario y eventos macro (2026-12-12)

Estado: RESULTADO PARCIAL — calibración descriptiva del PROCESO, no prueba. Sólo fechas: no lee precios, retornos ni desenlaces y no
suma al contador global. La parte por mercado (volatilidad, posición, apertura de NY), el VIX y la correlación entre mercados salen de la
corrida M1 en Kaggle, pendiente porque la cuenta tenía sus 5 corridas simultáneas ocupadas.
North Star sha256 (`preflight.north_star_sha256`): 16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345.

Lectura en dos preguntas: no aplica. Es una calibración del proceso, no evalúa ninguna estrategia ni gasta una prueba, así que no hay
salida de `decidir`.
Frecuencia: no aplica en R/mes (no hay operaciones ni retornos); la frecuencia que mide este documento es la de cada condición, en la tabla.

Cómo: `python tools/catalogo_calendario_20261212.py docs/research/catalogo_condiciones_20261212/CALENDARIO.json`. Días hábiles de los
meses DESC de A5 hasta 2026-09-30 (3060 días, 144 meses) y las marcas del calendario canónico del repo (`eventos_datos.EVENTOS`, que
cubre desde 2008: 130 meses DESC). Los feriados no se descuentan (exceso de 0 a 1 día por mes; la corrida M1 lo corrige con sesiones reales).
`apto` se juzga por episodios independientes por mes (racha de días seguidos = 1 episodio), con el umbral del mapa de potencia.

| Condición | Días/mes | Episodios/mes | Veredicto |
| --- | --- | --- | --- |
| cal_tier1 (cualquier dato de primer nivel) | 8,95 | 4,92 | apto |
| cal_lunes / cal_viernes | 4,2 | 4,2 | apto |
| cal_tier1_0830 | 5,60 | 3,62 | solo canasta amplia |
| cal_semana_opex | 5,00 | 1,00 | solo canasta amplia |
| cal_fin_mes / cal_inicio_mes | 1,7 | 1,0 | solo canasta amplia |
| cal_cpi / cal_nfp / cal_opex | 1,0 | 1,0 | solo canasta amplia |
| cal_vto_trimestral | 1,81 | 0,36 | raro |
| cal_fomc / cal_pre_fomc | 0,65–0,68 | 0,65–0,68 | raro |

Lo que dice para la ronda 2:
- Las condiciones de calendario son comunes a todos los mercados: la misma fecha en los 14, así que sumar mercados no agrega episodios
  independientes. Sólo `cal_tier1` y los días de la semana pasan solos el umbral de 4 episodios/mes.
- FOMC, CPI, NFP y opex sólo sirven como filtro dentro de una hipótesis que ya tenga frecuencia propia, o agrupados (p. ej. «día con dato
  de primer nivel»), no como evento único: con 1 episodio/mes la potencia ronda 0,25.
- Redundancias (|phi| ≥ 0,4): tier1 con tier1_0830 (0,71), semana de opex con vencimiento trimestral (0,55), opex con viernes (0,45) y con
  semana de opex (0,40). Conviene no probar los dos miembros de un par como hipótesis distintas.

Aporte al referente: más hipótesis con potencia suficiente por el mismo presupuesto de pruebas, sin gastar datos de validación.
