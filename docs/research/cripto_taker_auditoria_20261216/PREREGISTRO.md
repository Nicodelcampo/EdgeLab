# Pre-registro: cripto_taker_auditoria_20261216 (`CRIPTO_TAKER_AUDITORIA_20261216`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-16
Pedido: Nico, 2026-12-16 — auditar `XS_TAKER_FLOW_7D_DB`: concentración en episodios, funding real, higiene del universo y peso.
Etapa del embudo: EF3 (costos y universo reales sobre una regla congelada; `DESC` y `REP` de A5). El `HOLDOUT` de esta familia ya tuvo su única apertura y no se vuelve a leer; `TERMINAL >= 2026-10-01` sellado.
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5, §3 costos, §4 y #11 lectura en dos preguntas).
Antecedentes: `F-CRIPTO-TAKER-FLOW-7D-DB-PISTA`, `-REP`, `-HOLDOUT`, `F-CRIPTO-TAKER-FLOW-PESO-0`, `docs/research/auditoria_sesgos_20261214/AUDITORIA_SESGOS.md`.
Cambio respecto a falla previa: la señal no cambia; cambian el universo y los costos. Nadie midió el funding, la deriva ni las acciones tokenizadas.
Potencia previa: 52 meses DESC+REP. Con Sharpe 1,0 t ~2,1; con 0,5 t ~1,0 (poca). Un resultado débil no prueba ausencia.

## Regla congelada
`evaluar_bloque_factor(..., 'XS_TAKER_FLOW_7D_DB')` sin tocar: top-30 por volumen, 6 largos y 6 cortos, banda 12. `DESC` y `REP` se calculan juntos, con reinicio en cada salto de fechas.

## Pruebas
1. `TAKER_LIMPIO`: sin acciones ni metales tokenizados (`TRADFI_EXCLUDE` más `SNDKUSDT` y `SKHYNIXUSDT`, elegidos por qué son y no por su resultado); funding diario real; 10 pb por unidad de rotación; y el costo de volver cada día a pesos iguales (deriva), que el motor original no cobra.
2. `TAKER_LIMPIO_BYBIT`: lo mismo, sólo monedas con >= 180 días en Bybit y mediana de volumen de 30 días >= USD 50 M al cierre anterior, desde 2022-01 (filtro de `cripto_prop_hyro_20261215`).

Placebo: puntajes al azar con la misma banda, universo, funding y 10 pb de rotación (B = 400).

## Diagnósticos (no cuentan pruebas, no deciden solos)
- Escalera desde el original: universo, funding, deriva. Por bloque y por año. También a 0 y 40 pb.
- Retornos diarios por moneda recortados a ±20 %; moneda que más aporta; pata larga y corta.
- Sin los 3 mejores meses, contra lo que daría al azar una serie normal con la misma media y desvío (quitar sólo los mejores siempre baja la media).
- Con un día de atraso en la señal.
- Cuánto cambia `CRIPTO_COMBO` (DESC+REP) al sacar las dos acciones tokenizadas.

## Decisión
- Con peso posible (satélite, lo decide Nico) sólo si la prueba 1 y la 2 tienen p de bootstrap mensual <= 0,05 con BH q = 0,10, placebo <= 0,05, media positiva en DESC y en REP, y media positiva con retornos recortados.
- Si falla cualquiera, sigue en peso 0. Pasar no es evidencia nueva: DESC y REP ya se usaron para elegirla.

Justificación económica: el exceso de compra agresiva acumulada en 7 días marcaría demanda persistente. El costo de estar del lado de esa demanda es justamente el funding.
Cómo podría refutarse: si el funding o la deriva se comen la ventaja, o si viene de pocos días extremos o de activos que no son cripto.
Población: días con >= 12 monedas elegibles. Alternativas no elegidas: otros k, bandas o ventanas.
Límite conocido: precios y funding de Binance, no de Lighter ni Bybit; el universo son 221 pares ya seleccionados; volumen actual como sustituto de liquidez.

K68: no aplica — sin futuros de CME.
Diagnóstico de mecanismo: no aplica — regla congelada, sin grilla.
Pregunta 1: media mensual neta de cada prueba contra cero, con BH sobre 2.
Pregunta 2: contra el placebo con la misma rotación y contra el motor original en los mismos días.
Frecuencia: rebalanceo diario; se reporta rotación diaria y meses positivos.
