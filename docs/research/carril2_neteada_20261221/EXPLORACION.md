# Idea 73: Carril 2 neteada por sesiones vs IBS10 por sesión solo (DESC)

Estado: EXPLORACION (`NO_REPETIR`; sólo DESC, sin abrir REP ni HOLDOUT).

Pregunta del crítico: **¿cuánto agrega netear las 16 series congeladas de `Carril2_Sell16` por sesiones CME (`18:05–16:35`) sobre `IBS10` por sesión solo?**

## Resultado principal

**No agrega nada; resta en toda la muestra y se vuelve negativa desde 2018.**

| Estrategia (sin stop) | Días/mes | Bruto op | Costo op | Neto op | R/mes | Sharpe | p | p placebo | 2018+ Sh | 2022+ Sh |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `IBS10_SOLO` | 2,22 | +0,175 | 0,037 | **+0,138** | **+0,175** | **0,82** | 0,002 | 0,010 | +0,32 | +0,16 |
| `CARRIL2_BIN_5M` | 16,07 | +0,048 | 0,045 | +0,003 | +0,023 | 0,05 | 0,444 | 0,274 | −0,27 | −0,56 |
| `CARRIL2_PROP_5M` | 16,07 | +0,048 | 0,045 | +0,003 | −0,056 | −0,06 | 0,594 | 0,304 | −0,37 | −0,74 |
| `CARRIL2_BIN_4IDX` | 13,82 | +0,061 | 0,045 | +0,017 | +0,135 | 0,25 | 0,190 | 0,244 | +0,04 | −0,33 |
| `CARRIL2_SIN_IBS` | 15,85 | +0,050 | 0,045 | +0,005 | +0,036 | 0,08 | 0,404 | 0,220 | −0,30 | −0,59 |
| `CONTROL_N_BIN_5M` | 16,85 | +0,035 | 0,047 | −0,011 | −0,109 | −0,22 | 0,781 | 0,810 | +0,09 | +0,01 |

Con `stop 1,5 ATR` el patrón es idéntico (`IBS10_SOLO` Sh 0,56 vs `CARRIL2_BIN_5M` Sh 0,06 y `2022+` Sh −0,60).

## Contraste pareado y solapamiento

- `CARRIL2_BIN_5M − IBS10_SOLO`: **−0,152 R/mes** (`t = −1,18`, `p = 0,881`, corr. mensual +0,235); desde 2018: −0,233 R/mes; desde 2022: −0,376 R/mes.
- `CARRIL2_BIN_5M − CONTROL_N_BIN_5M`: +0,132 R/mes (`t = +1,04`, `p = 0,146`), pero se invierte desde 2018 (−0,209 R/mes) y desde 2022 (−0,331 R/mes).
- **95,6% de los días de `IBS10` (306 de 320) ya estaban dentro de Carril 2.** En los 2.129 días de Carril 2 *sin* `IBS10` (4.721 ops), el neto es **−0,012 R/op**, **−0,076 R/mes** (`Sh −0,18`; `2018+` −0,30; `2022+` −0,34).

## Por qué falla

1. Reabrir y cerrar cada sesión `18:05–16:35` cobra `0,045 R` por operación contra un bruto medio de `+0,048 R` en las 16 series mezcladas.
2. Varias reglas swing (en particular `GC` y calendarios) aportan exposición de bajo bruto que desde 2018 ya no paga la fricción diaria.
3. No repetir la versión neteada por sesiones; en prop intradía, `IBS10` solo sigue siendo estrictamente superior a la canasta neteada.

Detalle numérico completo en [MEDIDAS.json](MEDIDAS.json) y [TABLA.md](TABLA.md).

Aporte al referente: descarta la idea 73 en DESC sin gastar REP; muestra que la ganancia de sesión proviene de `IBS10` y que reabrir `Carril2_Sell16` cada tarde destruye el edge por costo y dilución.
