# Informe S2I No-Equity (`S2I_NEON_NO_EQUITY`): Barrido Masivo Estructurado en Kaggle (`DESC` únicamente)

Fecha: `2026-12-22` · Kernel Kaggle: `nicolasbuttaro/s2i-neon-no-equity-20261221` (v3, `COMPLETE`, `101,0 s`, `puerta_kernel`: `0` errores)  
Dataset: `nicolasbuttaro/edgelab-nt8-m1-futuros` (`9` futuros CME no-equity: `ZN, ZB, GC, SI, HG, CL, NG, 6E, 6B` + `ES` solo para correlación + `cboe_volatility_daily.parquet`)  
**Puerta Anti-Fuga:** Estrictamente **`A5 DESC`** (`< 2026-10-01`, `3.017` sesiones DESC en grilla `2008–2026`, `K68` exclusión de empalmes, **flat `<= 15:55 ET` `< 16:40 ET`**). Cero lecturas de `REP`, `HOLDOUT`, `EMBARGO` o `TERMINAL`.

---

## 1. Veredicto Ejecutivo (Honesto y Sin Maquillaje)

> **VEREDICTO: `NO_PASA_FDR` (`0 / 919` combinaciones pasan BH FDR `q <= 0,10`).**
>
> 1. **Cierre limpio de 5 de las 6 familias para conversión intradía diaria plana (`< 16:40 ET`):** `FAM_BONOS_METALES_MOM_ACTIVO` (`0/286` positivas), `FAM_ESTAC_METALES_ENERGIA` (`2/152` marginales con `Sh <= +0,07`), `ID11 HG/GC` (`0/116`), `MACRO_TASAS_VOL` (`DTB3/VIX/GVZ`, `0/104`) y `COMBO_SINERGIA` (`0/164`) **NO sobreviven la fricción de reapertura diaria**, ni con spread horario óptimo (`18:30` / `NY_CORE`), ni con filtros de volatilidad/costo, ni con disparadores intradía (`RUPTURA_OR30`, `GIRO_PB`, `VWAP_RECL`, `REENT_S10`), ni en cortos.
> 2. **Ley física demostrada:** las ventajas swing lentas (`21–63d` momentum, estacionalidad de 3–4 meses, barómetro `HG/GC`) tienen un **bruto diario real pero pequeño (`+0,006` a `+0,023 R/día`, confirmado por `p_placebo = 0,022–0,045` en `ESTAC` e `ID11`!)** que queda **100% absorbido por la fricción de reapertura diaria (`0,017–0,053 R/día`)**. Esas primas pertenecen a tenencia **swing multi-día/semanal (un solo costo RT)**, no a prop intradía plano diario.
> 3. **Única excepción con señal intradía concentrada (`F4_TESOROS_EOM`, `ZN/ZB` fin de mes):** `99,0%` (`96/97`) de variantes tienen bruto positivo (hasta `+0,1605 R/op`, `p_placebo = 0,0025`), y nuestra hipótesis de condicionamiento por régimen de volatilidad/costo (`VOL_HIGH` / `COST_OK`) eleva `EOM_T2` (`BONOS2`, `18:30–15:55`, `FIJA_S15`) a **`+0,0881 R/op` neto horario (`+0,0690 R` en fricción relativa actual), `Sh +0,632`, `no3 +0,424`, `2022–2026 Sh +1,401`, `p_mes 0,030`, `p_placebo 0,0224`, `corr_ES_m = -0,101`, `corr_ES_tail5 = -0,224`, `2/2` activos** — con meseta estable en `NY_CORE` (`Sh +0,564`, `no3 +0,347`) y `COST_OK`. **Sin embargo**, (a) **no sobrevive BH FDR global (`q = 1,0` sobre 919 pruebas)**, (b) aporta solo **`+0,028 R/mes`** (`0,42 días/mes`), y (c) el `HOLDOUT A5` del mecanismo de fin de mes en Tesoros ya quedó contaminado por `FXF3` (`tesoros_fin_de_mes_20261130`), por lo que solo califica como **micro-pata satélite de forward en papel** (no como motor principal de diversificación prop).

---

## 2. Resumen del Barrido Completo por Familia (`919` evaluadas de `920` programadas)

