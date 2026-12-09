# DONCH-TRANSFER: el Donchian de AlgoTradingHub (vivo en oro) en todos los futuros con M1 y en BTC/ETH (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO. Se commitea antes de correr sobre datos de mercado.
- **Autor:** Claude, a pedido de Nico: «viendo el rendimiento de donchian definí dónde más en edgelab podríamos beneficiarnos de ella,
  sea donde sea» y «capaz que en cripto, que es uno de los lugares donde vale la pena profundizar».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `DONCH_TRANSFER` (linaje: F-ATH-DONCHIAN-ORO-ACIERTO, familia ATH_PLANTILLAS; no se transporta su resultado: cada
  instrumento se mide solo). **Etapa:** EF2 en DESC, EF3 en REP (una vez, sólo nominadas). **Herramienta:** `tools/ath_donch_transfer.py`
  (reusa el motor de `tools/ath_lote2.py`, commit `d35768780`).

Antecedentes: «donchian tendencia ruptura canal turtles cripto BTC ETH» — F-TURTLES-ORO-MESETA-C (Turtles 55/20 en oro vivo; plata no
acompaña) y F-SQX-CATALOGO-NO (Turtles fuera del oro ≈ 0 o negativo en CL, 6E, 6J, ZB); F-CRIPTO-TENDENCIA-DECORRELACIONADA-C (Donchian
1D en perpetuos: REP negativa; la réplica positiva venía de elegir las monedas de hoy = supervivencia); F-CRIPTO-PIT-V3-HOLDOUT-A5-B (HOLDOUT
A5 cripto ya abierto para otra familia: no se usa acá). Código: tools/ath_lote2.py, edgelab/metasimu/roll_nt8.py (FACTORES.jsonl, 2026-12-09)

Cambio respecto a falla previa:
- **Turtles fuera del oro ≈ 0:** esta regla no es Turtles (canal de 175 H1 con disparo M1, stop 0,5 %, objetivo 1 %, trailing): lo que el
  lote 2 mostró es que en oro le gana a los dos placebos (acierto). Se espera menos en el resto; se mide igual, sin rescatar Turtles.
- **Distancias en % calibradas al oro:** 0,5 % es mucho en ZN y poco en NG. Se mide la regla literal (L) y una versión escalada por
  volatilidad (V, abajo), las dos declaradas antes.
- **Supervivencia en cripto:** sólo BTC y ETH (top-2 durante todo el período: no se eligen por su rendimiento posterior). Las otras 13
  monedas del set de 15 min NO se miden (sesgo de supervivencia declarado en el antecedente).

Potencia previa: GC dio ≈ 2,6 ops/mes y sd ≈ 0,9 R. Futuros con 20 años de DESC → ≈ 300–400 ops → MDE ≈ 0,12 R. Cripto: datos de 15 min
2024-01 → 2025-11 (≈ 14 meses DESC): ≈ 40–80 ops → MDE ≈ 0,3 R → SIN_POTENCIA probable, se declara antes; el resultado de cripto es
exploratorio y define si vale descargar M1 de Binance 2017–2026 (pedido aparte a Nico).
Diagnóstico de mecanismo: no aplica — regla fija; el mecanismo se lee con los dos placebos (momento y dirección) y por período.
Frecuencia: la fija el canal (≈ 2–4 por mes por instrumento); la canasta de instrumentos es la vía de frecuencia (F-FRECUENCIA-MINIMA-B).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: 31 pruebas fijas (abajo), BH q 0,10 sobre las 31; nunca por P&L máximo aislado.
- K60: partición A5; HOLDOUT A5, EMBARGO y TERMINAL no se leen (máscara antes de simular; salida forzada al último cierre permitido).
- K33: CL, EMD, HG, NG, SI, ZB y ZN tienen spread ESTIMADO en `config/costos`; se usan dentro de `costos.estimados_permitidos` citando
  este pre-registro, y su resultado no se promueve sin medir el spread.
K68: intrasesión|excluye — no se usa código de Carril 2; el roll de futuros se ajusta con edgelab.metasimu.roll_nt8 (razón); cripto es perpetuo/spot sin roll.
Pregunta 1: ¿gana? serie mensual de R neto en meses REP de A5 (no usados para elegir), sólo para las nominadas en DESC por BH q 0,10 sobre las 31; `lectura_dos_preguntas.pregunta_gana` con BH sobre las nominadas.
Pregunta 2: ¿de dónde? placebo de momento (misma hora, día al azar del mismo año, mismo lado, misma geometría en %) y de dirección (mismo momento, lado al azar), 300 réplicas cada uno; `pregunta_fuente`.

## Espacio de eventos y elección
Población = rupturas del canal de 175 velas H1 (desplazado 2) con el lado bloqueado hasta cruzar el medio (la regla). Alternativas no
medidas acá: otros largos de canal, otras temporalidades, salida sin objetivo. Refutación de la población: placebos iguales.

## Las 31 pruebas
- **L (literal, 13):** stop 0,5 %, objetivo 1 %, trailing a 0,1 % desde +0,5 % en 6B, 6E, CL, EMD, ES, HG, NG, NQ, RTY, SI, YM, ZB, ZN
  (GC ya medida en el lote 2).
- **V (escalada por volatilidad, 14 con GC):** stop = k × ATR20%(t) (rango verdadero medio de 20 sesiones previas en % del cierre),
  con k fijado para que en GC equivalga a 0,5 % en la mediana de sus sesiones DESC (`k = 0,005 / mediana(ATR20%_GC, DESC)`, cantidad
  target-free); objetivo 2 × stop; trailing a 0,2 × stop desde +1 × stop.
- **Cripto (4):** BTCUSDT y ETHUSDT, L y V, con velas de 15 min de Binance (`data/crypto_binance_15m_calib`, 2024-01 → 2025-11): el disparo
  es al cierre de 15 min (no M1) y stop/objetivo se resuelven en velas de 15 min (si una vela toca ambos, cuenta el stop). Costo 20 pb
  ida y vuelta base, 30 pb adverso; funding omitido (tenencias de horas; declarado). Partición A5 por fecha UTC.

## Decisión
DESC: BH q 0,10 sobre 31 → REP una vez. Desenlaces REFUTADA / SIN_POTENCIA / NOMINADA y lectura LECTURA-A1. Descriptivo (no cuenta):
correlación mensual de Donchian-GC con la canasta IBS y con IBS-NQ en DESC, para la cartera.

## Cómo podría refutarse / justificación económica
Continuación tras romper un rango de ~1 mes de trading (flujo de seguidores de tendencia y stops agrupados fuera del canal); el trailing
captura la extensión. Refuta si el placebo de momento (mismo lado y geometría en otro momento) rinde igual, o si sólo vive en el oro.

## Registro
`tools/registro_global.py preregistrado DONCH_TRANSFER_20261209 DONCH_TRANSFER 31 <este archivo>`.
