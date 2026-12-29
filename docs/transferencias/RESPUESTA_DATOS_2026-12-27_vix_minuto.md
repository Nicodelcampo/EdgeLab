# Respuesta de datos: VIX minuto a minuto, del agente local a la nube (2026-12-27)

Estado: RESPUESTA COMPLETA (responde a `docs/transferencias/PEDIDO_DATOS_2026-12-27_vix_minuto.md`).
Rama: `transferencias/datos-vix-flujo60s-20261227` (base `claude/vibrant-clarke-s9z6e2`).

## 1. Dataset privado publicado en Kaggle
- **Ref:** `nicolasbuttaro/edgelab-vix-m1-20261227` (**privado**, estado `ready`).
- **Corte estricto:** `< 2026-10-01T00:00:00Z` (ningún dato desde `2026-10-01`).
- **Archivos incluidos:**
  - `VOLIDX_M1.parquet`: `398,790` filas, `2022-10-06T00:00:00Z` .. `2026-09-30T20:44:00Z`, `6,068,218` bytes, `sha256: 3215e88e9487e3d5d4a9fb716e65f520f4b1f4841001ef31fd68ca4a8ec89309`.
  - `MANIFIESTO.json`: metadatos, hash y control de salto de reloj NY `09:30`.
- **Columnas:** `ts` (UTC tz-aware, inicio de vela M1), `open`, `high`, `low`, `close` (bid), `volume` (`bid_vol` float32), `ask_close`.

## 2. Fuente, qué no estuvo disponible y conversión horaria
- **Qué había local:** no había histórico M1 de futuros `VX` ni `VXM` en esta PC.
- **Fuente descargada (orden 2 del pedido):** Dukascopy JForex `VOL.IDX/USD` M1 bid+ask.
- **Inicio real en Dukascopy:** el histórico de `VOL.IDX/USD` en Dukascopy arranca el `2022-10-05` (~4 años disponibles; cumple el mínimo de 2 años).
- **Conversión de hora:** Dukascopy entrega `epoch seconds` en **UTC** al inicio del minuto; se convirtió a `ts` UTC tz-aware sin desplazar ni rellenar minutos vacíos.
- **Nota de escala (pre-holdout `2025-01..2026-09`, `n=437`):** correlación diaria contra CBOE `vix_close` = `0.9623`, diferencia mediana `+0.89 pts` (CFD sobre volatilidad).

## 3. Control obligatorio de reloj NY `09:30` (verano DST vs invierno EST)
Comparación entre `09:25–09:29 NY` y `09:30–09:34 NY`:

| Estación | `n` pre | `n` apertura | Rango medio pre | Rango medio apertura | Ratio rango | Ratio volumen |
|---|---:|---:|---:|---:|---:|---:|
| Verano (`DST/EDT`) | 1,254 | 2,319 | 0.0458 | 0.0696 | **1.520×** | **1.490×** |
| Invierno (`EST`) | 571 | 1,181 | 0.0321 | 0.0570 | **1.778×** | **1.675×** |

Ambos saltos ocurren de forma nítida a las `09:30 NY` tanto en verano como en invierno.

## 4. Pista exploratoria rápida en DESC (`< 2026-10-01`, no confirmada)
Como chequeo rápido de señal (`a5_bloque == "DESC"`, `2022-10-06..2026-09-30`, **sin tocar REP ni HOLDOUT**): cuando el VIX M1 se mueve en sentido **opuesto** al índice en los primeros 15 o 30 minutos (*confirma*), la continuación al cierre `15:55 NY` rinde bastante más que cuando se mueve en el mismo sentido (*desmiente*):
- **NQ 15m (`n=469`):** confirma `+37.51 pts` (`t=2.94`, `n=295`) vs desmiente `+13.47 pts` (`t=0.95`, `n=174`).
- **ES 15m (`n=468`):** confirma `+5.76 pts` (`t=2.10`, `n=311`) vs desmiente `+0.30 pts` (`t=0.09`, `n=157`).
- **ES 30m (`n=468`):** confirma `+4.35 pts` (`t=1.69`, `n=338`) vs desmiente `-3.67 pts` (`t=-1.23`, `n=130`).

Queda listo para pruebas formales en `DESC` desde la nube (sin tocar el dataset local).
