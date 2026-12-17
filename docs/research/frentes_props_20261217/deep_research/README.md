# Deep research externos (Gemini), 2026-12-17

Estado: REFERENCIA EXTERNA. Informes pedidos por Nico con los prompts de `../PROMPT_DEEP_RESEARCH.md` y
`../PROMPTS_DEEP_RESEARCH_2_Y_3.md`; convertidos de .docx a markdown sin cambiar el contenido. No son evidencia de EdgeLab: cifras,
reglas de props y papers se verifican antes de usarlos (varias reglas de props cambian en semanas).

| Archivo | Prompt | Estado |
|---|---|---|
| `DR1_ESTRATEGIAS_PROP_FIRMS.md` | 1: alternativas sistemáticas en props | recibido |
| `DR2_VALIDACION_BAJA_POTENCIA.md` | 2: confirmar con poca potencia | recibido |
| — | 3: costos reales de ejecución y fidelidad del simulador prop | pendiente |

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
