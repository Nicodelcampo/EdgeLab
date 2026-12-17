# Propuesta Lote 3: 12 ideas exclusivamente intradia para prop firms (ID51–ID62, 2026-12-17)

Estado: PROPUESTA_VALIDADA_TRIAGE (0 pruebas gastadas; complementa sin solapamiento a Lote 1 `ID01–ID25` y Lote 2 `ID26–ID50`).
Validado programaticamente con `edgelab.research.encaje` y `edgelab.research.triage_ideas` (`python -m edgelab triage`).

Archivo estructurado: `PROPUESTA_12_IDEAS_INTRADIA_GEMINI_20261217.json`.

## Resumen ejecutivo (12 ideas 100 % `intradia_prop`)

- **Objetivo:** `LucidFlex` y `Tradeify Select Flex` (100 % dentro de una sola sesion CME, plano antes de `16:40 NY`, cero overnight).
- **Ejecutables solo en mercados con spread real medido** (`ES, NQ, YM, RTY, GC, SI, HG, CL, ZN, ZB, 6E, 6B`); los nuevos `6J` y `NKD` M1 se utilizan exclusivamente como **senales causales nocturnas** (sin necesitar su spread medido).
- **Triage automatico (`edgelab.research.triage_ideas`):** LIMPIA: 11 · VARIANTE_DECLARADA: 1 · CHOCA_SIN_EXPLICAR: 0 · NO_ENCAJA: 0.

## Tabla maestra (ID51–ID62)

