# Filtros masivos, lote 1: 68 filtros sobre 29 series de ATH-PLANTILLAS (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `FILTROS_MASIVOS`, campaña `FILTROS_MASIVOS_LOTE1`. Etapa EF2 (DESC nomina; REP confirma una vez;
HOLDOUT A5 y TERMINAL no se tocan). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pedido de Nico (2026-12-12): «mayor cantidad de filtros posibles en la mayor cantidad de estrategias posibles», incluidas las que no
entraron al podio. Fuera de la búsqueda ciega congelada (`config/congelamientos.json`): es una campaña declarada por Nico, con universo
y matriz escritos antes de mirar resultados (`PROPUESTA.md`, `UNIVERSO.json`, `FILTROS.json`, `CELDAS_LOTE1.csv`).

Antecedentes: «filtro de régimen sobre estrategia existente» (`tools/antecedentes.py`): FILTROS_CONTEXTO (35 pruebas,
F-FILTROS-CONTEXTO-SIN-FILTRO, NO_REPETIR sobre FUNDEDSYNC/RQ5), FILTRO_PICOS_A5 (80, F-FILTRO-PICOS-NO-AGREGA), MEJORA_20261116
(F-AJUSTE-FINO-NO-PAGA), F-GEX-DIA-TENDENCIA (NO_REPETIR sobre la canasta T+Franklin+SOM), F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES,
F-PICOS-DEFENDIDOS-ES-REFUTADA.
Cambio respecto a falla previa: otras estrategias (las 30 series de ATH-PLANTILLAS; ninguna fue filtrada antes), un nulo por celda de
igual cobertura (rotación de meses; las campañas anteriores comparaban con/sin sin nulo de cobertura) y una corrida previa sobre ruido
puro. No se re-prueba nada sobre Franklin, la canasta T+Franklin+SOM, picos de LUX-IMB ni zonas defendidas de ES.
Potencia previa: 1.364 lados medibles; MDE (80 %, α 5 %, sd ≈ 1 R) de la diferencia con − sin: p10 0,18 R, mediana 0,38 R, p90 0,65 R.
Con BH sobre 1.364 lados sólo sobreviven efectos grandes; un nulo acá NO mata un filtro (SIN_POTENCIA) y lo dice el resultado.
Diagnóstico de mecanismo: placebo de igual cobertura (300 rotaciones circulares de meses por mercado, las mismas para todos los
filtros; filtros horarios: permutación dentro del mes). Corrida previa sobre ruido puro (R permutado dentro de cada serie) que tiene
que nominar ≈ 0 (F-CHECKLIST-INDAGACION-RASGOS).
Frecuencia: la de cada serie madre (1,4–20 ops/mes); un filtro la baja. Se publica R por mes del lado filtrado contra la madre.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§9; §4 sin selección (se publica la tabla completa de 1.364 lados); K60 sólo DESC;
costos canónicos (las series ya traen R neto con `edgelab/costos.py`, base); K68 no aplica (no usa Carril 2).
Pregunta 1: ¿gana? El lado filtrado tiene media neta > 0 y t mensual > 0 en DESC; la confirmación es REP (una vez) y forward.
Pregunta 2: ¿de dónde? La diferencia con − sin contra el placebo de igual cobertura (el filtro tiene que superar a cualquier
condición con la misma frecuencia mensual).

## Qué se mide
- **Series (30, 29 con lados medibles):** `OPS_*_DESC.csv.gz` de `ath_plantillas_20261209` (IBS-NQ/ES/YM, IBS10-ES/YM/RTY/GC/6E,
  IBSD × 5 mercados × 2 salidas, DONCH-GC, TT-NQ/YM, ATREXP-GC, ATRORO-GC, FRMS-NQ, FURETEST-ES, GOLONG-NQ, RSIEMA-NQ, TJR-NQ,
  RB-DE40, RB-USDJPY). Se usan tal cual (R neto base). Hora de entrada: la del archivo, o la de la regla si sólo trae fecha (IBS 15:55,
  IBSD 16:59, RB-DE40 04:00, RB-USDJPY 23:00 del día previo). Sesión = fecha CME de (t + 6 h); operación con sesión no DESC se excluye
  (ATRORO-GC: 3).
- **Filtros (70 construidos):** catálogo de condiciones (28), horarios (28), extraídos de EdgeLab (IBS previo, SMA10/20, momentum
  10/20, gaps, noche, VIX bajo/cae, DIX alto, GEX negativo) y literatura (pre-feriado, turn of month, mitad de mes, post-opex, enero,
  sell in May, fin de trimestre, luna nueva, semana electoral). Todas las condiciones se calculan sólo con sesiones DESC.
- **Celda = serie × filtro; lado = «con» (operar sólo si el filtro está activo) o «sin».** Controles (target-free, ya aplicados en
  `CELDAS_LOTE1.csv`, sin mirar R): NO_CAUSAL si > 20 % de las operaciones entran antes de que el filtro se conozca; SIN_DATO si < 30 %
  definidas; DEGENERADO si cobertura < 5 % o > 95 %; lado medible con ≥ 100 operaciones y ≥ 40 % de los meses definidos.
- **Estadístico:** media por operación del lado menos la del otro lado; p unilateral contra el placebo.
- **Nominación:** BH q 0,10 sobre los 1.364 lados, y además media neta del lado > 0 y t mensual > 0.
- **Después (no en esta corrida):** cada nominada se mide en REP de su serie (OPS_*_REP existentes; para las demás se generan sólo
  las operaciones REP de esa serie). Aviso: el REP de la madre ya fue mirado en ATH-PLANTILLAS; lo nuevo es la interacción filtro × REP.

## Cómo podría refutarse
- Si la corrida sobre ruido puro nomina más de 3 lados, el motor tiene un sesgo y la corrida real no se lee.
- Si ningún lado sobrevive BH: no hay filtro de efecto grande en estas series (con potencia sólo para ≥ 0,2–0,4 R).
- Un filtro nominado que en REP tiene la diferencia con signo opuesto queda refutado.

## Justificación económica
Cada filtro declara su mecanismo en `FILTROS.json` (régimen de volatilidad, flujo de calendario, posicionamiento de opciones,
tendencia). La idea es que una estrategia con ventaja chica la concentre en un régimen: si el régimen es identificable antes de
entrar, filtrar sube la ventaja por operación sin cambiar la regla.

## Desenlaces
`RESULTADO_LOTE1.csv` (todos los lados, sin selección) y `RESULTADO_LOTE1.md`. MEDIDO/NO MEDIDO en el mismo commit.
