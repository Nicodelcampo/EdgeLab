# MINI_BUILDER_BLOQUES_NATIVOS: resultado (2026-12-05)

Estado: RESULTADO — EF2. Calibración del constructor en los meses DESC de A5. REP, HOLDOUT A5 y TERMINAL no se leyeron.
- Pre-registro: `PREREGISTRO.md`, con 3 pruebas en el registro global.
- Módulo: `tools/mini_builder_paridad_placebo_20261205.py`.
- Datos crudos: `RESULTADO.json`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

## Veredicto
Ejecución de todas las pruebas: largo, stop de 2 ATR, una sesión, fricción canónica. Se compara contra un placebo de sesiones al azar en la
barra de cierre.

| Gatillo | p_Fisher (5 índices) | BH q 0,10 | Exceso medio sobre el placebo (R/op) | Índices con exceso > 0 | Veredicto |
|---|---|---|---|---|---|
| `GAT_IBS_DIARIO_LONG` (IBS < 0,20) | 0,014 | pasa | +0,059 | 4/5 | **SUPERA_PLACEBO** |
| `GAT_REV_DIA_DIARIO_LONG` (2 sesiones negativas, z ≤ −1) | 0,90 | no | −0,036 | 1/5 | NO_SUPERA_PLACEBO |
| `GAT_TOM_DIARIO_LONG` | 0,99 | no | −0,105 | 1/5 | NO_SUPERA_PLACEBO (bloque mal especificado, ver abajo) |

IBS por índice:

| Índice | R/op real | Placebo | p |
|---|---|---|---|
| ES | +0,077 | −0,036 | 0,023 |
| NQ | +0,090 | +0,032 | 0,15 |
| YM | +0,071 | −0,035 | 0,021 |
| RTY (desde 2017, 248 ops) | −0,017 | −0,039 | 0,39 |
| EMD | −0,051 | −0,046 | 0,52 |

- El bloque reproduce el efecto conocido (Carril 2) en los tres índices grandes. No lo reproduce en EMD y en RTY es débil.
- El R/op neto de IBS sola, sin filtro, es chico: +0,07 a +0,09 en ES, NQ y YM.
- Los meses DESC se solapan con los del desarrollo de Carril 2, así que esto no es evidencia nueva de un edge.

## Causa raíz de los dos que no superan
- **TOM, mal especificado.** Dispara en todas las sesiones de cierre a las que les quedan 3 días hábiles (123 de 123 en ES; por ejemplo el
  2008-02-27) y sale a la sesión siguiente. Así mide el día −2 del mes, que queda **fuera** de la ventana documentada del cambio de mes
  (del último día hábil al tercero del mes siguiente). Hereda la definición de `GAT_REBALANCEO_TOM_LONG` de v1 («últimos días hábiles»),
  que nadie había contrastado con el mecanismo. El exceso negativo (−0,11 a −0,15 R/op en ES, NQ, YM y EMD) coincide con la debilidad
  de los días previos al cambio de mes que describe la literatura.
  - El efecto de fin de mes no queda refutado. Este bloque no lo midió.
  - Corregirlo es una versión nueva, pre-registrada aparte: entrar al cierre del penúltimo día hábil y mantener hasta el tercer día del
    mes siguiente, con una salida de varias sesiones y su placebo.
- **Racha negativa.** Tiene potencia moderada (≈ 180 ops por índice, 800 en total) y el exceso es negativo en 4 de 5, así que no es un nulo por falta de N. Con esta
  definición (2 sesiones, z ≤ −1, una sesión de tenencia) no agrega nada al IBS. Coincide con F-REVERSION-CORTA-APAGADA-2018 en la parte
  reciente: los años positivos son 9/18 en ES y 7/18 en NQ.

Diagnóstico de grilla: sin grilla, con 1 juego de parámetros por gatillo fijado antes de correr. Operaciones por índice: IBS 248–516,
racha 72–190, TOM 57–123 (`RESULTADO.json`, campos `n` y `ops_mes`). El R/op incondicional al cierre (placebo de todas las sesiones) va
de −0,05 a +0,03.
Episodios: el R por año de cada gatillo e índice está en `RESULTADO.json` (`R_por_anio`). Años positivos de IBS: ES 9/18, NQ 11/18,
YM 12/18. El efecto de IBS no se concentra en un solo año, pero tampoco es estable año a año.

## Qué cambia
- `GAT_IBS_DIARIO_LONG` queda habilitado para el motor en ES, NQ y YM.
- `GAT_TOM_DIARIO_LONG` **no** se usa hasta corregirlo.
- `GAT_REV_DIA_DIARIO_LONG` no se usa con esta definición.
- El motor no vuelve a correr con el catálogo v2 completo: dos de sus tres bloques nuevos no calibran.

Aporte al referente: el constructor recupera un bloque que mide bien un efecto real (IBS en índices grandes). Además se encontró que
su fin de mes nunca midió el mecanismo de fin de mes, lo que explica en parte por qué el motor elegía ruido en ES.
