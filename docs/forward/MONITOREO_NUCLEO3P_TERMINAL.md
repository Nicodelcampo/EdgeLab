# Monitoreo `TERMINAL >= 2026-10-01` del Núcleo 3P (`IBS_US2 + TEMPORADA_INTL4 + CRIPTO_COMBO + DAX`)

Estado: VIGENTE — runner calibrado en desarrollo (`< 2026-10-01`) listo para correr sobre el dataset sellado en el notebook privado de Kaggle de Nico (`HOLDOUT-A4`).

## Cómo funciona (sin contaminación del agente)
1. **Calibración congelada (ya corrida localmente sobre `DESC+REP < 2026-10-01`):**
   - `python tools/forward_nucleo3p_eproceso.py calibrar`
   - Genera `docs/forward/CALIBRACION_NUCLEO3P_20261214.json` (`sd_diaria`, `cota_b`, `mu_util_x`, `dd_corte_x`) y la foto `docs/forward/FOTO_NUCLEO3P_202612.json`.
2. **Lectura en Kaggle privado (Nico / «Save version»):**
   - Adjunta tus datasets privados sellados (`edgelab-diario-sellado` y `edgelab-holdout-sellado` con `DEUIDXEUR` desde `2026-10-01`) y ejecuta:
     ```bash
     python tools/forward_nucleo3p_eproceso.py correr --hasta 20261213 --espejo /kaggle/input/edgelab-diario-sellado
     ```
   - La salida `docs/forward/EPROCESO_NUCLEO3P_<HASTA>.json` registra únicamente `n_dias`, `e_edge`, `e_futilidad`, `dd_x` y el estado (`EDGE / SIN_DECIDIR / SUSPENDER_FUTILIDAD / SUSPENDER_DRAWDOWN`), sin imprimir jamás precios ni retornos diarios del tramo sellado.