| # | ID | Activos operados | Ventana NY | Ops/mes | Ops REP | `bruto_sd` | Triage | Linea `Encaje:` |
|---:|---|---|---|---:|---:|---:|---|---|
| 51 | `ID51_YEN_CARRY_SHOCK_6J_TO_US_EQUITIES_RTH` | ES, NQ, YM, RTY | 09:35-15:55 NY | 10 | 320 | 0.06 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68; bruto_sd=0.06` |
| 52 | `ID52_NIKKEI_TOKYO_DIVERGENCE_TO_US_RTH` | ES, NQ, YM, RTY | 09:35-15:55 NY | 11 | 340 | 0.06 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=11; ops_rep=340; potencia_rep=0.68; bruto_sd=0.06` |
| 53 | `ID53_IB_FAILED_DEFENSE_BREAKOUT_INDICES` | ES, NQ, YM, RTY | 10:35-15:55 NY | 12 | 360 | 0.06 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=360; potencia_rep=0.7; bruto_sd=0.06` |
| 54 | `ID54_PURE_TREND_DAY_NEXT_RTH_EXHAUSTION_FADE` | ES, NQ, YM, RTY | 09:35-15:55 NY | 10 | 320 | 0.06 | **VARIANTE_DECLARADA** | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68; bruto_sd=0.06` |
| 55 | `ID55_PREMARKET_RATE_SHOCK_ZN_TO_NQ_RTY_RTH` | NQ, RTY | 09:35-15:55 NY | 10 | 310 | 0.04 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=310; potencia_rep=0.68; bruto_sd=0.04` |
| 56 | `ID56_COPPER_OVERNIGHT_SIGNAL_TO_US_CYCLICALS_RTH` | RTY, YM | 09:35-15:55 NY | 9 | 280 | 0.05 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=9; ops_rep=280; potencia_rep=0.65; bruto_sd=0.05` |
| 57 | `ID57_CRUDE_OVERNIGHT_INFLATION_SHOCK_TO_BONDS_RTH` | ZN, ZB | 08:35-15:00 NY | 8 | 250 | 0.30 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=8; ops_rep=250; potencia_rep=0.62; bruto_sd=0.3` |
| 58 | `ID58_MIDDAY_LULL_AFTERNOON_BREAKOUT_INDICES` | ES, NQ, YM, RTY | 12:30-15:55 NY | 11 | 340 | 0.07 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=11; ops_rep=340; potencia_rep=0.68; bruto_sd=0.07` |
| 59 | `ID59_FX_0830_MACRO_IMPULSE_CONTINUATION_6E_6B` | 6E, 6B | 08:45-15:55 NY | 9.5 | 300 | 0.16 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=9.5; ops_rep=300; potencia_rep=0.68; bruto_sd=0.16` |
| 60 | `ID60_CL_MORNING_IMBALANCE_TO_SETTLEMENT_1100_1430` | CL | 11:05-14:30 NY | 6.5 | 210 | 0.09 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=6.5; ops_rep=210; potencia_rep=0.62; bruto_sd=0.09` |
| 61 | `ID61_GOLD_LONDON_LEAD_TO_COMEX_SILVER_COPPER_SINGLE_LEG` | SI, HG | 09:05-14:30 NY | 8.5 | 260 | 0.16 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=8.5; ops_rep=260; potencia_rep=0.64; bruto_sd=0.16` |
| 62 | `ID62_OPEX_WEEK_LOW_VIX_PIN_REVERSION_RTH` | ES, NQ, YM, RTY | 10:35-15:55 NY | 10 | 300 | 0.06 | **LIMPIA** | `Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=300; potencia_rep=0.66; bruto_sd=0.06` |

---

## Fichas completas (ID51–ID62)

### 51. `ID51_YEN_CARRY_SHOCK_6J_TO_US_EQUITIES_RTH` — Shock nocturno del Yen (6J 18:00-08:30 NY) hacia futuros de indices US en RTH (09:35-15:55 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68; bruto_sd=0.06** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** ES, NQ, YM, RTY
- **Ventana:** 09:35-15:55 NY (misma sesion CME, plano antes de 16:40)
- **Mecanismo economico:** El yen japones es la principal divisa de fondeo del carry trade global. Un fortalecimiento brusco de 6J durante Asia/Londres (18:00-08:30 NY) dispara desapalancamiento escalonado de fondos multi-activo al abrir Wall Street, mientras una caida fuerte de 6J acompanada de apetito global impulsa flujo risk-on. Usa el nuevo 6J M1 solo como senal causal (sin operar 6J ni necesitar su spread medido).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** 6J M1 recien ingreso al repo (commit 9eb424cf1). Ninguna campaña previa uso 6J intradia nocturno como senal cross-asset para operar los 4 indices US en RTH.
- **Regla congelada:** Medir retorno nocturno del yen r_6J = (c_0830 - o_1800) / ATR20_6J_previo (K68 excluir empalmes). Si |r_6J| >= 0.75: entrar a las 09:35 NY en ES, NQ, YM y RTY en direccion -signo(r_6J) (yen fuerte -> corto equity; yen debil -> largo equity). Stop 1.5 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\6J_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' en ES/NQ/YM/RTY (0.03-0.06 sd en 09:30-15:55).
- **Placebo y puerta DESC:** Placebo: permutar fechas de r_6J (500x) y comparar contra usar el propio retorno Globex de ES (asegurar valor incremental de 6J). Puerta DESC: bruto 2022-2026 >= 2x costo, p_mensual < 0.05 y correlacion < 0.20 con IBS_US2.
- **Riesgo principal / auditoria:** En dias donde ES ya cayo > 1.2 ATR en Globex junto con 6J, el movimiento puede haberse descontado; evaluar filtro |r_globex_ES| < 1.0 ATR.

### 52. `ID52_NIKKEI_TOKYO_DIVERGENCE_TO_US_RTH` — Divergencia Tokio (NKD 19:00-02:00 NY) frente a ES nocturno operando indices US en RTH (09:35-15:55)

- **Encaje: cuenta=intradia_prop; ops_mes=11; ops_rep=340; potencia_rep=0.68; bruto_sd=0.06** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** ES, NQ, YM, RTY
- **Ventana:** 09:35-15:55 NY
- **Mecanismo economico:** El futuro Nikkei en dolares (NKD) refleja el flujo cash institucional de Tokio (19:00-02:00 NY). Cuando NKD se desacopla significativamente de ES en horario asiatico, los fondos globales de renta variable arbitran la brecha de valuacion ciclica/tech durante la sesion regular de Nueva York. Usa el nuevo NKD M1 solo como senal causal.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** NKD M1 recien ingreso al repo (commit 9eb424cf1). Nunca se midio divergencia NKD vs ES de sesion Tokio para operar RTH US.
- **Regla congelada:** Medir z_NKD = (c_0200 - o_1900) / ATR20_NKD_previo y z_ES = (c_0200 - o_1900) / ATR20_ES_previo (K68). Si |z_NKD - z_ES| >= 0.90: entrar a las 09:35 NY en ES, NQ, YM, RTY en direccion signo(z_NKD - z_ES) (convergencia hacia Tokio). Stop 1.5 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\NKD_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' en ES/NQ/YM/RTY (0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de z_NKD (500x) y probar signo invertido solo como diagnostico DESC. Puerta DESC: bruto 2022-2026 >= 2x costo, positivo en >= 3/4 indices y p_mensual < 0.05.
- **Riesgo principal / auditoria:** Desacople causado por noticias puramente domesticas de Japon (BoJ) sin efecto en EE.UU.; verificar con filtro |r_6J| moderado.

### 53. `ID53_IB_FAILED_DEFENSE_BREAKOUT_INDICES` — Continuacion en ruptura tras defensa fallida del rango de primera hora (10:35-15:55 NY) en 4 indices

- **Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=360; potencia_rep=0.7; bruto_sd=0.06** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** ES, NQ, YM, RTY
- **Ventana:** 10:35-15:55 NY
- **Mecanismo economico:** Cuando el precio toca y rebota inicialmente en un borde del rango 09:30-10:30 NY (atrayendo participantes de reversion que colocan stops justo detras del borde) y luego vuelve a romper ese mismo borde, la ejecucion en cascada de esos stops impulsa una tendencia limpia hasta el cierre.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** Pista explicitamente dejada abierta en F-IB-MADONNA-NO-DEFIENDE ('No hacer fade del borde del IB. Pista: a favor de la ruptura tras el rechazo (pre-registro propio)'). Distinto de ORB30 directo y de ID30 (compresion Globex).
- **Regla congelada:** Marcar H1h y L1h de 09:30-10:30 NY. Entre 10:30 y 12:30 NY detectar: (1) primer toque a H1h (o L1h) seguido de retroceso >= 0.25 ATR20 hacia el interior del rango; (2) posterior cierre M5 fuera de H1h (o L1h). Entrar a favor de la ruptura, stop en punto medio del rango (tope 1.25 ATR20), salida 15:55 NY. K68: excluir empalmes.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: ruptura directa de H1h/L1h SIN rechazo previo (verificar que la trampa de stops aporta exceso). Puerta DESC: superar a la ruptura directa, bruto 2022-2026 >= 2x costo y p_mensual < 0.05.
- **Riesgo principal / auditoria:** Multiples barridos en dias laterales; limitar estrictamente a 1 intento por sesion y activo.

### 54. `ID54_PURE_TREND_DAY_NEXT_RTH_EXHAUSTION_FADE` — Reversion RTH (09:35-15:55 NY) al dia siguiente de una sesion direccional ultra-limpia (pureza > p85)

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=320; potencia_rep=0.68; bruto_sd=0.06** (`veredicto=ENCAJA`, `triage=VARIANTE_DECLARADA`)
- **Activos operados:** ES, NQ, YM, RTY
- **Ventana:** 09:35-15:55 NY
- **Mecanismo economico:** Una sesion previa con tendencia sin retrocesos (eficiencia/pureza extrema > p85 causal) deja posiciones intradia y systematicas sobreextendidas en una sola direccion; al dia siguiente, la toma de ganancias y la reposicion de inventario generan reversion RTH.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** Pista explicitamente dejada abierta en F-SELECTIVIDAD-INVERSA ('No repetir la continuacion; el fade de dias limpios seria una hipotesis nueva sobre datos no mirados'). Totalmente distinto a IBS (opera tanto al alza como a la baja, no solo cierres debiles).
- **Regla congelada:** En la sesion RTH previa (K61): calcular pureza = 1 - (max_retroceso_intradia / rango_RTH) y signo_prev = signo(c_1600 - o_0930). Si pureza >= percentil_85_rodante_250d AND rango_RTH >= 0.80 ATR20: entrar a las 09:35 NY en direccion -signo_prev, stop 1.5 ATR20, salida 15:55 NY. K68: excluir empalmes.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: dias previos con igual rango >= 0.80 ATR20 pero pureza baja (< p50) y permutacion de signos. Puerta DESC: positivo tanto en la pata larga como en la corta (o en exceso sobre deriva), bruto 2022-2026 >= 2x costo y p < 0.05.
- **Riesgo principal / auditoria:** Solapamiento parcial de la pata larga con IBS cuando el dia limpio fue bajista; reportar por separado pata larga y pata corta.

### 55. `ID55_PREMARKET_RATE_SHOCK_ZN_TO_NQ_RTY_RTH` — Shock matutino de tasas (ZN 08:25-09:25 NY) transmitido a duracion equity (NQ y RTY, 09:35-15:55 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=310; potencia_rep=0.68; bruto_sd=0.04** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** NQ, RTY
- **Ventana:** 09:35-15:55 NY
- **Mecanismo economico:** Nasdaq (tecnologia de larga duracion) y Russell 2000 (empresas pequenas sensibles a costo de deuda) reaccionan con rezago intradia a saltos matutinos en la tasa a 10 anos (ZN 08:25-09:25 NY) a medida que los fondos cash de renta variable rebalancean entre 09:35 y 15:55 NY, pagando un costo infimo (0.03-0.04 sd).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** ID04 (impulso_0830_bonos) opera ZN/ZB; aqui ZN es unicamente senal de shock de tasas para operar NQ y RTY con costo 8x menor en sd.
- **Regla congelada:** Medir r_ZN_pre = (c_0925 - c_0825) / ATR20_ZN_previo y regimen corr60 = corr_60d(ret_ES, ret_ZN) (K61). Si |r_ZN_pre| >= 0.50: entrar a las 09:35 NY en NQ y RTY en direccion signo(r_ZN_pre) * signo_esperado(corr60) (cuando corr60 > 0, ZN sube = tasas bajan = largo NQ/RTY; evaluar tambien signo fijo +r_ZN_pre en 2022-2026). Stop 1.5 ATR20, salida 15:55 NY. K68.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): NQ 0.57 pb (0.03 sd), RTY 1.63 pb (0.04 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de r_ZN_pre (500x) y comparar contra usar solo el retorno premarket de NQ/RTY. Puerta DESC: bruto 2022-2026 >= 2x costo, positivo en NQ y RTY, p_mensual < 0.05.
- **Riesgo principal / auditoria:** Cambio de signo de sensibilidad equity-tasas entre epocas deflacionarias (2010-2020) e inflacionarias (2022-2026); controlado por corr60 causal.

### 56. `ID56_COPPER_OVERNIGHT_SIGNAL_TO_US_CYCLICALS_RTH` — Impulso nocturno de Cobre (HG 18:00-09:00 NY) hacia indices ciclicos US (RTY y YM, 09:35-15:55 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=9; ops_rep=280; potencia_rep=0.65; bruto_sd=0.05** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** RTY, YM
- **Ventana:** 09:35-15:55 NY
- **Mecanismo economico:** El cobre (HG) absorbe noticias industriales de China y Londres durante 18:00-09:00 NY. Cuando HG registra un movimiento nocturno extremo, los indices ciclicos/industriales US (YM y RTY) incorporan gradualmente la revalorizacion ciclica durante la sesion cash (09:35-15:55 NY) con costos minimos (0.04-0.05 sd).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** ID11 usa HG/GC en swing 5d sobre bonos/FX; ID05 opera HG intradia. Aqui HG nocturno es senal cross-asset hacia RTY y YM en RTH.
- **Regla congelada:** Medir r_HG_ov = (c_0900 - o_1800) / ATR20_HG_previo (K68 excluir empalmes). Si |r_HG_ov| >= 0.70: entrar a las 09:35 NY en RTY y YM a favor de signo(r_HG_ov), stop 1.5 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): YM 0.99 pb (0.05 sd), RTY 1.63 pb (0.04 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de r_HG_ov (500x) y comparar contra aplicar la misma senal sobre NQ (verificar especificidad ciclica). Puerta DESC: bruto 2022-2026 >= 2x costo y p_mensual < 0.05.
- **Riesgo principal / auditoria:** Parte del movimiento puede ya estar reflejado en Globex de YM/RTY; medir con filtro |r_globex_indice| < 0.75 ATR.

### 57. `ID57_CRUDE_OVERNIGHT_INFLATION_SHOCK_TO_BONDS_RTH` — Shock nocturno de Petroleo (CL 18:00-08:30 NY) como señal inflacionaria inversa en Bonos (ZN, ZB 08:35-15:00)

- **Encaje: cuenta=intradia_prop; ops_mes=8; ops_rep=250; potencia_rep=0.62; bruto_sd=0.3** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** ZN, ZB
- **Ventana:** 08:35-15:00 NY
- **Mecanismo economico:** Los saltos overnight en el precio del crudo (CL 18:00-08:30 NY) impactan de forma directa las expectativas de inflacion implicita (breakevens), generando presion vendedora sostenida sobre Tesoros largos (ZN, ZB) al abrir el mercado de renta fija US (y viceversa tras desplomes nocturnos del crudo).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** Ninguna campaña previa uso shock nocturno de CL para operar ZN/ZB intradia (ambos con spread real recien medido).
- **Regla congelada:** Medir r_CL_ov = (c_0830 - o_1800) / ATR20_CL_previo (K68). Si |r_CL_ov| >= 0.80: entrar a las 08:35 NY en ZN y ZB en direccion -signo(r_CL_ov) (crudo sube -> corto bonos; crudo cae -> largo bonos). Stop 1.25 ATR20, salida 15:00 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZN_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ZB_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): ZN 4.75 pb (0.36 sd), ZB 9.39 pb (0.29 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de r_CL_ov (500x) y signo invertido. Puerta DESC: bruto 2022-2026 >= 2x costo en ZN y ZB y correlacion ~0 con acciones.
- **Riesgo principal / auditoria:** En dias de crash deflacionario (ej. mar-2020) CL cae y bonos suben fuerte (a favor), pero en dias de dato CPI 08:30 el dato domina; excluir |r_ZN(08:25-08:35)| > 0.35 ATR.

### 58. `ID58_MIDDAY_LULL_AFTERNOON_BREAKOUT_INDICES` — Ruptura vespertina (12:30-15:55 NY) tras compresion de almuerzo (10:30-12:30 < 0.25 ATR) sin GEX alto

- **Encaje: cuenta=intradia_prop; ops_mes=11; ops_rep=340; potencia_rep=0.68; bruto_sd=0.07** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** ES, NQ, YM, RTY
- **Ventana:** 12:30-15:55 NY
- **Mecanismo economico:** La pausa de liquidez del almuerzo neoyorquino (10:30-12:30 NY) comprime rangos mientras las mesas esperan el cierre europeo (11:30 NY) y los flujos de la tarde. Cuando el rango del mediodia es muy estrecho (< 0.25 ATR20) y la gamma de dealers no frena el movimiento (GEX < p70 causal), la primera ruptura vespertina suele extenderse hasta el cierre 15:55 NY.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** F-EOD-MOM-M1-FRICCION era solo 15:30-16:00 (30 min sin recorrido); F-ORB30-RR1 era apertura 09:30-10:00; ID30 es compresion nocturna Globex. Aqui se captura la ventana de tarde completa (3.5 horas) tras compresion del mediodia.
- **Regla congelada:** Si rango(10:30-12:30 NY) / ATR20_previo < 0.25 AND GEX (K61) < percentil_70_rodante_250d: marcar H_mid y L_mid de 10:30-12:30. Si entre 12:30 y 14:00 NY un cierre M5 rompe H_mid o L_mid, entrar a favor, stop en el borde opuesto (tope 0.80 ATR20), salida 15:55 NY. K68.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\dix\DIX_squeezemetrics_20261212.csv`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (bruto necesario <= 0.08 sd en 11:00-15:55).
- **Placebo y puerta DESC:** Placebo: misma ruptura 12:30-14:00 en dias con rango de mediodia > 0.50 ATR20 o GEX >= p70. Puerta DESC: bruto 2022-2026 >= 2x costo, positivo en >= 3/4 indices y correlacion baja con reglas de apertura.
- **Riesgo principal / auditoria:** Dias de FOMC (comunicado 14:00 NY) presentan calma artificial al mediodia; excluir is_fomc_day de us_market_events_calendar.