| Familia | `N` eval | `% Bruto > 0` | Med Bruto (`R`) | Máx Bruto (`R`) | `Neto Hor > 0` | `Neto Curr > 0` | Pasa Nominal (`p<=0,05`) | Pasa BH FDR (`q<=0,10`) | Med `Sh` Hor | Mejor `Sh` Hor | Diagnóstico |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`F1_MOM_ACTIVO`** | `286` | `17,5%` | `-0,0062` | `+0,0185` | `0` | `0` | `0` | **`0`** | `-1,874` | `-0,298` | **CERRADA intradía** (`NO_REPETIR` reapertura diaria) |
| **`F2_ESTAC_COMMOD`** | `152` | `38,8%` | `-0,0016` | `+0,0216` | `2` | `2` | `0` | **`0`** | `-0,754` | `+0,071` | **CERRADA intradía** (bruto `+0,021` vs costo `0,017`, muerta en `2022+`) |
| **`F3_ID11_HGGC`** | `116` | **`81,9%`** | `+0,0060` | `+0,0201` | `0` | `0` | `0` | **`0`** | `-1,260` | `-0,034` | **CERRADA intradía** (señal macro real en bruto, ahogada por costo diario) |
| **`F4_TESOROS_EOM`** | `97` | **`99,0%`** | **`+0,0407`** | **`+0,1605`** | **`44`** | **`31`** | **`2`** | **`0`** | `-0,064` | **`+0,632`** | **ÚNICA señal con evento diario concentrado** (satélite baja frec., `q=1,0`) |
| **`F5_MACRO_TASAS_VOL`** | `104` | `26,9%` | `-0,0065` | `+0,0234` | `0` | `0` | `0` | **`0`** | `-1,147` | `-0,197` | **CERRADA intradía** (`DTB3`, `VIX`, `GVZ` no cubren costo diario) |
| **`F6_COMBO_SINERGIA`** | `164` | `37,8%` | `-0,0024` | `+0,0138` | `0` | `0` | `0` | **`0`** | `-1,482` | `-0,348` | **CERRADA intradía** (votar derivas lentas no sube el bruto diario) |
| **TOTAL** | **`919`** | **`38,1%`** | **`-0,0021`** | **`+0,1605`** | **`46`** | **`33`** | **`2`** | **`0`** | **`-1,252`** | **`+0,632`** | **`0/919` confirmables por FDR** |

---

## 3. Ablaciones Estructurales: Ventana, Ejecución, Filtro de Volatilidad/Costo y Dirección

| Dimensión | Variante | `N` | Med Neto Hor (`R`) | Med `Sh` Hor | `% Net > 0` | Lectura |
|---|---|---:|---:|---:|---:|---|
| **Ventana** | `FULL (18:30–15:55)` | `351` | `-0,0346` | `-1,049` | `7,4%` | Mejor captura de deriva completa (replica `F-TRAMOS-SWING-NO-CREAN-VENTAJA`) |
| | `US_SES (08:20–15:55)` | `62` | `-0,0289` | `-0,804` | `8,1%` | Competitiva en bonos/metales por menor spread RTH |
| | `NY_CORE (08:00–14:30)` | `324` | `-0,0377` | `-1,544` | `4,0%` | Recorta bruto más de lo que ahorra en spread |
| | `LON_NY (03:00–14:30)` | `182` | `-0,0380` | `-1,298` | `1,1%` | Peor balance bruto/costo |
| **Ejecución** | `FIJA_S15` (stop `1,5 ATR`) | `562` | `-0,0312` | `-1,163` | `6,0%` | **Mejor eficiencia `fric/R`** (`33%` menos costo en R que stop `1,0`) |
| | `FIJA_S10` (stop `1,0 ATR`) | `41` | `-0,0443` | `-0,883` | `7,3%` | Igual Sharpe que `FIJA_S15` en `EOM`, mayor DD en R |
| | `REENT_S10` (reent. ciega `0m`, 2 disp.) | `102` | `-0,0519` | `-1,411` | `2,9%` | Suma costo de 2.º disparo; en `EOM` empata a `FIJA_S10` (`Sh 0,471` vs `0,468`) |
| | `RUPTURA_OR30` | `93` | `-0,0439` | `-1,307` | `2,2%` | **NO rescata momentum ni estacionalidad no-equity** |
| | `GIRO_PB` | `85` | `-0,0546` | `-1,749` | `3,5%` | Peor disparador global (paga costo alto en 1,0 ATR) |
| | `VWAP_RECL` | `36` | `-0,0444` | `-0,975` | `2,8%` | Sin rescate neto |
| **Filtro** | `ALL` (sin filtro) | `801` | `-0,0373` | `-1,279` | `2,6%` | Sufre años de baja volatilidad (`ZN/ZB` `0,10–0,14 ATR` de fricción) |
| | `VOL_EXP` (`ATR5 > ATR20`) | `26` | `-0,0284` | `-0,907` | `7,7%` | Empeora `EOM` (expansión súbita = pánico/shock, no régimen alto estable) |
| | **`VOL_HIGH` (`ATR20/P >= p50`)** | `34` | `-0,0332` | `-1,098` | **`23,5%`** | **Palanca principal en `F4`**: recorta costo y sube bruto (`Sh 0,42 → 0,63`) |
| | **`COST_OK` (`fric/ATR20 <= 0,06`)** | `58` | `-0,0244` | `-0,804` | **`25,9%`** | Reduce costo en bonos a `0,032 R`, pero recorta frecuencia (`0,24–0,65 d/m`) |
| **Dirección** | `L` (Solo Largo) | `320` | `-0,0324` | `-0,758` | `13,8%` | Concentra el `96%` de las celdas positivas (`F4` + 2 en `F2`) |
| | `LS` (Largo + Corto) | `527` | `-0,0404` | `-1,489` | `0,4%` | Las patas cortas diluyen o restan |
| | `S` (Solo Corto) | `72` | `-0,0343` | `-1,262` | **`0,0%`** | **`0 / 72` positivas** en reapertura diaria |

