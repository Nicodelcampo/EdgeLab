# Filtros masivos, lote 3: amplitud y rotación entre índices (ES/EMD/RTY) sobre 24 estrategias de índices (pre-registro, 2026-12-12)

Estado: PRE-REGISTRO. Familia `AMPLITUD_INDICES`, campaña `FILTROS_MASIVOS_LOTE3`. Etapa EF2 (DESC nomina; REP confirma una vez;
HOLDOUT A5 y TERMINAL no se tocan). North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pedido de Nico (2026-12-12): probar la amplitud de mercado (ES contra MidCap EMD y Russell RTY) como filtro, ejecutando en el índice.
Herramientas: `tools/amplitud_es_emd.py condiciones` (filtros) y `tools/filtros_masivos_correr.py correr --lote 3`.

Antecedentes: ninguna familia de EdgeLab midió amplitud ni rotación entre índices (`tools/antecedentes.py`); LIDERAZGO_ES_EMD (hoy):
EMD no adelanta a ES en minutos (RESULTADO_LIDERAZGO.md), por eso acá sólo hay filtros de régimen diario y la divergencia de las 10:30.
Lotes 1 y 2 de FILTROS_MASIVOS: mismos controles y nulo calibrado (ruido 4,5 %, filtros falsos 5,0 % bajo 0,05).
Potencia previa: 111 lados medibles en 22 series; MDE (80 %, α 5 %, sd ≈ 1 R) de con − sin: p10 0,12 R, mediana 0,31 R, p90 0,41 R.
Diagnóstico de mecanismo: placebo de igual cobertura (permutación de bloques de 3 meses, 2.000 réplicas, 50.000 si p <= 0,01).
Frecuencia: la de cada serie madre; los filtros de rotación cubren ~45–50 % de las sesiones, volatilidad relativa ~26 %, divergencias 3–7 %.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0–§9; §4 sin selección (tabla completa); K60 sólo DESC (las condiciones de ES, EMD
y RTY se calculan sólo con sesiones DESC); costos canónicos ya en el R de cada serie; ejecución en el índice propio, EMD sólo como dato.
Pregunta 1: ¿gana? Lado filtrado con media neta > 0 y t mensual > 0 en DESC; confirma REP (una vez) y forward.
Pregunta 2: ¿de dónde? Diferencia con − sin contra el placebo de igual cobertura.

## Filtros (7, fijados antes de mirar R; la divergencia se ajustó sólo por cobertura, ver código)
- `rot_emd5_pos`, `rot_emd10_pos`: suma del retorno diario EMD − ES en las 5 / 10 sesiones contiguas previas > 0 (las medianas lideran).
- `rot_rty5_pos`, `rot_rty10_pos`: lo mismo con RTY (dato desde 2017: definido en ~30 % de las sesiones).
- `volrel_emd_alta`: ATR%20 de EMD / ATR%20 de ES de la sesión previa en su percentil > 80 de las 252 previas (estrés en medianas).
- `div_1030_techo` / `div_1030_piso`: a las 10:30 NY, ES en el tercio alto (bajo) de su primera hora RTH y la posición de EMD en la
  suya al menos 0,25 por debajo (encima). Sólo para entradas desde las 10:31 (momento `rango_inicial`).
- Series: las 24 de índices de los lotes 1 y 2 (IBS, IBSD, TT, ATH lote 2 en NQ/ES/YM/RTY; A20, T, R, Z-banda, RQ5).
- Nominación: BH q 0,10 sobre los 111 lados + media > 0 + t mensual > 0.

## Cómo podría refutarse
- Ningún lado sobrevive BH: la amplitud entre índices no ordena estas estrategias con efecto >= 0,1–0,4 R.
- Diferencia de signo opuesto en REP para un nominado.

## Justificación económica
Un rally sostenido sólo por mega-caps (amplitud estrecha) o el estrés que aparece primero en empresas medianas (más sensibles al
crédito) indican un régimen distinto para reversión y tendencia; si se conoce antes de entrar, filtra.