### 59. `ID59_FX_0830_MACRO_IMPULSE_CONTINUATION_6E_6B` — Continuacion RTH en divisas (6E, 6B, 08:45-15:55 NY) tras shock macro 08:30 ET

- **Encaje: cuenta=intradia_prop; ops_mes=9.5; ops_rep=300; potencia_rep=0.68; bruto_sd=0.16** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** 6E, 6B
- **Ventana:** 08:45-15:55 NY
- **Mecanismo economico:** Contraparte cambiaria directa de ID04 (impulso_0830_bonos ya pre-registrado): las sorpresas macro US de las 08:30 ET (CPI, NFP, PCE, Retail Sales) re-precian el diferencial de tasas reales USD vs EUR/GBP y generan flujo institucional continuo hasta el cierre NY, con un costo en desviaciones mucho menor que en bonos (6E 0.13 sd, 6B 0.19 sd vs ZN 0.36 sd).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** ID04 opera solo bonos (ZN/ZB); ID07 excluye explicitamente shocks 08:30 y opera reversion post-11:00. Esta regla opera la continuacion 08:45-15:55 en 6E y 6B con costos reales medidos.
- **Regla congelada:** En 6E y 6B (K68 excluir empalmes): medir r_0830 = (c_0845 - c_0825) / ATR20_previo. Si |r_0830| >= 0.40: entrar a las 08:45 NY en direccion signo(r_0830), stop 1.25 ATR20, salida 15:55 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\6E_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\6B_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso': 6E 1.83 pb (0.13 sd), 6B 2.92 pb (0.19 sd).
- **Placebo y puerta DESC:** Placebo: misma regla desplazada a 11:00-11:20 -> 15:55 NY (sin cluster macro) y permutacion de signos. Puerta DESC: bruto 2022-2026 >= 2x costo en 6E y 6B y p_mensual < 0.05.
- **Riesgo principal / auditoria:** Correlacion parcial con ID04 en los mismos dias de dato 08:30; evaluar si 6E/6B mejora Ret/MDD frente a ZN/ZB por menor friccion.

