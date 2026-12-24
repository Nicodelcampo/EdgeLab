Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Ola 6 — Lectura única en `REP` (`LibroLord`, `m = 2`): caída previa y canasta prop intradía `S2I`

Fecha: `2026-12-20` · Campaña cerrada: [RESULTADO.md](RESULTADO.md) · Universo completo (`ES, NQ, YM, RTY`, sin podar activos), roll ajustado `K68`, `R` sobre `ATR20`, flat `< 16:40 ET`, `0` lectura de `HOLDOUT`/`TERMINAL`.

---

## 1. Veredicto formal en `REP` (`42` meses A5, `LibroLord`, `m = 2`)

- **Decisión `LibroLord` (`t = 1`, `nivel = 0,01094`):** **`PISTA_VIVA_REP_SIN_POTENCIA`** (`p_simes = 0,098`, `rechazo = false`).
- **Separación quirúrgica entre lo que sobrevive fuera de `DESC` y lo que era ruido de condicionamiento:**

| Prueba / Diagnóstico | `DESC` (`144` m) `1×` / `2×` (`Sh 1×` / `2×`) | `REP` (`42` m) `1×` / `2×` (`Sh 1×` / `2×`) | `REP` `p` / Activos | Conclusión |
| --- | ---: | ---: | --- | --- |
| **P1: `IBS_US CME_FULL` (`18:05–15:55`) límite `−0,25 ATR`, `1,5 ATR`** | `+0,0855` / `+0,0594` (`0,72` / `0,50`) | **`+0,1061` / `+0,0812`** (**`0,84` / `0,65`**) | `p_m = 0,049`, **`p_pl = 0,005`**, `3/4` | Positiva y robusta a `2×`, pero `p_simes = 0,098` en `LibroLord` |
| Ref P1: **`IBS_US CME_FULL` FIJO (`18:05–15:55`, `1,5 ATR`)** | `+0,0605` / `+0,0341` (`0,55` / `0,31`) | **`+0,1110` / `+0,0884`** (**`0,91` / `0,73`**) | `p_m = 0,074`, **`4/4` activos** | **Supera a `lim025` en `REP`** (`delta = −2,13 R`, `p = 0,77`); `lim025` recorta `MDD` a la mitad |
| **P2: `C2_VZ LONDON` (`03:00–08:20`, `1,0 ATR`) `Asia roja − verde`** | `Sh +0,51` vs `−0,47` (`delta = +0,027 R`) | **`Sh −0,23` vs `−0,25`** (`delta = +0,005 R`) | **`p = 0,4286`**, `1/4` | **Refutada en `REP` → `NO_REPETIR`** |
| Sec: **`PRE_FOMC_CME` (`18:05–13:55`, `1,5 ATR`, `ES/NQ/YM`)** | `+0,0849` / `+0,0509` (`0,59` / `0,36`) | `+0,0450` / `+0,0134` (`0,43` / `0,13`) | `p_m = 0,205`, **`3/3` activos** | Sostiene signo `1×` y `2×` en los 3 índices |
| Sec: `PRE_FOMC` **víspera roja vs verde** (`n = 29` vs `34` `REP`) | `+0,1139` vs `+0,0379` | **`+0,1975` (`Sh 1,06`) vs `−0,0811` (`Sh −0,62`)** | descriptivo | **Se amplifica en `REP`** (baja frecuencia: seguimiento en forward) |
| **Canasta `2P` prop intradía (`IBS_LIM025 + PRE_FOMC`)** | `+23,12 R` / `+15,29 R` (**`0,92` / `0,62`**) | **`+5,88 R` / `+4,00 R`** (**`0,94` / `0,64`**) | **`p_m = 0,039`**, `MDD −2,59 R`, `corr 0,014` | **Réplica casi idéntica `DESC → REP`, mínimo `MDD`** |
| **Canasta `2P` prop intradía (`IBS_FIJO + PRE_FOMC`)** | `+22,15 R` / `+12,79 R` (`0,76` / `0,44`) | **`+8,02 R` / `+5,85 R`** (**`1,00` / `0,73`**) | `p_m = 0,056`, `MDD −4,67 R`, `corr 0,004` | **Mayor `R` total y `14/21` años+ (`4/5` en `2022–2026`)** |

---

## 2. Qué aprendimos realmente sobre tu hipótesis de períodos cortos predecibles

1. **Dónde falló el filtro condicional:** en **`C2_VZ`**, ni el retroceso límite (`lim025/050` en `DESC`) ni el estado de Asia (`Asia roja` en `REP`: `p = 0,429`) rescatan una ventaja intradía robusta a `2×` costos. Queda registrada como **`NO_REPETIR`** (`F-S2I-C2VZ-LONDON-ASIA-ROJA-NO`).
2. **Dónde el retroceso cambió el perfil de riesgo (no el retorno total):** en **`IBS_US CME_FULL`**, esperar `−0,25 ATR` **no venció a la entrada fija en `R` total en `REP` (`−2,13 R`, `p = 0,77`)**, pero **cortó casi a la mitad el drawdown (`MDD −2,59 R` vs `−4,67 R`)** manteniendo `Sh = 0,94` (`2× = 0,64`, `IC90 [+0,04; +1,91]`) en la canasta `2P`.
3. **Dónde el filtro condicional SÍ replicó direccionalmente:** en **`PRE_FOMC_CME` (`18:05–13:55`)**, la víspera roja pasó de `+0,114 R` (`DESC`) a **`+0,198 R` (`Sh 1,06`, `2× = +0,166 R`, `REP`)**, mientras la víspera verde cayó a **`−0,081 R` (`Sh −0,62`)**. Con `n = 29` es solo pista para forward, no confirmación formal.
4. **El verdadero ganador operable en prop intradía (sin cherry-picking de activos):**
   - **Canasta `2P` `S2I` (`IBS_US CME_FULL 18:05–15:55` en `ES/NQ/YM/RTY` + `PRE_FOMC_CME 18:05–13:55` en `ES/NQ/YM`, stop protector `1,5 × ATR20`, 100 % flat antes de `16:40 ET`):**
   - Sostiene **`Sh_d 1× = 0,94–1,00`** y **`Sh_d 2× = 0,64–0,73`** en **`42` meses `REP`** con **`corr = 0,004–0,014`**.
   - **Nota honesta:** no se declara "edge promovido" porque las fechas `REP` de `IBS` y `PRE_FOMC` ya existían en el historial del proyecto y `LibroLord` quedó en `p_simes = 0,098`; el camino limpio es **congelar ambas versiones (`FIJO` y `LIM025`) en forward en papel**.
