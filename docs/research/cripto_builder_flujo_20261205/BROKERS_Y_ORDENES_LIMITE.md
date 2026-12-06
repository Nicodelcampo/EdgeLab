# Brokers, Exchanges y Ejecución con Órdenes Límite (`0%` Comisiones / Rebates vs Selección Adversa, 2026-12-05)

Estado: NOTA_TECNICA — Investigación de costos reales, APIs y microestructura de fills aplicada al frente cripto (`CRIPTO_BUILDER_FLUJO`, `OFI1`, `CM4`, `XSMOM`) y futuros CME. No modifica reglas de señal ni abre `HOLDOUT A5`.

---

## 1. ¿Se puede operar con `0%` comisiones o rebates usando órdenes límite?

Sí, **pero solo en ciertos venues de cripto perpetuos y bajo reglas muy específicas de API y cola**. En futuros CME para cuentas minoristas/semi-pro, **ningún broker traslada rebates maker** directamente al cliente.

### 1.1 Exchanges de Perpetuos Cripto (Comparativa 2026 — API y Maker/Taker)

| Exchange / Venue | Tipo | Maker Base (VIP 0 / API) | Taker Base | Cuándo llega a `0%` o Rebate | Trampa / Detalle Crítico para Bots API |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Lighter** | DEX ZK-Rollup | **`0,00%`** (Standard) / `0,004%` (Plus/Prem) | **`0,00%`** (Standard) / `0,028%` | **Por defecto (`0% / 0%`) en cuenta Standard** | Cuenta Standard tiene *speed bump* de **`~300 ms`** en takers/cancels (protección anti-HFT). Para rebalanceo diario `Stag5d` (`1,5x–3,7x/mes`) es inocuo; hay que auditar liquidez/pares altcoin frente a Binance. |
| **Binance USDS-M** | CEX | `0,020%` (`2,0 bps`) / **`0,015%` con BNB** (`-25%`) | `0,050%` (`5,0 bps`) / `0,0375%` BNB | VIP 8–9 / Programa MM | **`GTX` (`Post-Only`) funciona limpio por API** y el descuento BNB **sí aplica vía API**. Mayor profundidad en el universo PIT (`226` monedas) y pares USDC-M algo más baratos (`~1,8 / 4,5 bps`). |
| **Hyperliquid** | L1 Appchain DEX | `0,015%` (`1,5 bps`) | `0,045%` (`4,5 bps`) | Tier 4 (`$500M` 14d → `0%`); rebates **`-0,001%` a `-0,003%`** para MMs | API idéntica a UI (`Post-Only`), **cero gas** para poner/cancelar órdenes (`HyperCore L1`). Alternativa descentralizada de mayor liquidez en majors y mid-caps. |
| **dYdX** | Appchain DEX | `0,010%` (`1,0 bps`, `<$1M`) | `0,050%` (`5,0 bps`) | Tier 4 (`>=$25M` 30d → `0%`); rebates **`-0,07%` / `-0,11%`** en Tiers 6–7 (`$100M–$200M`) | Umbral más alcanzable (`$25M/30d`) para `0%` maker que los CEX grandes; menos pares altcoin PIT que Binance. |
| **OKX** | CEX | `0,020%` (`2,0 bps`) | `0,050%` (`5,0 bps`) | VIP 5+ / Programas MM | API limpia (`postOnly: true`), evaluación diaria de volumen 30d. |
| **Kraken Pro** | CEX | `0,020%–0,040%` | `0,050%–0,055%` | Tiers institucionales de alto volumen | Sin penalidad extra por API; menor catálogo de altcoins perpetuos que Binance/Bybit. |
| **Bybit** | CEX | `0,020%` (`2,0 bps`) | `0,055%` (`5,5 bps`) | VIP / Pro altos | **Trampa API:** el descuento del token `MNT` está **explícitamente excluido en órdenes por API**. |
| **Bitget** | CEX | `0,020%` (`2,0 bps`) | `0,060%` (`6,0 bps`) | VIP altos / MM | Descuento `BGB` en tarifas base; spread en altcoins secundarias más ancho que Binance. |
| **MEXC** | CEX | Web: `0,00%` / **API: `~0,04%`** | `0,01%–0,06%` | Solo UI Web/App y promos `"0-Fee Fest"` | **Trampa API:** las tarifas de futuros por API anulan la promoción web `0%` y cobran tabla API estándar (`~0,04% maker / 0,06% taker`). |
| **Paradex** | Appchain DEX | UI Retail: `0,00%` / **API: `~0,02%`** | UI `0%` / API según libro | Modelo "Robinhood" solo en frontend interactivo | La ejecución programática en libro API paga tarifa estándar de proveedor/API. |

