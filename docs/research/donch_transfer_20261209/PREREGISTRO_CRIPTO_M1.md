# DONCH-CRIPTO-M1: el Donchian en BTC y ETH con M1 2020-01 → 2026-09 (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO. Se commitea antes de correr sobre datos de mercado.
- **Autor:** Claude, a pedido de Nico: «Si dale… tenemos cartera cripto que es de las más prometedoras… sino, descargalos».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `DONCH_TRANSFER` (se suma a sus 31 pruebas). **Etapa:** EF2 DESC, EF3 REP una vez. **Datos:** perpetuos USDT-M de
  Binance, M1 del archivo público (`tools/binance_m1.py`, `data/crypto_binance_um_1m/cobertura.json`: 2020-01-01 → 2026-09-30 21:59 UTC,
  0 huecos). **Herramienta:** `tools/ath_donch_transfer.py` (modo M1).

Antecedentes: «donchian cripto BTC ETH tendencia» — `DONCH_TRANSFER` (este mismo día): ETH-V nominada en DESC con 15 min 2024–2025 y sin
potencia en REP (17 operaciones); F-CRIPTO-TENDENCIA-DECORRELACIONADA-C (Donchian 1D en perpetuos, REP negativa por supervivencia);
F-CRIPTO-COMBO-AL-LIBRO (cartera cripto 1D + 4H confirmada). Código: tools/ath_lote2.py, tools/ath_donch_transfer.py (FACTORES.jsonl, 2026-12-09)

Cambio respecto a falla previa:
- **Falta de potencia en cripto:** se pasa de 23 meses en 15 min a 81 meses en M1 (disparo M1, como la plantilla).
- **Meses ya vistos:** los meses de 2024-01 → 2025-11 ya se leyeron en 15 min (DESC y REP de ETH-V). La lectura primaria es sobre los
  meses **nunca vistos** (2020-01 → 2023-12 y 2025-12 → 2026-09, DESC); el período completo se publica aparte y no decide.
- **Supervivencia:** sólo BTC y ETH (no se eligen por rendimiento).

Potencia previa: ≈ 2,5 ops/mes por moneda y versión (15 min: 46 en 14 meses DESC) → ≈ 130 por prueba en los meses DESC nunca vistos
(≈ 50) con sd ≈ 1 R → MDE ≈ 0,2 R. Con < 30 operaciones en REP: SIN_POTENCIA.
Diagnóstico de mecanismo: no aplica — regla fija; placebos de momento y dirección.
Frecuencia: ≈ 2,5 por mes por prueba; la suma BTC+ETH ≈ 5 por mes.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: 4 pruebas (BTC-L, BTC-V, ETH-L, ETH-V), BH q 0,10 sobre las 35 de la familia (31 + 4).
- K60: partición A5 por fecha UTC; HOLDOUT A5 (cripto ya abierto por otra familia, no se usa acá), EMBARGO y TERMINAL no se leen.
K68: intrasesión|excluye — perpetuo sin roll; no se usa código de Carril 2.
Pregunta 1: ¿gana? serie mensual de R neto en meses REP de A5 nunca vistos, sólo para nominadas; `lectura_dos_preguntas.pregunta_gana` con BH sobre las nominadas.
Pregunta 2: ¿de dónde? placebo de momento y de dirección (300 réplicas cada uno); `pregunta_fuente`.

## Reglas y costos
Las de `PREREGISTRO.md` (L: stop 0,5 %, objetivo 1 %, trailing 0,1 % desde +0,5 %; V: k = 0,352 × ATR20% diario UTC). Costo 20 pb ida y
vuelta base, 30 pb adverso; funding omitido (declarado; tenencias de horas a pocos días).

## Decisión, justificación económica y cómo podría refutarse
DESC (meses nunca vistos): BH → REP (meses nunca vistos) una vez. Refuta: placebos iguales o R neto ≤ 0. Justificación: continuación
tras romper el rango de ~1 semana (175 H1 en un mercado 24/7) por flujo de tendencia y liquidaciones en cascada.

## Registro
`tools/registro_global.py preregistrado DONCH_CRIPTO_M1_20261209 DONCH_TRANSFER 4 <este archivo>`.

## Justificación económica
Ruptura del rango de ~1 semana en un mercado 24/7 con apalancamiento: liquidaciones en cascada y flujo de seguidores de tendencia
extienden el movimiento; el trailing lo captura.

## Cómo podría refutarse
Si el placebo de momento (mismo lado y geometría en otro momento) rinde igual, o el R neto de los meses nunca vistos es ≤ 0.
