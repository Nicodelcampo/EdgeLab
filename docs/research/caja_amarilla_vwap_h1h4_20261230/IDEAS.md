# Caja Amarilla Macro y VWAP Lejos en `H1 / H4` multiactivo — Pre-registro (`DESC` A5)

Estado: EXPLORACION (sólo `DESC` A5 `< 2026-10-01`; cero `REP`, cero `HOLDOUT`).
Frecuencia: `~3–15` ops/mes por activo en `H1`, `~1–5` ops/mes en `H4` (`swing_prop` / `intradia_prop` según horizonte).

## Cambio respecto a falla previa
En `M1` de `ES`, las zonas `LUX-IMB` con objetivo corto no superaron su placebo (`F-LUXIMB-RETROCESO-EN-SECUENCIA`). En `BANCO_IDEAS.md` quedaron abiertas dos hipótesis **en escala macro (`H1` y `H4`)** donde el recorrido por operación sí supera la fricción:
1. **`EL-CAJA-AMARILLA-MACRO`:** tras un impulso de `N = 6` barras cuyo rango supera `k · ATR20` (`k ∈ {2,0, 2,5}`), una barra posterior extiende fuera del extremo del impulso y **cierra de vuelta dentro** → entrar en contra (`lat = 1` apertura siguiente) hacia el **50 % del impulso**, con stop en el extremo de la extensión fallida + `0,25 · ATR20` y tope de `12` barras.
   - **Control exacto:** la misma expansión (`rango_N > k·ATR20`) que **no** hace la extensión fallida (entrar en contra directamente sin trampa) — sólo vale si la caja amarilla supera al control.
2. **`EL-VWAP-LEJOS`:** en `H1` (`RTH` / sesión diaria), cuando el precio está a **`>= 1,0` desvío estándar** (variante `>= 1,5 σ`) del **VWAP de la sesión/semana** y la barra cierra **apuntando de vuelta hacia el VWAP**, entrar hacia el VWAP (`lat = 1`), objetivo el VWAP, stop `1,5 · ATR20` o cierre de sesión/semana.
   - **Control exacto:** entradas en sentido opuesto (continuación lejos del VWAP) y splits `early / late` + `pares / impares`.

## Universo y costos canónicos (`edgelab-dukascopy-m1-20261222`, `2016–2026-09` `DESC`)
- `USA500` (`4 pb RT`), `USATECH` (`4 pb RT`), `USA30` (`4 pb RT`), `XAUUSD` (`4 pb RT`), `WTI` (`6 pb RT`), `EURUSD` (`2 pb RT`).
- Vara: `t >= 2,5` por operación (`K85` agrupado por sesión), supera al control, positivo en `early (2016–2021)` y `late (2022–2026)`, positivo en meses pares e impares, y `net_bps > 0` con costos `2×`.