---

## 4. Top 12 Combinaciones del Barrido Completo (y Mejor de Cada Familia Descartada)

### 4.1 Top 12 Global (Todas pertenecen a `F4_TESOROS_EOM` en `BONOS2 = ZN, ZB`)

| # | Combinación (`EOM` en `BONOS2`, Largo) | Ops (`d/m`) | Bruto | Costo Hor | Neto Base | Neto Hor | Neto Curr | `R/m` Hor | `Sh` Hor (`Curr`) | **`Sh no3`** | `2022+` (`Sh22`) | `p_mes` (`q_BH`) | `p_pl` | `corr ES` (`tail5`) | `wDay` / `wMon` / `MDD` | `Syms+` / `Años+` |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | `EOM_T2 \| VOL_HIGH \| FULL \| FIJA_S15` | `83` (`0,42`) | `+0,1316` | `0,0435` | `+0,0882` | **`+0,0881`** | **`+0,0690`** | `+0,028` | **`+0,632`** (`+0,500`) | **`+0,424`** | `+0,227` (`+1,40`) | **`0,030`** (`1,0`) | **`0,0224`** | **`-0,101`** (`-0,224`) | `-0,45` / `-0,45` / `-1,76` | `2/2` (`10/19`) |
| **2** | `EOM_T2 \| VOL_HIGH \| NY_CORE \| FIJA_S15` | `83` (`0,42`) | `+0,1026` | `0,0434` | `+0,0592` | **`+0,0592`** | **`+0,0403`** | `+0,019` | **`+0,564`** (`+0,388`) | **`+0,347`** | `+0,176` (`+1,40`) | **`0,028`** (`1,0`) | **`0,0075`** | **`-0,152`** (`-0,125`) | `-0,44` / `-0,44` / `-1,00` | `2/2` (`9/19`) |
| **3** | `EOM_T2 \| COST_OK \| NY_CORE \| FIJA_S15` | `40` (`0,24`) | `+0,1067` | `0,0319` | `+0,0749` | `+0,0749` | `+0,0482` | `+0,011` | `+0,551` (`+0,367`) | `+0,272` | `+0,152` (`+1,18`) | `0,072` (`1,0`) | `0,0125` | `-0,011` (`-0,271`) | `-0,26` / `-0,26` / `-0,66` | `2/2` (`7/19`) |
| **4** | `EOM_3D \| COST_OK \| NY_CORE \| FIJA_S15` | `107` (`0,65`) | `+0,0760` | `0,0321` | `+0,0439` | `+0,0439` | `+0,0175` | `+0,018` | `+0,493` (`+0,204`) | `+0,158` | `+0,102` (`+0,95`) | `0,075` (`1,0`) | `0,0075` | `+0,210` (`-0,143`) | `-0,30` / `-0,39` / `-1,31` | `2/2` (`9/19`) |
| **5** | `EOM_2D \| COST_OK \| FULL \| FIJA_S15` | `66` (`0,39`) | `+0,1069` | `0,0324` | `+0,0746` | `+0,0745` | `+0,0481` | `+0,019` | `+0,476` (`+0,318`) | `+0,176` | `+0,140` (`+0,85`) | `0,080` (`1,0`) | `0,0374` | `+0,070` (`-0,335`) | `-0,45` / `-0,39` / `-1,20` | `2/2` (`8/19`) |
| **6** | `EOM_2D \| COST_OK \| FULL \| REENT_S10` | `66` (`0,39`) | `+0,1605` | `0,0499` | `+0,1107` | `+0,1106` | `+0,0696` | `+0,028` | `+0,471` (`+0,306`) | `+0,169` | `+0,210` (`+0,85`) | `0,068` (`1,0`) | `0,0324` | `+0,071` (`-0,335`) | `-0,69` / `-0,59` / `-1,81` | `2/2` (`8/19`) |
| **7** | `EOM_2D \| COST_OK \| FULL \| FIJA_S10` | `66` (`0,39`) | `+0,1603` | `0,0487` | `+0,1118` | `+0,1117` | `+0,0721` | `+0,028` | `+0,468` (`+0,312`) | `+0,171` | `+0,210` (`+0,85`) | `0,070` (`1,0`) | `0,0224` | `+0,060` (`-0,335`) | `-0,59` / `-0,59` / `-1,95` | `2/2` (`8/19`) |
| **8** | `EOM_T2 \| COST_OK \| FULL \| FIJA_S15` | `40` (`0,24`) | `+0,1238` | `0,0320` | `+0,0919` | `+0,0918` | `+0,0650` | `+0,014` | `+0,460` (`+0,332`) | `+0,132` | `+0,196` (`+1,10`) | `0,101` (`1,0`) | `0,0399` | `+0,016` (`-0,335`) | `-0,37` / `-0,37` / `-1,18` | `2/2` (`7/19`) |
| **9** | `EOM_2D \| VOL_HIGH \| FULL \| FIJA_S15` | `137` (`0,68`) | `+0,0972` | `0,0438` | `+0,0535` | `+0,0534` | `+0,0345` | `+0,028` | `+0,451` (`+0,296`) | `+0,141` | `+0,142` (`+1,12`) | `0,097` (`1,0`) | `0,0125` | `-0,055` (`-0,099`) | `-0,45` / `-0,53` / `-2,10` | `2/2` (`11/19`) |
| **10** | `EOM_T2 \| ALL \| FULL \| FIJA_S15` | `195` (`0,82`) | `+0,0990` | `0,0532` | `+0,0459` | `+0,0458` | `+0,0314` | `+0,034` | `+0,416` (`+0,285`) | `+0,205` | `+0,147` (`+1,34`) | `0,105` (`1,0`) | **`0,0025`** | `-0,152` (`-0,002`) | `-0,76` / `-0,76` / `-4,63` | `2/2` (`10/19`) |
| **11** | `EOM_3D \| COST_OK \| FULL \| FIJA_S15` | `106` (`0,64`) | `+0,0804` | `0,0322` | `+0,0483` | `+0,0482` | `+0,0216` | `+0,020` | `+0,406` (`+0,189`) | `+0,132` | `+0,110` (`+0,95`) | `0,089` (`1,0`) | `0,0374` | `+0,126` (`-0,223`) | `-0,45` / `-0,61` / `-1,37` | `2/2` (`9/19`) |
| **12** | `EOM_2D \| COST_OK \| FULL \| RUPTURA_OR30` | `63` (`0,38`) | `+0,1371` | `0,0485` | `+0,0887` | `+0,0885` | `+0,0487` | `+0,021` | `+0,378` (`+0,215`) | `+0,046` | `+0,222` (`+0,95`) | `0,127` (`1,0`) | `0,0374` | `+0,068` (`-0,336`) | `-0,57` / `-0,57` / `-1,96` | `2/2` (`8/19`) |

