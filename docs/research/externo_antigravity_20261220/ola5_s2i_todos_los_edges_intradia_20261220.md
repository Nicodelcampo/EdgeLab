Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Ola 5 — Protocolo `S2I` (Swing → Intradía Prop) y prueba de períodos cortos predecibles (`DESC 2006–2026`)

Fecha: `2026-12-20` · Código estándar pusheado: [s2i_protocolo.py](s2i_protocolo.py) (`fd3312a97`, `23 passed`, `48` módulos `0` problemas) · Alcance: **SOLO `DESC` (`144` meses, `2006–2026`, roll ajustado `K68 suma`, universo completo sin podar activos, `0` lecturas `REP`/`HOLDOUT`/`TERMINAL`)**.

---

## 1. Veredicto sobre tu hipótesis central

> *"Cuando hay ventaja swing en realidad hay períodos más cortos donde se manifiesta más y nosotros podemos captar o predecir ese período."*

**En `DESC` (20 años, 6 futuros CME) la hipótesis se verifica con un patrón unificador notablemente coherente en los 4 edges principales:**

1. **Sí hay períodos cortos donde se concentra el bruto:**
   - `IBS_US`: `RTH_CLOSE` (`12:00–15:55`) concentra el **`62 %`** del bruto (`+0,089 R` vs `RTH_OPEN −0,006 R`).
   - `C2_VZ`: `LONDON` (`03:00–08:20`) concentra el **`67 %`** del bruto nocturno (`+0,037 R` vs `RTH_CLOSE −0,015 R`).
   - `PRE_FOMC`: `GLOBEX_NIGHT` (`18:05–03:00`) + `RTH_OPEN` cargan casi todo el bruto (`+0,109 R` y `+0,062 R`, vs `RTH_CLOSE −0,013 R`).
   - `TESOROS_FIN_MES` (`ZN/ZB`): el penúltimo día hábil (**`T-2`**) carga más del doble de bruto que `T-3` o `T-1` (`+0,143 R` vs `+0,067` / `+0,057 R`).
2. **Y SÍ se puede predecir causalmente cuándo se dispara el tramo rentable — el mecanismo común en renta variable es el mismo en los 3 edges (`IBS_US`, `C2_VZ`, `PRE_FOMC`): *caída o retroceso previo* antes de entrar:**
   - **`IBS_US` (`ES/NQ/YM/RTY`):** esperar una barrida/retroceso límite de **`−0,25 ATR`** en `CME_FULL` (`18:05–15:55`, stop `1,5 ATR`) dispara el Sharpe de **`0,55 → 0,72`** (`2×`: **`0,31 → 0,50`**, **`p_mes = 0,005`**, **`maxYr = 20 %`**, **`4/4` activos positivos**). En `RTH_CLOSE` (`12:00–15:55`), mañana **roja** rinde `+0,050 R` (`Sh = +0,46`, `2× = +0,23`) vs mañana **verde** `+0,016 R` (`2× = −0,12`).
   - **`C2_VZ` (`ES/NQ/YM/RTY`):** `LONDON` (`03:00–08:20`, stop `1,0 ATR`) tras **Asia roja** da **`Sh = +0,51` (`4/4` activos, `p_pl = 0,003`, `maxYr = 38 %`)** vs tras **Asia verde** **`Sh = −0,47` (`0/4` activos)** — casi **`1,0` punto entero de Sharpe de separación** con una sola variable causal a las `03:00 ET`.
   - **`PRE_FOMC` (`ES/NQ/YM`):** `18:05–13:55` tras **víspera roja** triplica la expectativa neta por operación (**`+0,114 R`**, `2× = +0,084 R`, `Sh2x = +0,41`, `maxYr = 22 %`, `3/3`) frente a **víspera verde** (`+0,038 R`, `2× = +0,001 R`, `p_pl = 0,105`).

> [!IMPORTANT]
> **Disciplina anti-sobreajuste:** estos resultados son **`DESC` (`2006–2026`) solamente**; **todavía NO confirman edge** fuera de muestra. Sirven para seleccionar exactamente 1–2 reglas congeladas limpias (sin grillas ni poda de activos) para evaluar fuera de `DESC`.

---

## 2. Matriz completa `S2I` edge por edge (`DESC`, `144` meses, `R` sobre `ATR20`, flat `< 16:40 ET`)

