# Estado y Handover — `MOTOR_BUILDER` (Task F)

**Última actualización:** `2026-12-05 19:30 -03:00`  
**Rama local:** `fabrica-sqx-local` → push a `origin/claude/vibrant-clarke-s9z6e2` (PR `#203`)  
**Pre-registro:** [PREREGISTRO.md](PREREGISTRO.md)

## 1. Qué se está corriendo

Validación del motor `BUILDER_V2` de StrategyQuant X (`IS 2003-06-01..2008-12-31`, `OOS 2009-01-01..2011-12-30`, `objetivo_candidatas=20000`, Top-200 por `Sharpe Ratio (OOS)`) + Retest sobre el símbolo **real** (`2003-06-01..2026-09-29`, `H1`, `1.0` lot fijo, `0` costos) comparando:
- `1` corrida real (`BUILDER_V2_REAL`)
- `20` corridas nulas (`semanas` / `bloques`)

Instrumentos: `EURUSD`, `USDJPY`, `XAUUSD`.

## 2. Proceso autónomo en ejecución (Windows)

Corre de forma independiente en segundo plano (via `Win32_Process`, sin depender de Antigravity):
- Script: `C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\correr_noche_motor_builder.py`
- Launcher: `C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\lanzar_noche.cmd`
- Logs:
  - `C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\noche_motor.log`
  - `C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\noche_motor.err`

Para chequear estado desde PowerShell:
```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*correr_noche_motor_builder*' } | Select-Object ProcessId, CreationDate
Get-Content "C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\noche_motor.log" -Tail 20
```

## 3. Avance actual

- **`EURUSD`: 21/21 completo** (`BUILDER_V2_REAL`, `b1..b5`, `s6..s20` — `200/200` `.sqx` y CSVs cada una + `manifest_EURUSD.json`). **Ya commiteado y pusheado.**
- **`USDJPY`: 14/21 completo** (`BUILDER_V2_REAL`, `s1..s13` completas; `s14` terminó build y está retesteando). Sigue corriendo localmente (aún sin commitear).
- **`XAUUSD`: 0/21** (arranca automáticamente al terminar `USDJPY`).

## 4. Próximos pasos para Claude local

1. **No inspeccionar resultados `2012+` antes de tiempo** (mantener ciego `REP` hasta completar los 3 instrumentos).
2. Cuando `USDJPY` llegue a `21/21` (y luego `XAUUSD` a `21/21`), commitear `sqx/fabrica/motor_builder/{sqx,trades}/<INST>/` y `manifest_<INST>.json`.
3. Una vez completos `EURUSD`, `USDJPY` y `XAUUSD`, ejecutar el análisis `REP` Fisher único pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (respetando `HOLDOUT >= 2026-10-01`).
