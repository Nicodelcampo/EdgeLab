# Control: la misma prima con el índice de volatilidad de cada mercado (2026-12-21)

Estado: EXPLORACION (sólo DESC; nada confirmado). Medido con `python -m edgelab explorar prima_iv_sesion_20261221`; tabla en `TABLA.md`.

- **Qué se miró:** 16 variantes (5 quintiles de la prima con VIX, VXN, VXD o RVX, sus dos partes por separado y NQ solo × 2 ventanas), 2008–2026.
- **Resultado flojo:** el quintil alto deja +0,016 R (p 0,36) y NQ solo +0,044 R (p 0,16). No hay gradiente: el cuarto quintil rinde más que el quinto.
- **Las partes no alcanzan:** ni la implícita alta sola ni la realizada baja sola pagan.
- **Límite del control:** la varianza se calcula con los cierres de los bloques DESC, así que pierde el arranque de cada bloque y el percentil salta huecos. En los mismos días y con la varianza de QQQ, el VXN da +22,8 pb contra +26,2 pb de la señal original.