| Edge swing (universo heredado) | Mejor traducción particular intradía prop | Ops (`ops/m`) | Bruto `R` | Neto `1×` `R` | Neto `2×` `R` | Fric `R` | `Sh 1×` / `2×` | `p_mes` / `p_pl` | `maxYr` / Activos | Veredicto `G1..G4` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`IBS_US`** (`ES,NQ,YM,RTY`) | **`CME_FULL` (`18:05–15:55`) + límite `−0,25 ATR`, stop `1,5 ATR`** | `704` (`4,89`) | `+0,1117` | **`+0,0855`** | **`+0,0594`** | `0,0212` | **`+0,72` / `+0,50`** | **`0,005` / `0,003`** | **`20 %`** / **`4/4`** | **`PASA_G1_G4_DESC`** |
| **`IBS_US`** (`ES,NQ,YM,RTY`) | `CME_FULL` (`18:05–15:55`) fijo, stop `1,5 ATR` | `932` (`6,47`) | `+0,0868` | **`+0,0605`** | **`+0,0341`** | `0,0212` | **`+0,55` / `+0,31`** | **`0,013` / `0,003`** | `23 %` / **`4/4`** | **`PASA_G1_G4_DESC`** |
| **`IBS_US`** (`ES,NQ,YM,RTY`) | `RTH_FULL` (`09:30–15:55`) + límite `−0,50 ATR`, stop `1,5 ATR` | `492` (`3,42`) | `+0,0974` | `+0,0711` | `+0,0448` | `0,0214` | `+0,60` / `+0,38` | `0,018` / `0,003` | `36 %` / **`4/4`** | `PASA_G1_G4_BAJA_FREC` |
| **`IBS_US`** (`ES,NQ,YM,RTY`) | `RTH_CLOSE` (`12:00–15:55`) fijo, stop `1,5 ATR` | `932` (`6,47`) | `+0,0585` | `+0,0322` | `+0,0058` | `0,0212` | `+0,44` / `+0,08` | `0,052` / `0,003` | `26 %` / `3/4` | `PASA_G1_G4_DESC` (débil en `2×`) |
| **`IBS_US`** (Día 2 si D1 `< 0,50`) | `RTH_CLOSE` / `CME_FULL` stop `1,5 ATR` | `390` (`2,71`) | `+0,0450` | `+0,0191` | `−0,0069` | `0,0212` | `+0,12` / `−0,04` | `0,353` / `0,135` | `93 %` / `2/4` | **Descartada** (solo Día 1 paga) |
| **`PRE_FOMC`** (`ES,NQ,YM`) | **`PRE_FOMC_CME` (`18:05–13:55`) fijo, stop `1,5 ATR`** | `285` (`1,98`) | `+0,1188` | **`+0,0849`** | **`+0,0509`** | `0,0320` | **`+0,59` / `+0,36`** | **`0,019` / `0,003`** | **`26 %`** / **`3/3`** | **`PASA_G1_G4_BAJA_FREC`** |
| **`PRE_FOMC`** (`ES,NQ,YM`) | `PRE_FOMC_CME` (`18:05–13:55`) tras **víspera roja**, stop `1,5 ATR` | `107` (`0,74`) | `+0,1435` | **`+0,1139`** | **`+0,0843`** | `0,0320` | `+0,54` / **`+0,41`** | `0,019` / `0,007` | `22 %` / **`3/3`** | `PASA_G1_G4_BAJA_FREC` |
| **`C2_VZ`** (`ES,NQ,YM,RTY`) | `GLOBEX_FULL` (`18:05–09:30`), stop `1,0 ATR` (vs `0,5 ATR`) | `1.619` (`11,24`) | `+0,0624` | `+0,0242` | `−0,0140` | `0,0306` | `+0,48` / `−0,28` | `0,033` / `0,003` | `50 %` / `4/4` | **No pasa `G4`** (`2× < 0`, `maxYr 50%`) |
| **`C2_VZ`** (`ES,NQ,YM,RTY`) | **`LONDON` (`03:00–08:20`) tras Asia roja**, stop `1,0 ATR` | `719` (`4,99`) | `+0,0625` | `+0,0242` | `−0,0141` | `0,0306` | **`+0,51`** / `−0,29` | `0,068` / `0,003` | **`38 %`** / **`4/4`** | **Borde de costo** (`1×` sí, `2×` no; Asia verde da `Sh −0,47`, `0/4`) |
| **`TESOROS_FIN_MES`** (`ZN,ZB`) | Solo día **`T-2`** (`CME_FULL`, stop `1,5 ATR`) vs 3 días | `253` (`1,76`) | **`+0,1427`** | `+0,0575` | `−0,0276` | `0,0834` | `+0,34` / `−0,16` | `0,130` / `0,005` | `67 %` / `2/2` | **No pasa `G1/G4`** (fricción `ZN/ZB` `0,083 R > 0,08`) |
| **`CAL_PRE_FERIADO`** (`ES,NQ,YM`) | `CME_FULL` (`18:05–15:55`), stop `1,5 ATR` | `126` (`0,88`) | `+0,0850` | `+0,0459` | `+0,0067` | `0,0370` | `+0,16` / `+0,02` | `0,282` / `0,122` | `87 %` / `3/3` | **Descartada** (`p_pl = 0,122`, baja frec.) |
| **`CAL_FIN_TRIMESTRE`** (`ZN,ZB`) | `BOND_NY` / `CME_FULL`, stop `1,5 ATR` | `250` (`1,74`) | `+0,0241` | `−0,0561` | `−0,1362` | `0,0800` | `−0,32` / `−0,76` | `0,867` / `0,406` | `100 %` / `0/2` | **Descartada** |
| **`TEMPORADA_INTL4`**, 4 patas lentas **`PRIMAS_CANASTA`**, **`MOTOR_V2`**, **`MACRO_RP`**, **`MVC1`**, **`CRIPTO_COMBO` taker** | — | — | — | — | — | — | — | — | — | **Descartadas en `G0`** (deriva lenta / `NO_REPETIR`; dejar en swing o maker `0 bps`) |

