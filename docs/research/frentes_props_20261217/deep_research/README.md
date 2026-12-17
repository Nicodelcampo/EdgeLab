# Deep research externos (Gemini), 2026-12-17

Estado: REFERENCIA EXTERNA. Informes pedidos por Nico con los prompts de `../PROMPT_DEEP_RESEARCH.md` y
`../PROMPTS_DEEP_RESEARCH_2_Y_3.md`; convertidos de .docx a markdown sin cambiar el contenido. No son evidencia de EdgeLab: cifras,
reglas de props y papers se verifican antes de usarlos (varias reglas de props cambian en semanas).

| Archivo | Prompt | Estado |
|---|---|---|
| `DR1_ESTRATEGIAS_PROP_FIRMS.md` | 1: alternativas sistemáticas en props | recibido |
| `DR2_VALIDACION_BAJA_POTENCIA.md` | 2: confirmar con poca potencia | recibido |
| `DR3_COSTOS_REALES_Y_SIMULACION_PROP.md` | 3: costos reales de ejecución y fidelidad del simulador prop | recibido |

## Lo que le cambia a EdgeLab (lectura del agente, a verificar)
- **Reglas de props (DR1, a confirmar en el checkout):** Topstep bloqueó Combines nuevos para Argentina (15-12-2026); FTMO Swing pasa a 3 % de pérdida diaria
  en "países seleccionados" (17-12-2026); Apex prohíbe bots. CME redefine "no profesional" desde 2027-03 (costo de datos en props).
  LucidFlex y Tradeify Select Flex quedan como carril intradía; Darwinex Zero como carril swing sin drawdown.
- **Candidatas intradía para Lucid (DR1, sin antecedente propio que las mate):** momentum de la última media hora (Baltussen et al. 2021)
  en ES/MES y deriva de apertura europea condicional a venta en la última hora US (Boyarchenko et al. 2023). Ambas con datos ya en NT8.
  Antes de pre-registrar: `python -m edgelab buscar` (puede haber antecedentes de última media hora) y `python -m edgelab movimiento`.
- **Matemática de cuenta (DR1):** con resets baratos la cuenta es una opción; el criterio "contra no-edge" ya lo cubre `python -m edgelab cuenta`.
  Sugiere tamaño fijo 15–20 % del DD en evaluación (no escalar por colchón) y cuentas paralelas con patas distintas, no copias.
- **Potencia (DR2):** coincide con `potencia` (S3: 23 % en 12 meses). Advirtió no sumar historia cripto vieja a la prueba confirmatoria: en
  `cripto_s3_rep_20261217` 2020 fue justamente el único tramo positivo y 2021–2026 dio negativo (no replica).
  Propone para pistas con t ≈ 1: auditar en DESC el error estándar agrupado por episodio (las liquidaciones caen juntas) antes de gastar REP,
  medir aporte a la cartera confirmada en vez de la pista sola, y e-BH en lugar de BH bajo dependencia. Candidatos a extender el CLI.

## Resultado de las ideas del DR1 (2026-12-17)
7 de 10 ya estaban medidas y cerradas en el repo; la última media hora, la apertura europea y el post-FOMC se midieron hoy y no pasan
(`deriva_apertura_europea_20261217`, `post_fomc_deriva_20261217`). Base de commodities sin datos; spillover HG/NKD espera la descarga.
**Para el próximo prompt externo:** pegar `docs/research/CONTEXTO_PARA_PROPONER.md` (`python -m edgelab contexto-ideas --write`) y pedir
que cada idea traiga su línea «Encaje:»; las que no encajan con `config/necesidades.json` no se aceptan.

## Lo que el DR3 le pide a EdgeLab (a verificar)
- Calibrar `python -m edgelab cuenta` contra una serie sin ventaja que paga costos: en una evaluación 50K EOD debería aprobar ≈ 11–17 %
  (Topstep 16,8 %, Tradeify 17,2 % publicados); más de 25 % indica un simulador optimista. Es la prueba 1 de las 10 de la sección 4.
- Medir costos con muestreo repartido en el año (5 días por mes) en vez de 2–3 semanas de verano; el spread medido hoy es de jul–sep 2026.
- Umbral de admisión prop: ≥ 0,15 R neto en futuros con slippage 1,5× (≈ lo que ya exige «bruto ≥ 2 costos»).
- Excluir de intradía con stop corto QG, EMD y NKD en horario US por fricción (coincide con lo medido en el lote 2 de spreads para EMD).
