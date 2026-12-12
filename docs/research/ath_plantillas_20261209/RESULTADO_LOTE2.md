# ATH-PLANTILLAS lote 2: resultado (2026-12-09)

Estado: RESULTADO. Pre-registro `PREREGISTRO_LOTE2.md` (commit previo); motor `tools/ath_lote2.py` (commit `d35768780`, tests
`tests/research/test_ath_lote2.py`); detalle `RESULTADO_LOTE2_{DESC,REP}.json`, operaciones `OPS_*`. Futuros con roll por razón,
costos canónicos (base; adverso en el JSON), máscara A5. pm = placebo de momento, pd = placebo de dirección (p de que el placebo iguale
o supere a la regla).

## DESC (tamiz, BH q 0,10 sobre 18 de la familia; IBS10-NQ = IBS-NQ del lote 1, contada una vez)
| Regla | n | R neto | IC 90 % | p | pm (p) | pd (p) | 2006–11 / 12–17 / 18+ | Tamiz |
|---|---|---|---|---|---|---|---|---|
| Canasta IBS (NQ 0,10 + ES 0,20 + YM 0,20) | 113 meses | **+0,285 R/mes** | +0,12 / +0,45 | 0,001 | — | — | — | NOMINADA |
| IBS-ES (0,20) | 396 | +0,129 | +0,06 / +0,20 | 0,003 | −0,01 (0,00) | (0,00) | +0,22 / +0,07 / +0,10 | NOMINADA |
| IBS10-ES (V1) | 230 | +0,149 | +0,06 / +0,24 | 0,008 | (0,00) | (0,00) | +0,25 / +0,20 / +0,04 | NOMINADA |
| TT-NQ (SMA9) | 332 | +0,137 | +0,04 / +0,24 | 0,012 | +0,05 (0,08) | (0,00) | +0,02 / +0,22 / +0,17 | NOMINADA |
| TT-YM (SMA25) | 277 | +0,123 | +0,02 / +0,23 | 0,026 | +0,01 (0,07) | (0,01) | +0,05 / +0,21 / +0,11 | NOMINADA |
| Donchian oro (GC) | 371 | +0,096 | +0,01 / +0,19 | 0,032 | −0,08 (0,00) | (0,00) | +0,06 / +0,10 / +0,11 | NOMINADA |
| ATR Expansion oro | 1.046 | +0,083 | +0,00 / +0,17 | 0,049 | −0,02 (0,02) | (0,00) | +0,10 / +0,08 / +0,08 | no pasa BH (0,049 > 0,044) |
| IBS-YM (0,20) | 386 | +0,080 | −0,00 / +0,15 | 0,058 | (0,03) | (0,02) | +0,22 / +0,02 / +0,02 | no pasa |
| IBS10-YM (V1) | 224 | +0,095 | −0,01 / +0,20 | 0,060 | (0,03) | (0,05) | +0,22 / +0,08 / +0,01 | no pasa |
| IBS10-RTY (V1) | 105 | +0,044 | −0,11 / +0,19 | 0,30 | (0,19) | (0,27) | — / −0,16 / +0,06 | no pasa (MDE 0,23) |
| 4H FU Retest ES | 259 | −0,019 | −0,09 / +0,05 | 0,67 | | | | no pasa |
| Friday Range Monday Short NQ | 123 | −0,031 | −0,53 / +0,53 | 0,53 | | | | SIN_POTENCIA (MDE 0,83) |
| Go Long NQ | 1.313 | **−0,014** | −0,025 / −0,002 | 0,97 | | | | REFUTADA (IC < 0, MDE 0,02) |
| RSI + EMA NQ | 693 | **−0,204** | −0,27 / −0,14 | 1,00 | | | | REFUTADA |
| TJR Asian Sweep NQ | 1.977 | **−0,265** | −0,32 / −0,21 | 1,00 | | | | REFUTADA |

