Estado: HISTORICO (copia de un informe de antigravity; números sin volver a correr; original en MANIFIESTO.json)

# Ola Autónoma: Ticks reales `ES/NQ` (`relevo_intra`) + Canasta CBOE + Cripto `DESC` (2026-12-20)

> [!NOTE]
> Cero escrituras en `E:\EdgeLab-rev1206` ni en los worktrees de Astra. Cero lecturas de `REP`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`.
> - Ola 1: [auditoria_relevo_ticks_es_nq_target_free.json](auditoria_relevo_ticks_es_nq_target_free.json)
> - Ola 2: [triage_desc_cboe_canasta_y_cripto_20261220.json](triage_desc_cboe_canasta_y_cripto_20261220.json)

---

## 1. Ola 1 — `relevo_intra.py` sobre ticks reales Level-1 `ES/NQ` (100 % *target-free*)

- **Muestra:** `27` días `DESC` simultáneos (`2026-07-01 .. 2026-07-31`, `ES_09-26` + `NQ_09-26`) → **`13` sesiones completas válidas** (`12.938` minutos sincronizados, **`91.37 %`** de cobertura).
- **Spreads medianos observados (julio 2026):** `ES = 1.0 tick`, **`NQ = 6.0 ticks`**.
- **Proxies L1 declarados** *(los `.Last.utc.txt` no traen profundidad DOM L2)*: `1/spread` y `volumen`.
- **Resultado idéntico en las 4 corridas (`NQ→ES` y `ES→NQ`, ambos proxies):**
  - `base`: **`5`** eventos en sesión completa (`0.38/día`), **`2`** en RTH (`0.15/día`).
  - `demora`: **`0`** · `rechazo`: **`0`**.
- **Conclusión para Astra:** `ES ↔ NQ` a 1 minuto no tiene masa crítica hoy; conviene migrar el foco de `relevo_intra.py` a **`NQ → YM` (`2.27 ev/ses`)**, **`NQ → RTY` (`2.20 ev/ses`)** y **`ZN → ZB` (`2.06 ev/ses`)**.

---

## 2. Ola 2A — Canasta de estrés CBOE (`DESC`, `144` meses, K61/K68)

| Pata | `n` | `ops/mes` | `R/op` neto | Sharpe mensual | `p` signo | `Ret/MDD` | Estado |
|---|---:|---:|---:|---:|---:|---:|---|
| **`ID08`** (`ratio_9d_vix >1.10 → <1.00`, `4d`) | `100` | `0.69` | **`+0.2673`** | `0.382` | **`0.0133`** | **`2.11`** | **4/4 índices positivos** (baja frecuencia sola) |
| **`ID10`** (`VVIX > 115` + `slope_3m_6m < 0`, `5d`) | `58` | `0.40` | **`+0.3453`** | `0.254` | `0.1296` | `1.37` | **2/2 bonos positivos** (`corr = 0.00` con `ID08`) |
| `ID33` (`VIX` 3d seguidos `>= +20%`) | `264` | `1.83` | `-0.0582` | `-0.084` | `0.7043` | `-0.31` | **Descartar** (empeora la canasta) |
| `ID38` (`SKEW` cae `>= 10 pts` desde `>= 135`) | `150` | `1.04` | `-0.1132` | `-0.117` | `0.7608` | `-0.36` | **Descartar** (empeora la canasta) |
| `CANASTA_CBOE_4PATAS` | `572` | `3.97` | `+0.0252` | `0.109` | `0.3667` | `0.61` | Arrastrada por `ID33`/`ID38` (`corr vs IBS_US2 = 0.128`) |

---

## 3. Ola 2B — Triage `DESC` de 3 ideas Cripto (`221` pares PIT 4H, `39` meses `DESC`, funding real 8h/1d)

| Idea | `ops/mes` / rebal | Funding anual | `0 bps` (`Sh` / `p`) | **`10 bps`** (`Sh` / `p`) | **`40 bps`** (`Sh` / `p`) | Lectura |
|---|---:|---:|---:|---:|---:|---|
| **`ID17_LIQUIDEZ_USD_7D_XS_DB`** (`log(qvol_7d/qvol_30d) * signo(ret_7d)`, 100% MN, `TO 69.8x/a`) | `163 sem.` | **`+9.80 %`** | **`1.431`** (`p=0.0070`) · `+66.99%/a` | **`1.287`** (`p=0.0129`) · `+60.24%/a` | **`0.856`** (`p=0.0642`) · `+39.99%/a` | **HALLAZGO PRINCIPAL DE ESTA OLA** *(auditar sesgos/correlación antes de REP)* |
| **`ID16_COMPRESION_RUPTURA_TOP100`** (`ATR5/ATR30 < 0.50` + ruptura `20d`, `7d`) | `2.92/m` (`114` ops) | incl. | `0.765` (`p=0.0861`) · `+3.91%/op` | **`0.747`** (`p=0.0910`) · `+3.81%/op` | **`0.692`** (`p=0.1071`) · `+3.51%/op` | Pista resistente al costo (`+4.20%` bruto/op) |
| `ID45_LOTERIA_MAX3_4H_XS_DB` (`corto MAX3`, 100% MN) | `160 sem.` | `-5.87 %` | `-0.414` | `-0.523` | `-0.849` | **Descartar** (negativa en todos los costos) |

---

## 4. Próxima ejecución automática (timer 30 min)

Al dispararse el timer, sin esperar confirmación manual:
1. Revisar avance de `calib2` de Astra ([ESTADO.md](ESTADO.md)) y nuevos commits en `origin/foundation/f0b-compatibility-probe`.
2. Hacer **auditoría forense completa (`DESC`-only)** sobre **`ID17_LIQUIDEZ_USD_7D_XS_DB`**:
   - invariancia causal bit-a-bit por prefijo,
   - exclusión estricta de acciones tokenizadas y verificación de pares listados en Bybit (HyroTrader),
   - desglose año a año (`2021..2026`) y sensibilidad al **signo opuesto / volumen solo / momentum `7d` solo** (para saber si la expansión `qvol_7d/qvol_30d` agrega sobre `XSMOM_7D` puro!),
   - correlación diaria contra `CRIPTO_COMBO` y `XS_TAKER_FLOW_7D_DB`.
