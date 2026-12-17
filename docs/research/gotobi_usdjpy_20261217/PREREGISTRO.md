# Pre-registro: Gotobi en USDJPY con bid/ask real (`GOTOBI_USDJPY_20261217`, 3 pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y, sólo si pasa, `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` no se leen).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `F15__USDJPY__e0300` de la fábrica SQX (DESC 2003–2026, 468 operaciones, t +2,73 con el costo del futuro 6J y precio 115; +1,95 con precio 135; REP nunca leída) y `F15__USDJPY__e0700` (t +1,35). `F-FX-MACRO-FIX-20Y`: el reloj horario diario de FX (Breedon-Ranaldo) pierde neto. `F-FX-STOP-USDJPY-DESC`: rupturas, otro mecanismo.
Cambio respecto a falla previa: no es el reloj diario sino los días de pago; el costo se mide con el bid/ask real de cada minuto en vez de usar el del 6J; y se agrega una versión que entra después de la reapertura de las 18:00 NY, única operable en cuentas que exigen cerrar el día.
Potencia previa: efecto esperado 0,126 desvíos por operación (antecedente, ya neto de un costo mayor). Unas 250 operaciones en los 74 meses DESC desde 2016: t esperado cercano a 2. En los 22 meses REP, unas 75: t cercano a 1,1. La REP sola no confirma; sirve para refutar el signo.

## Datos
USDJPY M1 bid y ask de Dukascopy, 2016-01 → 2026-09 (`E:/dukascopy_parquet_dev`), sin velas de volumen cero. Se descartan al cargar todas las filas que no sean DESC ni REP. Una operación cuenta sólo si el día de NY de la entrada y el día de Tokio de la salida son del mismo bloque.

## Reglas (horas exactas con husos horarios, sin perillas)
Día de pago = día 5, 10, 15, 20 o 25 de Tokio que cae de lunes a viernes. Compra al ask de la primera vela desde la hora de entrada (hasta 10 minutos después), vende al bid de la primera vela desde las 09:55 de Tokio (hasta 10 minutos después). Stop a 0,5·ATR20 tocado con el bid, con hueco. ATR20 = media del rango de las 20 sesiones previas disponibles (17:00 a 17:00 NY), terminadas antes de entrar. 1 R = distancia al stop.
1. `G1_CONGELADA`: entrada 03:00 de Tokio. No opera lunes, porque el mercado está cerrado a esa hora.
2. `G2_INTRADIA`: entrada 18:05 de NY de la víspera (07:05 u 08:05 de Tokio), lunes incluidos. Entra y sale en la misma sesión CME.
3. `G3_FECHAS_NUEVAS`: regla de G1 sólo en las fechas que la fábrica omitió: el viernes previo cuando el día 5–25 cae en fin de semana, y el último día hábil (lunes a viernes) del mes. Sin superponer con G1.

Los feriados japoneses no se quitan (declarado: agregan ruido).

## Costos
Spread real de cada entrada y salida + 1,2 pip de comisión y deslizamiento ida y vuelta (base) o 1,95 (adverso), los mismos de `usdjpy_ruptura3h_20261211`. Son estimados para FTMO, no canónicos (K33: el spread sí está medido). G1 y G3 cruzan las 17:00 NY: el swap no está medido, no se suma y se declara.

## Decisión
- DESC: se nominan las reglas con neto mensual positivo, BH q 0,10 sobre 3, bruto ≥ 2 × costo y neto adverso > 0. Placebo de fecha: la misma regla en días hábiles que no son de pago, 400 sorteos de igual cantidad; p ≤ 0,10.
- REP: se lee una sola vez y sólo para las nominadas. `REPLICA` si el neto es positivo y p ≤ 0,10; `SIN_POTENCIA` si es positivo con p mayor; `NO_REPLICA` si es ≤ 0.
- Cuenta (diagnóstico, sólo si hay nominadas): correlación diaria con el IBS por sesión y `cuenta` FTMO con el IBS solo y con el IBS + Gotobi a igual riesgo.
- La historia 2003–2015 (sólo bid, en Kaggle) no se lee acá: queda reservada, declarada ya vista en DESC por la fábrica y sin leer en REP.

## Justificación económica y cómo podría refutarse
- **Justificación económica:** los importadores japoneses pagan facturas en los días 5 y 10 y compran dólares al precio del fixing de las 09:55; los bancos se cubren antes y empujan el dólar. Es un flujo forzado, no informado, ajeno a los índices.
- **Cómo podría refutarse:** si el neto es ≤ 0 con bid/ask real, o si los días sin pago rinden lo mismo (sería deriva del dólar o reloj diario, no flujo de pagos).

K68: no aplica — spot, sin contratos ni empalmes.
Diagnóstico de mecanismo: no aplica — reglas fijas sin grilla; se informa neto por año y por hora de entrada.
Pregunta 1: media mensual neta contra cero en DESC, BH (q = 0,10) sobre 3 pruebas; REP aparte.
Pregunta 2: exceso sobre el placebo de fecha (400 sorteos en días sin pago).
Frecuencia: G1 unas 2,9 operaciones por mes; G2 unas 3,6; G3 unas 1,9 (conteo sin mirar resultados).