---

## 3. Detalle por activo de las conversiones ganadoras (`DESC`, `1,5 ATR` stop)

- **`IBS_US` (`CME_FULL 18:05–15:55`, stop `1,5 ATR`, `4/4` activos):**
  - `ES`: `+0,0863 R` (`2×: +0,0527`, `wr = 56,6 %`)
  - `NQ`: `+0,0922 R` (`2×: +0,0677`, `wr = 57,7 %`)
  - `RTY`: `+0,0502 R` (`2×: +0,0369`, `wr = 52,7 %`)
  - `YM`: `+0,0075 R` (`2×: −0,0196`, `wr = 53,8 %`)
- **`PRE_FOMC` (`18:05–13:55`, stop `1,5 ATR`, `3/3` activos casi idénticos):**
  - `ES`: `+0,0841 R` (`2×: +0,0430`, `wr = 56,8 %`)
  - `NQ`: `+0,0855 R` (`2×: +0,0563`, `wr = 55,8 %`)
  - `YM`: `+0,0850 R` (`2×: +0,0533`, `wr = 60,0 %`)
- **Salida modulada `FF1` (`15:25`) sobre `IBS_US`:** no rescata `RTH_FULL` (`n1x = +0,0093`, `n2x = −0,0170`), coherente con `F-SALIDA-CON-EL-DIA-NULA`.

---

## 4. Canasta Ortogonal Prop Intradía `S2I` (`DESC 2006–2026`, `144` meses, flat `< 16:40 ET`, stop `1,5 ATR`)

Combinando las **2 patas incondicionales** que pasaron `G1..G4` (`IBS_CME_st1.5` + `PRE_FOMC_CME_st1.5`, pesos iguales en `R`, sin podar activos):

| Métrica (`DESC 2006–2026`, `144` meses) | Valor |
| --- | ---: |
| Correlación diaria entre patas | **`+0,017`** |
| `R` total (`1×` / `2×` costo) | **`+22,15 R`** / **`+12,79 R`** |
| `R` medio por mes (`1×`) | `+0,154 R/mes` |
| `MDD` | `−6,04 R` |
| `Sharpe` diario (`1×` / `2×`) | **`+0,755`** / **`+0,439`** |
| `Sharpe` mensual (`IC90`) | **`+0,805`** (`[+0,33; +1,30]`) |
| `p_mes` unilateral | **`0,002`** |
| Años positivos / concentración del mejor año | **`15 / 21`** (`maxYr = 22,9 %`) |

*(Nota: reemplazando `IBS_CME_st1.5` fijo por la versión con retroceso límite `IBS_CME_lim025_st1.5` —que sola ya alcanza `Sh1x = 0,72`, `Sh2x = 0,50`, `p_mes = 0,005`— el desempeño en `DESC` sube aún más, pero como la condicionalidad `lim025` se descubrió mirando `DESC`, su confirmación real exige evaluación fuera de `DESC`.)*

---

## 5. Estado de gobernanza y próximo paso recomendado

- **Repositorio:** `edgelab/research/s2i_protocolo.py`, `tests/research/test_s2i_protocolo.py` y `config/modules.json` commiteados y pusheados en `feat/spiral-phase2-macro-intraday-20261220` (`fd3312a97`, `23 passed`, `48` módulos `0` problemas). `E:\EdgeLab-rev1206` limpio.
- **Próximo paso de máximo valor (para confirmar si la hipótesis de períodos cortos predecibles sobrevive OOS):**
  1. **Contraste limpio en `REP` (sin re-seleccionar):** probar como hipótesis única pre-registrada el **mecanismo causal de retroceso/caída previa** en dos familias distintas a la vez (`IBS_US CME_FULL` con límite `−0,25 ATR` vs entrada fija — diferencia pareada — y `C2_VZ LONDON` tras **Asia roja vs Asia verde** — contraste bilateral, donde la diferencia fue de `+0,98` puntos de Sharpe en `DESC`, algo jamás medido en `REP` de `C2VZ_GLOBEX`!).
  2. Si además querés probar `C2_VZ` con límite `−0,25 ATR` en `GLOBEX_FULL` (`18:05–09:30`) en `DESC` primero para ver si logra pasar `2×` costo y sumarse como **3.ª pata nocturna** a la canasta prop intradía, es 1 sola corrida rápida sobre `s2i_protocolo.py`.
