# Cartera débil del lote 7: lectores del forward listos, congelado pendiente de la fuente de futuros (2026-12-12)

Estado: PROPUESTA — la cartera se congela una sola vez (`cartera_debil_uso.congelar`), y el archivo lo comparte todo el forward.

## Qué hay
- Cartera con DESC+REP (`RESULTADO_LOTE7_REP_cartera.json`, filas que operan): IBS__ES peso 0,25, IBS__RTY 0,094 y
  TEMPORADA_RESULTADOS__RTY 0,0075.
- Lectores del forward en `edgelab/generador_prior/forward_ideas_baratas.py`: `ibs_es`, `ibs_rty` y `temporada_rty`, con la firma
  `funcion(F, desde, hasta)` que pide `congelar`; `celdas_congelar()` devuelve su argumento `celdas` (pre-registro
  `PREREGISTRO.md`, contado como IDEAS_BARATAS_T1).
- `tests/research/test_forward_ideas_baratas.py` comprueba que la regla es la misma que corrió en Kaggle (ejecuta el texto del lote
  sobre velas sintéticas con un cambio de contrato) y que una fila publicada no cambia cuando llegan más días.

## Qué falta y de quién es
1. **Fuente de futuros en el forward.** `tools/forward_eproceso.py` arma `Fuentes` con ETF y FX de Yahoo, y su diario no trae
   futuros (desviación ya declarada ahí para las patas CME de la fábrica de primas). Las tres celdas necesitan velas M1 de ES y RTY con
   el contrato (`F.m1_futuro(simbolo)`). Esos ticks existen en otro dataset: el de ticks del forward que arma el logger de NT8 en la PC
   (`tools/nt8_sellado_diario.py`, instrumentos NQ, ES, YM, GC, RTY) y que leen los kernels de la cartera (`edgelab/cartera/motor_kaggle.py`).
   Falta que las `Fuentes` del forward lean ese dataset y lo pasen a M1 (`analizador.barras_de_ticks`). Es de la línea del forward
   (PR 221 y rama `claude/forward-eproceso-motor-20270101`). Reemplazar los futuros por ETF cambiaría la regla medida y pediría otro
   pre-registro, así que no se hace. Sin esa fuente cada celda sale como ERROR_DATOS con el motivo FALTA_FUENTE_FUTUROS y no frena al resto.
2. **Congelar `CARTERA_DEBIL.json`.** Se escribe una vez, antes de empezar a vigilar, con las celdas de todas las líneas que lleguen a
   tiempo; congelarla desde acá dejaría afuera a las demás. Llamada propuesta:
   `congelar(filas_que_operan, forward_ideas_baratas.celdas_congelar(), creada="2026-12-12")`.

## Decisiones declaradas
- Empalme por cambio de contrato (salto = apertura nueva − cierre previo), no por la heurística de `roll_nt8`: el diario del forward
  trae el contrato de cada tick, así que el cambio se ve directo. K68 igual: ninguna ventana con empalme se opera.
- Calentamiento: el ATR20 usa sólo sesiones del forward, así que las primeras ~15 no operan.
- Fricción: la canónica de `edgelab.costos` con los estimados declarados del pre-registro (K33), la misma del lote 6/7.

Justificación económica: la de cada celda en `PREREGISTRO.md` (provisión de liquidez al cierre tras una sesión vendedora; prima por
cargar el riesgo de los anuncios de resultados).
Cómo podría refutarse: el freno por celda del forward (`cartera_debil_uso.vigilar_celda`, cotas congeladas piso y techo).