## REP (una vez, sólo nominadas) y lectura en dos preguntas (LECTURA-A1)
| Regla | n | R neto | p | Sharpe anual (p) | pm (p) | pd (p) | 2018+ | Pregunta 1 | Fuente | Decisión |
|---|---|---|---|---|---|---|---|---|---|---|
| Donchian oro | 106 | +0,146 | 0,073 | 0,85 (0,057) | −0,05 (0,04) | (0,01) | +0,30 | NO_CONCLUYENTE | ACIERTO | **FORWARD_REGLA** |
| IBS-NQ (lote 1) | 64 | +0,181 | 0,080 | 0,73 (0,087) | (0,11) | — | +0,16 | NO_CONCLUYENTE | ACIERTO | **FORWARD_REGLA** |
| Canasta IBS | 42 meses | +0,259 R/mes | 0,096 | 0,68 (0,101) | — | — | — | NO_CONCLUYENTE | (patas) | **FORWARD** |
| TT-NQ | 94 | +0,115 | 0,095 | 0,68 (0,101) | +0,03 (0,20) | (0,06) | +0,12 | NO_CONCLUYENTE | LADO (REP) | FORWARD_LO_MAS_SIMPLE |
| IBS10-ES | 65 | +0,113 | 0,24 | 0,38 | (0,35) | (0,18) | +0,11 | NO_CONCLUYENTE | EXPOSICION | sin replicar |
| IBS-ES | 121 | +0,050 | 0,27 | 0,30 | +0,05 (0,55) | (0,20) | +0,03 | NO_CONCLUYENTE | EXPOSICION | sin replicar |
| TT-YM | 58 | +0,049 | 0,36 | 0,18 | (0,49) | (0,29) | −0,07 | NO_CONCLUYENTE | EXPOSICION | sin replicar |

Pregunta 1 con BH sobre las 7 nominadas: el umbral menor es 0,014 → **ninguna `GANA`**. Ninguna `NO_GANA` (los IC del Sharpe llegan
por encima de 0,30: falta potencia, MDE del Sharpe ≈ 1,1 con 42 meses). IBS-YM se corrió en REP sólo como pata de la canasta (no
nominada): +0,127, Sharpe 0,85.

## Lectura
- **Lo que vive (forward):** Donchian en oro es lo más interesante del lote: positiva en los tres períodos, +0,30 en 2018+ de REP, y
  le gana a los dos placebos en DESC y en REP (el canal de 175 H1 con trailing cobra por acierto, no por estar comprado en oro). IBS-NQ
  y la canasta IBS siguen vivas. TT-NQ replica en signo pero en REP no le gana al momento: es lado (largo) más que el lunes.
- **Lo que no replica:** IBS-ES, IBS10-ES y TT-YM: positivas en DESC por exposición larga; en REP el placebo de momento rinde igual.
- **Refutadas con potencia:** Go Long, RSI+EMA y TJR (negativas con IC entero bajo 0 y miles de operaciones). FU Retest, sin efecto.
- **Matices:** la traducción de TJR (estado de estructura) y la secuencia de `hold` no tienen paridad verificada contra la plataforma;
  la refutación vale para esta traducción. Friday-Monday: el riesgo de la plantilla se mide desde la apertura (`volume.money(…, entry:
  open, stop)`), así que R = 0,1 × ATR14 (el pre-registro decía «distancia de la entrada»; se aclara, no se cambia la decisión: sin
  potencia de todos modos). Donchian: el bloqueo de lado se aplica al entrar (texto de la descripción), no sólo mientras hay posición.
- **No medidas:** JP225, canasta oficial con JP225, DE40 (2), USDJPY (2): sin datos.

## Líneas obligatorias (agregadas el 2026-12-12)

Calculadas después del resultado con `edgelab.research.diagnostico_grilla` y `edgelab.research.lectura_dos_preguntas` sobre los
`OPS_*` y JSON ya guardados (sin datos nuevos ni bloques sellados); no cambian el desenlace de arriba.

Lectura en dos preguntas: la de la tabla de REP: Donchian oro e IBS-NQ, Pregunta 1 NO_CONCLUYENTE y Pregunta 2 ACIERTO → `decidir` → `FORWARD_REGLA`; TT-NQ, LADO → `FORWARD_LO_MAS_SIMPLE`; IBS10-ES, IBS-ES y TT-YM, EXPOSICION → sin replicar.

Frecuencia: Donchian oro 2.65 ops/mes, +0.386 R/mes (+0.146 R/op), t mensual 1.43, 57 % de meses positivos, 40 meses; IBS-NQ 1.52 ops/mes, +0.277 R/mes, t 1.36; TT-NQ 2.24 ops/mes, +0.258 R/mes, t 1.28; IBS-ES 2.88 ops/mes, +0.143 R/mes, t 0.55; IBS10-ES 1.55 ops/mes, +0.174 R/mes, t 0.71; TT-YM 1.38 ops/mes, +0.068 R/mes, t 0.34 (REP, 42 meses salvo Donchian).
