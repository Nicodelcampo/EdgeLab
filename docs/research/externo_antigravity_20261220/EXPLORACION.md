# Catálogo de 62 ideas medido por Antigravity: lectura y registro (2026-12-21)

Estado: EXPLORACION (sólo DESC; ni REP ni HOLDOUT). Informes, scripts (`.py.txt`) y JSON traídos con `python -m edgelab sueltos --absorber`; el original de cada uno se reconoce por sha256 en `MANIFIESTO.json`.
La lista completa con su veredicto está en `IDEAS_62.json` y la tabla de abajo. Los números son los que informó Antigravity: **no se volvieron a correr**.

- **Qué cambia:** ninguna de las 62 queda para operar. Intradía con velas M1: 0 de 26. Swing: 0 de 25 con frecuencia y ventaja sobre su control. Cripto: queda ID44.
- **Multiplicidad:** 50 ideas se midieron sin pre-registro y **no figuran en el registro global**, que sólo acepta campañas pre-registradas (ID17 y las 11 intradía del 2026-12-17 sí están contadas). Cualquier pista de acá se lee como elegida entre 62: el p 0,013 de ID08 no pasa ese ajuste.
- **Qué indagar:** las señales que dieron el mismo signo en todos sus activos (ID08, ID10, ID11) usan estado externo (superficie de volatilidad, cobre/oro), no patrones de velas. Las dos primeras caen por frecuencia, no por signo: sirven como pata de una canasta o como lado para una entrada intradía.
- **Precaución:** «el espacio M1 está agotado» sólo vale para estas 26 reglas y este tamaño de muestra.

Frecuencia: por idea, en los informes.
Lectura en dos preguntas: ¿gana? No, ninguna confirmada. ¿De dónde? Cada informe compara contra su control pasivo o su ablación.