*Detalle por activo en #1 (`EOM_T2 | VOL_HIGH | FULL | FIJA_S15`): `ZN +0,1056 R`, `ZB +0,0652 R` (`2/2` positivos). En #2 (`NY_CORE`): `ZN +0,0709 R`, `ZB +0,0440 R` (`2/2` positivos). Sin embargo, en `BONOS_GC` (añadir oro) el Sharpe cae y en `FX2` (`6E/6B`) el efecto EoM no existe.*

### 4.2 Mejor Variante de Cada Familia Descartada (Prueba Forense de Por Qué Fallan)

| Familia | Mejor combinación | Ops (`d/m`) | Bruto | Costo Hor | Neto Hor | Neto Curr | `Sh` Hor | `Sh no3` | `2022+` | `L` / `S` (`R`) | `p_pl` | Diagnóstico exacto |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **`F1_MOM_ACTIVO`** | `MOM_MED \| FX2 \| S \| ALL \| FULL \| FIJA_S15` | `2.473` (`11,9`) | `+0,0081` | `0,0188` | **`-0,0107`** | `-0,0176` | `-0,298` | `-0,610` | `-0,031` | `—` / `-0,011` | `0,389` | Sin bruto intradía diario (`0/286` positivas) |
| **`F2_ESTAC_COMMOD`** | `ESTAC_V2 \| L \| VOL_HIGH \| FULL \| FIJA_S15` | `751` (`4,8`) | **`+0,0206`** | `0,0171` | `+0,0034` | `+0,0009` | `+0,071` | `-0,269` | `-0,006` | `+0,003` / `—` | **`0,0274`** | Mecanismo real (`p_pl=0,027`), pero `0,021` bruto no supera fricción diaria |
| **`F3_ID11_HGGC`** | `HGGC_Z10_05 \| FX2 \| LS \| ALL \| FULL \| FIJA_S15` | `2.907` (`11,6`) | **`+0,0201`** | `0,0212` | **`-0,0011`** | `-0,0061` | `-0,034` | `-0,348` | `+0,005` | `-0,017` / `+0,013` | **`0,0449`** | Mecanismo real (`82%` bruto `+`), empatado con el costo diario (`-0,001 R`) |
| **`F5_MACRO_TASAS_VOL`** | `GVZ_MET \| MET2 \| L \| ALL \| FULL \| FIJA_S15` | `1.162` (`5,4`) | `+0,0157` | `0,0256` | **`-0,0099`** | `-0,0111` | `-0,197` | `-0,541` | `+0,006` | `-0,010` / `—` | **`0,0349`** | Bruto `+0,016` insuficiente frente a costo diario `GC/SI` (`0,026`) |
| **`F6_COMBO_SINERGIA`** | `MOM_AND_HGGC \| ID11_4 \| LS \| COST_OK \| FULL \| FIJA_S15` | `2.371` (`10,6`) | `+0,0098` | `0,0223` | **`-0,0125`** | `-0,0204` | `-0,348` | `-0,656` | `-0,012` | `-0,021` / `-0,005` | `0,162` | Intersección no eleva densidad de bruto diario |

