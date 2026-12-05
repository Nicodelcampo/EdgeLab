# EOD_MOM_M1: momentum de la última media hora re-medido en M1 largo, como bloque del builder (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO CONGELADO (2026-12-05) — se escribe antes de correr. Etapas:
- EF2: exploración en DESC de A5, 12 pruebas, BH q 0,10.
- EF4: confirmación única en REP de las nominadas.

El HOLDOUT A5 de la familia queda sellado. Familia nueva `EOD_MOM_M1` (padres: `EOD_MOM_ES`, `EOD_MOM_NQ`, `EOD_MOM_YM`). North Star sha256
`16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Pedido de Nico (2026-12-05): «Revisá bien, porque capaz no se evaluaron igual que ahora y vale la pena igual. De manera que podamos
transferir sus mecanismos rentables al builder».

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — leí la cadena estándar, K27 (potencia), K28 (simulador calibrado), K34 (costos
canónicos), K58 (M1 sellado en la apertura de la vela), K40 (motor corregido) y la guía de grilla masiva (pocas reglas, sin perillas).

Antecedentes: `tools/antecedentes.py "flujo al cierre MOC …"`, con estos hallazgos:
- **EOD-ES/NQ/YM-R (31-oct, `edgelab/research/eod_momentum.py`):** SIN_CANDIDATAS / SIN_POTENCIA.
  - DESC de 8 meses (2025-08 → 2026-03), unas 160 sesiones por índice.
  - 243 celdas.
  - Stops de 1, 2 y 5 rangos de la media hora 15:00–15:30.
- **GEX (18-nov):** el momentum del cierre de 15:30 a 16:00 con gamma baja dio +0,027 ATR bruto, ≈ 0 neto. Unidad ATR y salida 16:00,
  sólo en el tercil de gamma baja.
- **F-GEX-DIA-TENDENCIA:** NO_REPETIR como filtro de T/Franklin/SOM. No toca esta regla.

Cambio respecto a falla previa:
- **N:** 18 años de M1 (A5 2008–2025) en lugar de 8 meses. Son unas 2.500 sesiones de DESC por índice, 15 veces más.
- **Unidad:** R = neto / (0,5 × ATR14 diario previo), la misma del builder intradía. La medición vieja dividía por el rango de 30
  minutos: la unidad era chica y la fricción quedaba inflada en R.
- **Celdas:** 3 reglas fijas por índice en lugar de 243. Sin magnitud, sin régimen y sin eficiencia como perillas.
- **Motor:** `motor_intradia._simular`, calibrado (K28) contra la Fase 2.
- **Comparador de exposición:** el mismo lado todos los días en la misma franja. Distingue mecanismo de deriva.

## Reglas (bloque del builder; `tools/eod_momentum_m1.py`)
- **Decisión:** al cierre de las 15:30 NY (vela que abre a las 15:25). Entrada a la apertura de las 15:30.
- **Salida:** stop 1 × (0,5 ATR14), o cierre de la vela que abre a las 15:55. Fricción canónica de `a5_campana._fric`.
- **R1:** dirección = signo de r1 (cierre 10:00 − cierre RTH del día previo, como en Gao y otros).
- **RP:** dirección = signo de rp (cierre 15:30 − cierre 15:00).
- **AMBAS:** opera sólo si r1 y rp coinciden, en esa dirección.
- **Índices:** NQ, ES, YM, RTY. Son 12 pruebas.

## Justificación económica
Los ETF apalancados diarios rebalancean en la dirección del día al cierre, los dealers cortos de gamma cubren a favor del movimiento y
los informados que llegan tarde operan en la penúltima media hora (Gao, Han, Li y Zhou 2018; Baltussen, Da, Lammers y Martens 2021).
Es la fuente A (continuación forzada), pero en otra franja que T y Franklin (apertura): diversifica en el tiempo aunque no en la fuente.
Por eso se reporta también su correlación diaria con T y Franklin.

## Cómo podría refutarse
- (a) Ninguna nominada por BH q 0,10 en DESC con exceso > 0.
- (b) Stouffer de las nominadas en REP con p > 0,05.
- (c) Exceso sobre la exposición ≤ 0 en REP: sería deriva de la franja.
- (d) R/op ≤ 0 en la mayoría de los años de REP.

## Prueba
- **DESC:** t de la media de R por operación de cada (índice, regla), unilateral. BH q 0,10 sobre 12.
  - Nominada = BH y n ≥ 30 y exceso > 0.
  - Las nominadas se congelan en `DESC.json` y se commitean antes de leer REP.
- **REP (una vez por familia):** Stouffer de las nominadas. CONFIRMA si p ≤ 0,05. Las pruebas con n < 30 no entran.
- Las 3 reglas de un índice están correlacionadas (AMBAS es un subconjunto). BH es válido bajo dependencia positiva.

Potencia previa: plan_potencia fijo, efecto supuesto +0,025 R/op (Gao: ≈ 2–3 pb diarios en el S&P sobre 0,5 ATR ≈ 50–60 pb, menos
fricción ≈ 0,01–0,02 R), sd supuesta 0,3 R (media hora contra 0,5 ATR). n DESC ≈ 2.500 por (índice, regla) → potencia 0,99 (hacen
falta 891). En REP (≈ 850 por prueba): 0,78 individual y > 0,95 combinada por Stouffer con ≥ 2 nominadas. Con un efecto de +0,015, la
potencia en DESC es 0,80. Los supuestos se declaran antes de ver retornos y se reportan junto a los observados.

Diagnóstico de mecanismo: sin grilla (3 reglas por índice, sin perillas). Se reportan:
- operaciones por regla y porcentaje de largos;
- exceso sobre la exposición;
- R por año (episodios) y años positivos;
- la parte de AMBAS dentro de R1 y RP.

Si alguna confirma, se agrega correlación diaria con T y Franklin.

## Si confirma
Entra como bloque `EOD_R1|EOD_RP|EOD_AMBAS` al catálogo del builder intradía (`config/mini_builder/catalogo_intradia.json`), con su
placebo de franja ya pasado, y con fuente «A-cierre» al MetaSimu. El HOLDOUT A5 queda para la canasta, una apertura por familia.