| Idea | Carril | Qué es | Veredicto |
|---|---|---|---|
| ID01 | intradía | Asimetria intradia por regimen de Gamma de Dealers (GEX Q1 ruptura vs GEX Q5 fade) | no pasa DESC |
| ID02 | intradía | Desarme RTH del inventario nocturno Globex (18:00-09:25) condicionado a ratio_9d_vix < 1.10 | no pasa DESC |
| ID03 | intradía | Deriva post-EIA en Petroleo Crudo (CL, miercoles 10:45-15:55 NY) con spread real medido | no pasa DESC |
| ID04 | intradía | Continuacion RTH en Bonos del Tesoro (ZN, ZB) tras shock macro 08:30 ET (08:45-15:00 NY) | no pasa DESC |
| ID05 | intradía | Relevo Londres -> NY (08:00-14:30 NY) en commodities industriales (CL, HG, SI) tras compresion asiatica | no pasa DESC |
| ID06 | intradía | Deriva nocturna CME (18:05-09:25 NY) condicionada a contango profundo + baja VVIX (stop amplio) | no pasa DESC |
| ID07 | intradía | Reversion post-fixing WM/Reuters (11:05-15:55 NY) en 6E y 6B tras empuje 08:00-11:00 NY | no pasa DESC |
| ID08 | swing | Descompresion de panico de corto plazo en curva VIX (ratio_9d_vix cruza bajo 1.00 tras > 1.10) | PISTA sin frecuencia: 0,69 ops/mes, p 0,013 |
| ID09 | swing | Acumulacion institucional en Dark Pools (DIX > p85 causal + retroceso 5d) -> swing 5 sesiones | no pasa DESC |
| ID10 | swing | Demanda de duracion en Tesoros (ZN, ZB) por estres de VVIX + inversion larga VIX3M/VIX6M | PISTA sin frecuencia: 0,40 ops/mes, p 0,130 |
| ID11 | swing | Barometro macro Cobre/Oro (HG/GC z-20d) para swing 5d en Bonos (ZN, ZB) y FX (6E, 6B) | débil: 4/4 activos positivos, p 0,143 |
| ID12 | swing | Ruptura swing tras compresion extrema de volatilidad (ATR5/ATR50 < 0.55) en 6 no-equity | no pasa DESC |
| ID13 | swing | Transmision retardada US -> 6 indices internacionales (Asia/Europa) tras shock extremo en ES | no pasa DESC |
| ID14 | swing | Momentum transversal semanal (20d, skip 1d) en 7 divisas G10 (100% dollar-neutral) | no pasa DESC |
| ID15 | swing | Reversion swing 5d en spreads fisicos de commodities (GC/SI, GC/HG, CL/NG) por z-score 10d | no pasa DESC |
| ID16 | cripto | Compresion-ruptura D1 en universo amplio Top-100 PIT (ATR5/ATR30 < 0.50 + ruptura 20d) | no pasa DESC |
| ID17 | cripto | Expansion semanal de liquidez en USD (log qvol_7d/qvol_30d * signo_ret_7d, 100% dollar-neutral) | NO_REPETIR: campaña propia, REP negativa |
| ID18 | cripto | Velocidad/aceleracion de Funding Rate (7d vs 28d, 100% dollar-neutral con banda muerta) | no pasa DESC |
| ID19 | cripto | Continuacion del residuo de alts frente a BTC (beta-neutral 30d, 7d con banda muerta) | no pasa DESC |
| ID20 | cripto | OFI 7d acumulado filtrado por funding no congestionado (< p80, 100% dollar-neutral) | no pasa DESC |
| ID21 | cripto | Timing direccional BTC/ETH por Breadth + Funding agregado del top-20 (velocidad de cobro HyroTrader) | no pasa DESC |
| ID22 | swing | Lead-lag Credito High-Yield (HYG/IEF 10d) -> swing 5d en SPY/QQQ (cobertura ortogonal a IBS) | no pasa DESC |
| ID23 | swing | Rotacion sectorial semanal Momentum 20d/vol (skip 2d, L3/S3 dollar-neutral) en 11 ETFs | no pasa DESC |
| ID24 | swing | Spread defensivo vs ciclico (XLP+XLU+IEF vs XLY+XLI+HYG) activado por SKEW > 140 y VIX/VIX3M > 0.98 | no pasa DESC |
| ID25 | swing | Tendencia semanal de pendiente de curva de rendimientos (TLT vs SHY/IEI vol-neutral) | no pasa DESC |
| ID26 | intradía | Dispersion intradia NQ vs RTY a las 10:30 NY operando solo la pata rezagada (10:30-15:55 NY) | no pasa DESC |
| ID27 | intradía | Reafirmacion de tendencia semanal en apertura NYMEX de Petroleo (CL, 09:05-14:30 NY) | no pasa DESC |
| ID28 | intradía | Alivio vespertino en Bonos (ZN, ZB, 13:05-15:55 NY) tras venta matutina de concesion (08:30-13:00) | no pasa DESC |
| ID29 | intradía | Transmision intradia del dolar europeo (6E 03:00-08:30) hacia metales y crudo (GC, SI, HG, CL 08:35-14:30) | no pasa DESC |
| ID30 | intradía | Ruptura RTH (10:00-15:55 NY) en ES, NQ, RTY solo tras compresion nocturna Globex (< 0.30 ATR20) | no pasa DESC |
| ID31 | intradía | Desarme de coberturas de fin de semana los lunes RTH (09:35-15:55) tras viernes debil sin panico | no pasa DESC |
| ID32 | intradía | Reversion en apertura de Londres (03:05-09:30 NY) tras extension asiatica en 6E y 6B | no pasa DESC |
| ID33 | swing | Agotamiento tras 3 dias consecutivos de expansion de VIX (> +20% en 3d) -> largo 4 indices 5d | no pasa DESC |
| ID34 | swing | Lead-lag de tasas largas (ZN impulso 5d) hacia Oro (GC) y Plata (SI) en swing 5 sesiones | no pasa DESC |
| ID35 | swing | Ruptura de canal 15d filtrada por expansion de volatilidad (vol5 > 1.2*vol20) en 7 FX G10 | no pasa DESC |
| ID36 | swing | Momentum transversal semanal (20d/vol, L2/S2 beta-neutral) en 6 indices internacionales Dukascopy | no pasa DESC |
| ID37 | swing | Momentum tactico de corto plazo (15d, skip 1d, banda muerta) en 5 futuros fisicos (CL, NG, GC, SI, HG) | no pasa DESC |
| ID38 | swing | Desarme de cobertura de cola (caida de SKEW > 10 pts en 5d desde > 135) -> largo indices 5d | no pasa DESC |
| ID39 | swing | Swing adaptativo en Bonos (ZN, ZB) segun signo causal de la correlacion ES-ZN (60d) | no pasa DESC |
| ID40 | swing | Estado conjunto DIX + GEX (acumulacion + gamma positiva vs distribucion + gamma negativa) en 4 indices | no pasa DESC |
| ID41 | cripto | Reversion transversal 28d-skip-7d ajustada por vol (100% dollar-neutral, banda muerta top-6/hold<=12) | no pasa DESC |
| ID42 | cripto | Factor Low Downside Beta frente a BTC (solo dias BTC < 0, 100% dollar-neutral semanal) | no pasa DESC |
| ID43 | cripto | Eficiencia de trayectoria 7d sobre barras 4H (/ret_7d//sum/ret_4h/ * signo, 100% dollar-neutral) | no pasa DESC |
| ID44 | cripto | Selector de regimen por dispersion transversal de funding (XS vs direccional BTC/ETH en HyroTrader) | PISTA: DESC p 0,059; REP sin abrir |
| ID45 | cripto | Efecto loteria MAX en velas 4H (corto en pumps extremos 14d, largo en estables, 100% dollar-neutral) | no pasa DESC |
| ID46 | cripto | Consistencia diaria de OFI 14d (Frog-in-the-Pan sobre flujo de ordenes, 100% dollar-neutral) | no pasa DESC |
| ID47 | swing | Rotacion regional semanal EEM / EFA / SPY (momentum relativo 20d/vol, neutral en beta) | no pasa DESC |
| ID48 | swing | Rotacion macro rapida (40d) entre 3 regimenes: Crecimiento (SPY), Inflacion (DBC/GLD) y Deflacion (TLT/IEF) | no pasa DESC |
| ID49 | swing | Tendencia semanal del spread de calidad crediticia (HYG vs LQD vol-neutral, 20d con banda muerta) | no pasa DESC |
| ID50 | swing | Inclinacion tactica de paridad de riesgo (SPY, IEF, GLD, DBC) guiada por slope_3m_6m y VVIX | no pasa DESC |
| ID51 | intradía | Shock nocturno del Yen (6J 18:00-08:30 NY) hacia futuros de indices US en RTH (09:35-15:55 NY) | no pasa DESC |
| ID52 | intradía | Divergencia Tokio (NKD 19:00-02:00 NY) frente a ES nocturno operando indices US en RTH (09:35-15:55) | no pasa DESC |
| ID53 | intradía | Continuacion en ruptura tras defensa fallida del rango de primera hora (10:35-15:55 NY) en 4 indices | no pasa DESC |
| ID54 | intradía | Reversion RTH (09:35-15:55 NY) al dia siguiente de una sesion direccional ultra-limpia (pureza > p85) | no pasa DESC |
| ID55 | intradía | Shock matutino de tasas (ZN 08:25-09:25 NY) transmitido a duracion equity (NQ y RTY, 09:35-15:55 NY) | no pasa DESC |
| ID56 | intradía | Impulso nocturno de Cobre (HG 18:00-09:00 NY) hacia indices ciclicos US (RTY y YM, 09:35-15:55 NY) | no pasa DESC |
| ID57 | intradía | Shock nocturno de Petroleo (CL 18:00-08:30 NY) como señal inflacionaria inversa en Bonos (ZN, ZB 08:35-15:00) | no pasa DESC |
| ID58 | intradía | Ruptura vespertina (12:30-15:55 NY) tras compresion de almuerzo (10:30-12:30 < 0.25 ATR) sin GEX alto | no pasa DESC |
| ID59 | intradía | Continuacion RTH en divisas (6E, 6B, 08:45-15:55 NY) tras shock macro 08:30 ET | no pasa DESC |
| ID60 | intradía | Continuacion hacia el settlement NYMEX en Petroleo (CL, 11:05-14:30 NY) tras desequilibrio matutino extremo | no pasa DESC |
| ID61 | intradía | Liderazgo matutino del Oro (GC 03:00-09:00 NY) hacia Plata y Cobre rezagados (SI, HG, 09:05-14:30 NY) | no pasa DESC |
| ID62 | intradía | Reversion intradia de pin de opciones en semana OpEx mensual (10:35-15:55 NY) con VIX < 22 | no pasa DESC |