---

## 5. Estabilidad de Meseta y Evaluación Prop (`F4_TESOROS_EOM`)

1. **¿Es `F4_TESOROS_EOM` una meseta real o un pico aislado?**
   - **Es una meseta real y coherente físicamente:** en `BONOS2` (`ZN, ZB`), **TODAS** las combinaciones de `{EOM_T2, EOM_2D, EOM_3D} × {VOL_HIGH, COST_OK} × {FULL, NY_CORE}` son netas positivas en los **3 modelos de costo** (`base`, `hourly`, `curr_era`), `2/2` mercados positivos (`ZN` y `ZB`), `p_placebo <= 0,040`, y `2022–2026` fuertemente positivo (`Sh +0,85` a `+1,40`).
   - El efecto crece en `2022–2026` exactamente por lo predicho en `RAZONAMIENTO.md`: en el régimen moderno de tasas altas y mayor `ATR` de bonos, el spread de `ZN/ZB` se mantuvo clavado en **`1,00–1,01` ticks**, reduciendo la fricción relativa de `~0,08–0,12 ATR` (2015–2019) a **`~0,03–0,04 ATR`**!
2. **¿Por qué NO resuelve el cuello de botella prop de EdgeLab?**
   - **No pasa BH FDR (`q = 1,0`)** al haberse explorado dentro de `919` pruebas.
   - **Aporte mensual mínimo (`+0,028` a `+0,034 R/mes`):** aun con `MDD = -1,76 R` y `peor día = -0,45 R`, `0,42 días/mes` equivale a **~5 operaciones al año** (`~0,34 R/año`), insuficiente para mover significativamente `P(cobro)` en `LucidFlex` o `FTMO`.
   - **Gobernanza A5:** el mecanismo `TESOROS_FIN_MES_LARGO` ya tiene contaminación previa de `HOLDOUT A5` por `FXF3` (`docs/research/tesoros_fin_de_mes_20261130/RESULTADO.md`), por lo que **no se debe gastar `REP` ni `HOLDOUT` en variantes intradía de `EOM`**: cualquier seguimiento de `EOM_T2 / EOM_2D` con `VOL_HIGH` (`18:30–15:55`, `FIJA_S15`) debe ir exclusivamente a **forward en papel** como micro-satélite defensivo (`corr_ES_tail5 = -0,22`).

