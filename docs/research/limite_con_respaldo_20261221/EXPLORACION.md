# Límite con respaldo a mercado: Ideas 60, 57 (+ IV_NASDAQ) y 50 (DESC)

Estado: EXPLORACION (sólo DESC, 31 variantes, sin abrir REP ni HOLDOUT).

Probamos el nuevo modo `limite_con_respaldo` en `edgelab/sdk/fichas.py` (llenado estricto al atravesar, comisión pura en límites cuando `costo_limite="comision"`, respaldo a mercado en hora fija y partición `peso_inicial` / `peso_respaldo`).

## Resultado por idea

| Idea | Mejor variante mercado fijo | Mejor variante límite + respaldo | Tasa llenado | Neto base en NO llenadas | Neto respaldo en NO llenadas | Lectura |
|---|---|---|---:|---:|---:|---|
| 60 (`TESOROS_FIN_MES`, `ZN/ZB`) | `+0,024 R` (sin stop, Sh 0,11); `−0,072 R` (stop 1,0) | `−0,093 R` (puro, com.); `−0,122 R` (resp. 13:00, com.) | 68,5% | **+0,870 R** | −0,037 R | **NO_REPETIR**: selección adversa fuerte |
| 57 (`C2_VZ`, `ES/NQ/YM/RTY`) | **+0,046 R** (18:05–16:35, stop 1,0, Sh 0,56, p 0,046) | `+0,026 R` (com., Sh 0,34); `+0,018 R` (base, Sh 0,23) | 74,9% | **+0,647 R** | +0,454 R | **Empeora** el mercado fijo |
| 57 (`IV_NASDAQ`, `ES/NQ/YM/RTY`) | `−0,011 R` (stop 1,0); `−0,027 R` (sin stop) | `−0,024 R` (com.); `−0,034 R` (base) | 84,9% | **+1,052 R** | +0,724 R | **NO_REPETIR** (`medida="pendiente"` por defecto) |
| 50 (`IBS10`, `09:30–15:55`) | **+0,075 R** (sin stop, Sh 0,55, `+0,106 R/mes`); `+0,022 R` (stop 1,0) | `+0,070 R` (puro, Sh 0,52); `+0,050 R` (resp. 12:00 100%, com., Sh 0,44; base `+0,035 R`) | 73,3% | **+0,710 R** | +0,074 R | **Rescata el stop 1,0**, no supera `09:30` sin stop |

## Hallazgo transversal

En **las 4 señales**, las órdenes límite que no se llenan son sistemáticamente los mejores días (`+0,65` a `+1,05 R` entrando a mercado al inicio). Esperar un retroceso de `0,15–0,25 ATR` cede esa deriva; ni siquiera pagando sólo comisión en los límites compensa la selección adversa. En `ID50`, la caída al añadir `stop 1,0 ATR` (`+0,075 → +0,022 R`) se rescata parcialmente con límite (`+0,050 R` con comisión pura, `+0,035 R` con costo base), pero desde `2022` todas las variantes límite quedan negativas (`−0,012` a `−0,036 R`).

Detalle completo en [TABLA.md](TABLA.md), [MEDIDAS.json](MEDIDAS.json) y [DIAGNOSTICO.json](DIAGNOSTICO.json).

Nota: `IV_NASDAQ` aquí probó la configuración por defecto (`medida="pendiente"`), distinta de `F-PRIMA-NASDAQ-SESION` (`medida="prima"`).

Aporte al referente: documenta con datos la selección adversa de las entradas límite en las 4 señales macro probadas; cierra ID60 e ID57 en DESC sin gastar REP y separa stop vs respaldo en ID50.