### 60. `ID60_CL_MORNING_IMBALANCE_TO_SETTLEMENT_1100_1430` — Continuacion hacia el settlement NYMEX en Petroleo (CL, 11:05-14:30 NY) tras desequilibrio matutino extremo

- **Encaje: cuenta=intradia_prop; ops_mes=6.5; ops_rep=210; potencia_rep=0.62; bruto_sd=0.09** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** CL
- **Ventana:** 11:05-14:30 NY (cierre oficial settlement NYMEX, excluyendo miercoles EIA)
- **Mecanismo economico:** El precio de settlement diario del crudo WTI se fija a las 14:30 NY y concentra coberturas fisicas y de ETFs/index funds de energia. Cuando la primera mitad de la sesion NYMEX (09:00-11:00 NY) muestra un desequilibrio fuerte cerrando en su extremo (sin ser dia EIA), el flujo hacia el settlement suele continuar la presion direccional hasta las 14:30 NY.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** Distinto de ID03 (miercoles EIA 10:45-15:55), ID05 (relevo Londres 08:05) e ID27 (retroceso Globex 09:05). Se enfoca en la ventana pre-settlement 11:05-14:30 de lunes, martes, jueves y viernes.
- **Regla congelada:** En CL (excluir miercoles y empalmes K68): medir rango_am = max(09:00-11:00) - min(09:00-11:00) e ibs_am = (c_1100 - min_am) / rango_am. Si rango_am >= 0.50 ATR20: si ibs_am >= 0.85 -> largo 11:05-14:30 NY; si ibs_am <= 0.15 -> corto 11:05-14:30 NY. Stop 1.25 ATR20.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\CL_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos('CL', 'base') = 4.27 pb (bruto necesario <= 0.11 sd en 11:00-15:55).
- **Placebo y puerta DESC:** Placebo: dias con rango_am >= 0.50 ATR20 pero cierre neutro (0.35 <= ibs_am <= 0.65) y signo invertido. Puerta DESC: bruto 2022-2026 >= 2x costo, Sharpe mensual > 0.60 y correlacion ~0 con equity.
- **Riesgo principal / auditoria:** Reversiones por noticias OPEP inesperadas a mediodia; controlado por stop 1.25 ATR.