---

## 6. Implicación Estratégica para EdgeLab (Qué Hacer y Qué NO Repetir)

1. **Registrar en memoria (`NO_REPETIR` para conversión S2I diaria plana `< 16:40 ET`):**
   - **No volver a intentar convertir primas swing lentas no-equity** (`FAM_BONOS_METALES_MOM_ACTIVO`, `FAM_ESTAC_METALES_ENERGIA`, `ID11 HG/GC`, ciclos `DTB3`, `VIX/GVZ` diario) a operaciones intradía planas cada tarde. El límite no es el disparador ni el stop ni la ventana horaria: es una **barrera aritmética de tasa de retorno diario (`<= 0,02 R/día`) vs fricción de reapertura diaria (`0,02–0,05 R/día`)**.
   - Mantener `PRIMAS_CANASTA` (`FAM_ESTAC_METALES_ENERGIA`, `FAM_CALENDARIO_FLUJOS`), `FAM_BONOS_METALES_MOM_ACTIVO` e `ID11` estrictamente en su carril natural (**swing multi-día / IBKR / cuentas swing sin cierre diario obligatorio**).
2. **Dónde SÍ buscar patas intradía no-equity ortogonales a futuro:**
   - **Solo en eventos de flujo institucional concentrados en `<= 1 sesión`** (como `TESOROS_FIN_MES T-2` aquí, donde el bruto salta a `+0,10–0,16 R` en un solo día, superando `3×` la fricción) — por ejemplo: **subastas del Tesoro con sorpresa/concesión medida con datos externos**, **sorpresas de inventarios EIA / datos macro medidas contra consenso** (nunca precio puro M1), o **flujos de opciones/gamma/posicionamiento propio de bonos y oro** (equivalente a `SPY_SKEW25/PCR30` pero con cadenas de opciones de `TLT`/`GLD`).
   - Como alternativa estructural de cartera prop: aceptar que las props intradía (`flat < 16:40`) son el carril de **eventos de alta densidad diaria** (`IBS10`, calendario Fed `PRE_FOMC + FOMC_MINUTES + FED_TESTIMONY`, `SPY_SKEW25/PCR30`, libro `NQ/ES`, y micro-satélite `EOM_T2 VOL_HIGH` en forward), mientras la diversificación no-equity real vive en **swing (`PRIMAS_CANASTA`, `FAM_BONOS_METALES_MOM_ACTIVO`) y cripto neutral (`CRIPTO_COMBO`)**.

---

## 7. Artefactos Generados

- Razonamiento previo: [RAZONAMIENTO.md](RAZONAMIENTO.md)
- Script Kaggle validado (`puerta_kernel = []`): [s2i_neon_no_equity.py](kaggle_kernel/s2i_neon_no_equity.py)
- Resultados completos (`919` combinaciones + resumenes): [RESULTADOS_KAGGLE.json](RESULTADOS_KAGGLE.json) y [RESUMEN_TABLA.csv](RESUMEN_TABLA.csv)
- Log de ejecución Kaggle (`COMPLETE`, `101,0 s`): [s2i-neon-no-equity-20261221.log](kaggle_out/s2i-neon-no-equity-20261221.log)
