# Binarias desde 5 segundos en Forex/oro al contado (5 decimales) y ejecución al segundo (2026-12-30)

Estado: EXPLORACION

Escrito y subido **antes de medir**. Sólo `DESC` de A5 (`< 2026-10-01`, frontera `2026-09-30T22:00:00Z`). Cero `REP` y cero `HOLDOUT`.

Cambio respecto a falla previa: `F-BINARIAS-JUSTO-EL-PEAJE` midió 5 segundos únicamente en **futuros CME (`6E, 6B, 6J`)**, donde el paso discreto (`0,5–1 pip`) generó `57–77 %` de empates, y en velas M1 (sin `bid_vol/ask_vol` ni velocidad de ticks al segundo). Esta corrida usa **ticks spot de Dukascopy** ya subidos a Kaggle (`EURUSD 2023–2026-09`, `GBPUSD 2023–2026-09`, `USDJPY 2016–2026-09`, `XAUUSD 2022-07–2026-09`), con 5 decimales en EUR/GBP y 3 en JPY/oro, y además cubre el paso 2 del traspaso (`TRASPASO_ANTIGRAVITY_2026-12-30.md`): (a) spread y liquidez por símbolo y hora NY, (b) `YEN_PAGO` y reapertura del oro al segundo con demora real, y (c) binarias desde 5 segundos.

## Regla de cuenta y guardas anti-engaño
- **Pago `90 %`:** equilibrio exacto `1 / 1,9 = 52,6316 %`. No hay comisión ni slippage lineal, pero acertando `50 %` se pierde `5 %` por operación.
- **K85:** se acumula **por operación** con error estándar agrupado por sesión (nunca promedio por día cuando hay varias entradas).
- **Enfriamiento sin solape:** mínimo `h` segundos entre entradas consecutivas de la misma señal y par.
- **Doble regla de empate:** `EV_refund` (empate devuelve) y `EV_lose_tie` (empate pierde, estándar de Deriv Rise/Fall).
- **Demora real:** `0 s` (sólo diagnóstico), `1 s` (base de decisión), `2 s` (adversa).
- **Penalización de llenado:** entrada corrida `0,25 × spread` en contra (`ev_pen025_refund`).
- **Horario limpio:** excluye `16:00–19:00 NY` (rollover donde el spread abre y falsea la vuelta).

## Paso 2a y 2b (ejecución y costos, traspaso de Claude)
- **2a — Perfil horario real:** spread medio en pips y en puntos básicos (pb), y ticks por minuto, por hora NY (`00..23`) para `EURUSD, GBPUSD, USDJPY, XAUUSD`.
- **2b — `YEN_PAGO` al segundo (`USDJPY`, `2016–2026-09`):** corto a las `00:55:00 UTC` (`09:55 JST`), días Gotobi vs no Gotobi, demoras `0, 1, 5, 60 s`, horizontes `5..900 s`, `3600 s` y tenencia hasta `07:00 UTC` (`~02:00 NY`), bruto y neto de spread real en pb.
- **2b — Oro reapertura al segundo (`XAUUSD`, `2022-07–2026-09`):** desde `18:05 NY` (hasta `20:00 NY`), primer desvío `>= 0,2 %` o `>= 0,3 %` respecto a `18:05 NY` → fade, demoras `0, 1, 5, 60 s`, retorno bruto y neto en pb a `60, 300, 900, 3600 s` y acierto binario.

## Paso 2c — Las 8 familias micro para binarias (`5 s .. 300 s`)
1. `M1_REV_5DEC` — control de reversión tras desvío `> 2,5 ×` media causal 1 h (`5, 30, 300 s`) para medir tasa real de empates en 5 decimales frente a CME (`57–77 %`). Motivo: sobre-reacción de liquidez.
2. `M2_QUOTE_IMB` — desequilibrio persistente de puntas L1 (`|imb5| > 0,65`, a favor y en contra). Motivo: desbalance de profundidad cotizada de Dukascopy.
3. `M3_SPREAD_SHOCK` — spread `> 2,5 ×` media 1 h que vuelve a `< 1,5 ×` en `15 s` con salto `> 2 ×` → fade. Motivo: normalización tras retiro temporal de liquidez.
4. `M4_TICK_BURST` — ráfaga `> 4 ×` ticks/5 s + salto `> 2 ×` (`fade` y `follow`). Motivo: barrido de órdenes / agotamiento.
5. `M5_LEAD_LAG` — `EURUSD` se mueve `> 2,5 ×` (`3, 5, 10 s`) mientras `GBPUSD` o `USDJPY` `< 0,5 ×` → el rezagado alcanza (`2023–2026-09`). Motivo: propagación de flujo USD.
6. `M6_ROUND_NUM` — rechazo en figura `.0000/.0050` (`.00/.50` JPY, `10 USD` oro) a `<= 2 pips` tras corrida `300 s > 3 ×`. Motivo: barreras de liquidez y vencimientos.
7. `M7_FIX_SECONDS` — fijaciones institucionales al segundo exacto (DST-exacto): Tokio `00:55 UTC`, Londres `16:00 UK`, corte opciones NY `10:00 NY`, BCE `14:15 CET`, choque macro `08:30:05 NY`. Motivo: órdenes obligadas con hora conocida.
8. `M8_CONFLUENCE` — 3 condiciones limpias (salto `30 s > 2,5 ×` + ráfaga `> 2,5 ×` + punta L1 opuesta `> 0,35`). Motivo: agotamiento confirmado por profundidad.

## Qué la descarta
En `lat = 1 s`: `EV_refund <= 0`, o `t_refund < 2,5`, o signo negativo en alguna mitad interna (meses pares/impares, años tempranos/tardíos), o colapso bajo penalización `0,25 × spread`. Si ninguna celda sobrevive de forma estable en más de un activo, **se cierra la búsqueda de binarias micro sin bajar más pares para ese fin**.