### 61. `ID61_GOLD_LONDON_LEAD_TO_COMEX_SILVER_COPPER_SINGLE_LEG` — Liderazgo matutino del Oro (GC 03:00-09:00 NY) hacia Plata y Cobre rezagados (SI, HG, 09:05-14:30 NY)

- **Encaje: cuenta=intradia_prop; ops_mes=8.5; ops_rep=260; potencia_rep=0.64; bruto_sd=0.16** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** SI, HG
- **Ventana:** 09:05-14:30 NY (una sola pata en SI o HG, cero doble friccion)
- **Mecanismo economico:** El oro (GC) absorbe el grueso del flujo macro europeo y del fixing de Londres (03:00-09:00 NY). Cuando GC realiza un movimiento fuerte mientras SI o HG quedan rezagados, las mesas COMEX al abrir Nueva York cierran la brecha direccional operando solo el metal rezagado (evitando pagar el spread de dos patas).
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** F-VALOR-RELATIVO-INTRADIA descarto pares L/S de 2 patas (SI:GC); F-ORO-INTRADIA-NO-PAGA-COSTO operaba solo GC. Aqui GC es unicamente senal lider para operar SI y HG en una sola pata con spreads reales medidos.
- **Regla congelada:** Medir r_GC = (c_0900 - c_0300) / ATR20_GC_previo y r_m = (c_0900 - c_0300) / ATR20_m_previo para m in (SI, HG) (K68). Si |r_GC| >= 0.65 AND signo(r_GC)*r_m < 0.25 (metal rezagado): entrar a las 09:05 NY en el metal m a favor de signo(r_GC), stop 1.5 ATR20, salida 14:30 NY.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\GC_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\SI_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\HG_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base'): HG 3.27 pb (0.14 sd), SI 3.75 pb (0.19 sd).
- **Placebo y puerta DESC:** Placebo: permutar fechas de r_GC (500x) y comparar contra entrar en SI/HG cuando ya se movieron igual que GC. Puerta DESC: bruto 2022-2026 >= 2x costo en SI y HG, p_mensual < 0.05.
- **Riesgo principal / auditoria:** En shocks puramente monetarios GC puede subir mientras HG (industrial) cae; evaluar SI y HG por separado en DESC.