### 1.2 Brokers de Futuros CME (`NQ, ES, YM, RTY, GC, 6E, 6J`)

- **Realidad de rebates CME:** aunque CME ofrece esquemas *maker/inverted* a miembros *clearing* y *prop desks* institucionales, **ninguno de los brokers retail/semi-pro (IBKR, AMP, Ironbeam, Tradovate/NinjaTrader) traslada rebates maker en efectivo al cliente**. Una orden límite pasiva y una orden a mercado pagan exactamente la misma comisión por contrato + fees CME/NFA.
- **Comparativa de menor costo total (comisión broker por lado + fees de bolsa/NFA aparte):**
  1. **Tradovate / NinjaTrader (Plan Lifetime `$1.499`):** **`$0,09`/lado** en micros (`MNQ/MES/MYM/MGC`) y **`$0,59`/lado** en E-minis (`$0,39 / $1,29` en plan gratuito). Es la estructura publicada más baja para volumen activo por API.
  2. **AMP Futures:** márgenes muy bajos y tarifas escalonadas personalizadas vía CQG/Rithmic para alto volumen.
  3. **Ironbeam:** tarifas competitivas y data **Level 1 / Level 2 incluida sin cargo mensual** en su plataforma nativa.
  4. **Interactive Brokers (IBKR):** `~$0,25–$0,85+`/lado según volumen; exige márgenes cercanos a *overnight exchange margin* y cobra feeds de mercado por separado (mejor para portafolios multi-activo grandes que para rotación intradía).

---

## 2. El costo oculto de las órdenes límite: Selección Adversa vs Fills Pasivos (Evidencia EdgeLab)

Bajar comisión explícita **no equivale a operar gratis**. EdgeLab ya midió empíricamente en código y tick-a-tick por qué las órdenes límite pasivas mal diseñadas destruyen expectativa:

1. **`F-SELECCION-ADVERSA-PASIVA` y `CM-FILLS-PASIVOS`** ([fill_pasivo.py](file:///E:/EdgeLab-fabrica/edgelab/research/fill_pasivo.py), [FACTORES.jsonl](file:///E:/EdgeLab-fabrica/docs/research/FACTORES.jsonl)):
   - Simular fills pasivos cuando el precio *"toca"* el límite sobrestima **`+0,64 ticks/op`** frente al llenado real que *"atraviesa"* la cola del libro.
   - Incluso en una **caminata aleatoria pura sin edge**, entrar con orden límite pasiva pierde **`-0,04 R` a `-0,085 R` brutos** (`≈ -0,07 R` para objetivo = stop = `X` con modelo *"atraviesa"*): te llenan siempre que el flujo agresor te pasa por encima y se te escapan los giros favorables antes de darte el fill.
2. **`F-ENTRADA-RETROCESO-SELECCION-ADVERSA`** ([FACTORES.jsonl](file:///E:/EdgeLab-fabrica/docs/research/FACTORES.jsonl)):
   - Esperar retroceso con orden límite en rupturas (`NQ`/`ES`, `30 min`) empeoró el rendimiento mensual en **`-0,6` a `-2,3 R`** respecto a entrar a mercado en la señal: llenó las operaciones perdedoras y dejó afuera a las ganadoras.

### Cuándo SÍ conviene usar órdenes límite (`Post-Only`) y cuándo NO

| Tipo de Estrategia | Uso de Orden Límite Pasiva | Motivo Microestructural |
| :--- | :---: | :--- |
| **Entradas intrabarra de momentum / fade en nivel fijo** (`NQ/ES`, stops ajustados) | **NO recomendado** (usar orden `MARKET`/`STOP` y modelar `atraviesa`) | Selección adversa de `~0,07 R` + pérdida selectiva de las mejores operaciones. |
| **Rebalanceo diario/escalonado de portafolios cross-sectional en cripto (`Stag5d / Stag10d`)** | **SÍ recomendado (`Post-Only Pegged + Fallback TWAP`)** | No hay urgencia al tick: el alfa viene de mantener ponderación neutral durante `5–10 días`, con rotación baja (`1,2x–3,7x/mes`). |

**Protocolo de ejecución recomendado para reducir fricción sin quedar colgado en selección adversa:**
1. En cada rebalanceo diario (`1/5` o `1/10` del libro), enviar órdenes **límite `Post-Only` (`GTX`) al Best Bid (compra) / Best Ask (venta)** — capturando medio spread + fee maker en vez de cruzar el *book*.
2. **Re-peg dinámico cada `30–60 s`** siguiendo el Best Bid/Ask si el mercado se corre, con tope máximo de desplazamiento (p. ej. `<= 8–10 bps`).
3. **Timeout / Fallback `TWAP-Taker` a los `15–60 min`** para el remanente no llenado: evita el sesgo de "solo llenar las que van en contra" mientras captura fill pasivo en ~`70–85%` del volumen en pares líquidos (`top-20` Binance/Hyperliquid).

---

## 3. Impacto Medido en `CRIPTO_BUILDER_FLUJO` (`DESC 39m + REP 12m`)

En la corrida real de [RESULTADO.md](RESULTADO.md) sobre `226` perpetuos PIT (`cap = $10.000`, `funding` real descontado):

| Proceso / Bloque | Rot/m | `0 bps` (Límite ideal) | `5 bps RT` (Lighter / Post-Only efectivo) | `10 bps RT` (Binance BNB `GTX` + spread neto) | `20 bps RT` (Taker base conservador) | `40 bps RT` (Estrés) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`WF_BUILDER_FLUJO`** (`37m` OOS) | `3,71x` | `0,83 / $209,3` | `0,76 / $191,6` | `0,69 / $173,8` | `0,55 / $138,3` | `0,26 / $67,2` |
| **`ENS_DESC_FLUJO`** (`51m` DR) | `2,72x` | `1,30 / $263,7` | `1,23 / $249,8` | `1,16 / $235,8` | `1,02 / $207,9` | `0,75 / $152,2` |
| **`B7_SIGNED_VOL_x_EFF14_S5`** | `2,53x` | `1,39` | `1,35` | — | `1,23` | — |
| **`B8_OFI_ACCEL_x_EFF14_S5`** | `3,73x` | `1,31` | `1,25` | — | `1,06` | — |

**Lectura operativa clave:**
- Pasar de ejecución taker (`20 bps RT` conservador) a ejecución maker `Post-Only` realista (**`5–10 bps RT`** en Binance BNB o Hyperliquid, o `~5 bps` de deslizamiento/spread residual en Lighter Standard `0%` fee) **recupera `+0,14` a `+0,21` puntos de Sharpe** en el builder WF (`+26%` a `+39%` de PnL neto mensual), aunque **nunca sustituye al alfa** (`ENS_DESC_FLUJO` igual falló en `REP` con `-0,19`, demostrando que las comisiones `0%` no arreglan una señal que se cae fuera de muestra).
- Para cualquier despliegue futuro en cripto (`OFI1`, `CM4` o bloques `B7`/`B8`), el **combo óptimo infraestructura/liquidez hoy** es **Binance USDS-M (BNB `-25%` + `GTX` pegado con fallback)** como fuente primaria por universo PIT y profundidad en `top-20`, con **Hyperliquid** (`1,5 bps` maker sin gas) y **Lighter Standard** (`0%` fee, auditando previamente liquidez por par) como alternativas descentralizadas.

---

**Aporte al referente:** cuantifica con tarifas vigentes 2026, trampas de API (`MEXC`/`Bybit`) y las leyes de selección adversa de EdgeLab cuándo la ejecución maker (`Post-Only` pegado + fallback) sí suma Sharpe real (`+0,14..+0,21`) y en qué brokers/exchanges conviene implementarla.
