# Pre-registro: cripto_prop_hyro_20261215 (`CRIPTO_PROP_HYRO_20261215`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-15
Pedido: Nico, 2026-12-15 — «Si, arrancá con el 1 Y LUEGO LO SIGUIENTE»: CRIPTO_COMBO con el universo, los costos y las reglas de HyroTrader.
Etapa del embudo: EF3 (ejecución nueva de una regla congelada). HOLDOUT A5 (ya abierto para la familia) no se usa; `TERMINAL >= 2026-10-01` no se lee.
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5, §3 costos, §4 y #11 lectura en dos preguntas).
Antecedentes: `F-CRIPTO-COMBO-AL-LIBRO` (HOLDOUT A5 Sharpe 1,47; 1,00 con 40 pb), `docs/research/PROPS_ALTERNATIVAS_20261215.md` (NO MEDIDO: universo, costos y límites de una prop cripto). CRIPTO_INTRADIA y CRIPTO_INTERDIA (PR 229 y 231) son otras señales y no pasaron.
Cambio respecto a falla previa: no hubo falla; cambia dónde y con qué límites se opera.
Potencia previa: ~40 meses DESC+REP desde 2022. Con Sharpe 1,3 t ~2,4; con Sharpe 0,8 t ~1,5 (poca).

## Reglas de la firma (hyrotrader.com, leídas el 2026-12-15)
- Límites fijos, no móviles, sobre la equity con posiciones abiertas; el día empieza 00:00 UTC. Dos pasos: 5 % diario, 10 % total, objetivo 10 % y 5 %. Un paso: 4 %, 8 %, 10 %. Core: 3 %, 5 %, 10 %.
- En la evaluación un día cuenta como mucho 40 % del objetivo. Bots propios por API permitidos, en demo de Bybit o BloFin.
- Monedas chicas (< 100 M de capitalización, volumen diario de 0,5 a 5 M, o recién listadas): hasta 5 % del saldo en total.
- Retiro: 80 %, sin posiciones abiertas, hasta 5 % del saldo por pedido; lo que pase de 5 % se pierde y la cuenta vuelve al saldo inicial. El depósito se devuelve con el primer retiro (Core no).
- Precio por USD 100.000: 579, 749 y 349.

## Prueba
1. `COMBO_BYBIT_NETO` (DESC+REP, 2022-01 a 2026-09): `50 % 1D V2_ENS_FAMILIA_NET + 50 % 4H H4_ENS_SQUEEZE_CTRL`, pesos congelados, sin tocar señales. Universo = el original, sólo monedas con ≥ 180 días listadas en Bybit, no deslistadas (2 días antes salen) y con mediana de volumen diario de 30 días ≥ USD 50 M. Costo: taker de Bybit 5,5 pb + spread e impacto del simulador para USD 50.000 de nocional. Media mensual contra cero, una cola.

## Simulación de cuenta (diagnóstico, no cuenta pruebas)
- Cuenta de USD 100.000, de a una; si se rompe se compra otra. 24 meses, bloques de 10 días, 6.000 caminos. Tres planes × seis volatilidades anuales (6, 8, 10, 12, 15, 20 %).
- Media: contraída a la mitad (principal), cero (control) y la medida. Mínimo del día: a cierres de 4 h y, pesimista, todas las monedas en su peor extremo a la vez.
- Se cobra al llegar a +5 %. Al pasar de fase y al cobrar se paga cerrar y reabrir (20 pb del nocional).

## Decisión
- Señal apta: p ≤ 0,05, Sharpe ≥ 1,0 y neto positivo con el perfil de 40 pb.
- Plan elegido: el de mayor neto a 12 meses con media contraída y mínimo pesimista. Cuenta apta: P(primer retiro en 12 meses) ≥ 0,5 y neto mayor que cero y que el mismo plan con media cero.
- APTA si pasan las dos. Si no, se publica igual y no se cambian umbrales.

Justificación económica: el combo compra monedas con avance eficiente y mayor actividad y vende las opuestas; cobra flujo lento de inversores minoristas. Una prop de límites fijos y sin cierre diario permite tenerlo varios días.
Cómo podría refutarse: si la ventaja venía de monedas recién listadas o ilíquidas que la firma no deja operar, o si los límites rompen la cuenta antes de cobrar.
Población: días con al menos 10 monedas elegibles desde 2022 (antes Bybit no llega a 10). Alternativas no elegidas: permitir monedas chicas hasta el 5 %, 60 o 90 días de listado, BloFin, órdenes límite.
Límite conocido: no hay capitalización histórica; volumen y antigüedad son un sustituto. Precios y volumen son de Binance, no de Bybit. La serie original de estos días ya se vio.

K68: no aplica — sin futuros de CME.
Diagnóstico de mecanismo: no aplica — regla congelada, sin grilla.
Pregunta 1: media mensual neta contra cero.
Pregunta 2: contra el combo original en los mismos días (cuánto se pierde por el universo y el costo) y, en la cuenta, contra media cero.
Frecuencia: rebalanceo diario y cada 4 h; se reporta rotación mensual y días hasta el primer retiro.
