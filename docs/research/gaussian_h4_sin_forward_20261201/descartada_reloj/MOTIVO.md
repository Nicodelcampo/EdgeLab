# Descartada: reloj equivocado en 5 de 8 mercados (2026-12-01)

Estado: DESCARTADA.
- **Qué pasó:** `ctx_csv` trató como EST+07 los 8 CSV de SQX. LIGHTCMDUSD, COPPERCMDUSD, GASCMDUSD, XAGUSD y USTBONDTRUSD están en **UTC**
  (`list_data detail=true`; ya lo decía `tools/sqx_reloj_est7.py`).
- **Efecto:** en esos 5 mercados la sesión cortaba a las 19:00–20:00 NY en vez de 17:00, y las velas H4 quedaban corridas 4–5 h.
- **Corrección:** zona horaria por símbolo (`UTC` en `tools/gaussian_h4_sin_forward.py`). Se re-corrieron los 5.
- **Veredicto:** no cambia (BAJA; C2 pasa, C1 no). Los números de este directorio no se citan.
