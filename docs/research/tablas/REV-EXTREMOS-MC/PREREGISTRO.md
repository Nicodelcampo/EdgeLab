# Pre-registro — REV-EXTREMOS-MC (2026-12-02)

- **Módulo:** `edgelab.research.reversion_extremos_mc` (`NOMBRE = "REV-EXTREMOS-MC"`)
- **Motivación:** Generalizar en tablas A5 (con `CONTROL` separado y regla de meseta monodireccional) la señal más limpia de la fábrica SQX (`F19 rev`, `NQ t=+2.32`, `pctl=1.0`), evitando fricción alta mediante stop amplio (`0.50 * ATR_d`) y objetivo `1.5 R`.
- **Definiciones (monodireccionales):** `REV_EXT_060`, `REV_EXT_085`, `REV_EXT_110` (cierre M5 con desplazamiento `>= 0.60 / 0.85 / 1.10 * ATR_d` desde `09:30 NY`, ventana `09:35–14:30 NY`, salida fin `15:55 NY`).
- **Controles pareados:** `CONT_EXT_060`, `CONT_EXT_085`, `CONT_EXT_110`.
- **Filtros propios (4):** `manana_ny`, `tarde_ny`, `vela_rechazo`, `ext_fuerte` (+ rasgos comunes VWAP).
- **Activos (desarrollo DESC/REP <= `2025-07-31`, holdout sellado intacto):** `M1NT8:NQ`, `M1NT8:ES`, `M1NT8:YM`, `M1NT8:GC`, `M1NT8:CL` (spread estimado K33 = 1 tick), `M1NT8:6E`.
- **Evaluación:** `analizar_tabla.py` con `Confianza V3` y métrica informativa `ops/mes` (`BAJA < 2`, `OK >= 2`, `ALTA >= 15`).