### 62. `ID62_OPEX_WEEK_LOW_VIX_PIN_REVERSION_RTH` — Reversion intradia de pin de opciones en semana OpEx mensual (10:35-15:55 NY) con VIX < 22

- **Encaje: cuenta=intradia_prop; ops_mes=10; ops_rep=300; potencia_rep=0.66; bruto_sd=0.06** (`veredicto=ENCAJA`, `triage=LIMPIA`)
- **Activos operados:** ES, NQ, YM, RTY
- **Ventana:** 10:35-15:55 NY (solo lunes a viernes de semana OpEx mensual)
- **Mecanismo economico:** Durante la semana de vencimiento mensual de opciones (tercer viernes del mes) y en regimen de volatilidad controlada (VIX < 22), el interes abierto concentrado en strikes redondos maximiza la gamma local de los dealers, atrayendo de vuelta las extensiones de la primera hora (09:30-10:30 NY) hacia el nivel de apertura/equilibrio durante el resto de la sesion.
- **Diferencia vs `NO_REPETIR` / `SIN_FACTOR` / Lotes 1-2:** F-FLUJOS-INST-20Y probo un spread multi-dia de ciclo OpEx; F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS uso vencimiento mensual solo como predictor de tendencia. Aqui es reversion intradia condicional a semana OpEx + VIX < 22 (usando calendario local oficial).
- **Regla congelada:** Usar us_market_events_calendar_2006_2026.parquet (K61): filtrar sesiones pertenecientes a la semana del vencimiento mensual OpEx con VIX[t-1] < 22. A las 10:30 NY medir r1h = (c_1030 - o_0930) / ATR20_previo. Si |r1h| >= 0.45: entrar a las 10:35 NY en direccion -signo(r1h) (fade hacia apertura), stop 1.25 ATR20, salida 15:55 NY. K68.
- **Datos locales verificados:** `E:\EdgeLab-rev1206\data\m1nt8\us_market_events_calendar_2006_2026.parquet`; `E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\ES_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\NQ_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\YM_M1_nonadj_utc.parquet`; `E:\EdgeLab-rev1206\data\m1nt8\RTY_M1_nonadj_utc.parquet`
- **Costo canonico:** costos.friccion_rt_puntos(sym, 'base') y 'adverso' (0.03-0.06 sd).
- **Placebo y puerta DESC:** Placebo: aplicar exactamente el mismo fade 10:35-15:55 en semanas NO-OpEx con VIX < 22 (aislar el efecto especifico de semana OpEx). Puerta DESC: exceso neto semana OpEx vs no-OpEx positivo, bruto 2022-2026 >= 2x costo y p_mensual < 0.05.
- **Riesgo principal / auditoria:** Desde 2022 las opciones 0DTE diluyen parcialmente la concentracion en el tercer viernes; validar especificamente en 2022-2026.
