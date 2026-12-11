# FORWARD-REVERSION-INDICES: reversión corta diaria en índices (Connors), sólo en forward con e-proceso (pre-registro, 2026-12-11)

Estado: PRE-REGISTRO. Decidido por Claude según el referente, por delegación de Nico del 2026-12-11 («la idea es que no tenga que
tomar esas decisiones sino que llegues a la conclusion de las mismas a través de entender el proyecto y sus necesidades»), a pedido del
hilo del generador, ronda 2 (PR 211, `docs/research/generador_ronda2_20261211/RONDA2.md` y `EVALUADOR_NULLIUS.md`: «La reversión corta
diaria en índices va al forward como una hipótesis de familia con canasta»). Usa las mismas cotas, umbrales y corte de drawdown que
Nico firmó para `forward_eproceso_20261211` («si firmá»); no agrega ningún parámetro de lectura nuevo. Falta, en este orden: (1) la
calibración de esta pata en `forward_eproceso_20261211/CALIBRACION.json` (sólo DESC+REP, < 2026-10-01); (2) `python
tools/registro_global.py preregistrado forward_reversion_indices_20261211 FORWARD_REVERSION_INDICES 1
docs/research/forward_reversion_indices_20261211/PREREGISTRO.md` y commit; (3) recién ahí `forward_eproceso.correr` calcula la pata
(sin el paso 2 la informa NO_REGISTRADA y no la calcula: K51 por pre-registro).
Paso 1 hecho el 2026-12-11, después de congelar esta especificación (commit `7ea02551`): `CALIBRACION.json` sha256
`cfefff1eaf36753f59ebdca88dfc5a2a05004feddfbc3bd0bc55cc8570375426`. Dato de la calibración que no cambia nada de lo de arriba: en
DESC+REP, esta canasta sin fin de semana tiene Sharpe 0,03 (coherente con la pista: «con cierre del viernes cae»). Se registra igual,
porque cambiar la hipótesis después de ver el desarrollo sería elegir con datos ya mirados; el forward decide, y la futilidad del
e-proceso la saca si no hay nada.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Etapa EF5 (forward). Familia nueva `FORWARD_REVERSION_INDICES`. Pruebas: 1 (una hipótesis de familia: la canasta; las variantes y los
  activos no se leen por separado). Lee los diarios ≥ 2026-10-01 sólo a través del runner pre-registrado de HOLDOUT-A4
  (`tools/forward_eproceso.py`, el mismo de `forward_eproceso_20261211`).
- Herramientas: `tools/forward_eproceso.py` (`senal_reversion`, `pata_reversion_indices`, pata `IDX_REVERSION_CORTA`) sobre la misma
  fuente diaria sellada (`tools/forward_diario_sellado.py`) y los mismos datos de desarrollo reconstruidos en Kaggle.
Cambio respecto a falla previa: la familia ya se miró en 2012 → 2026-09 sobre futuros (`F-CONNORS-INDICES-SQX`, PISTA_VIVA: Buy dips ES
A +0,28 R, B +0,31; Double 7 NQ A +0,22, B +0,12; no sobrevive BH sobre 136; buena parte vive en el fin de semana). Una copia en esos datos
no confirmaría nada: la única confirmación posible es con días no mirados. Por eso no hay grilla, ni selección, ni réplica en desarrollo:
la calibración usa el desarrollo sólo para σ, cotas y drawdown, nunca para elegir.

## Qué se mide (decidido antes de mirar)
Una pata, `IDX_REVERSION_CORTA`, serie diaria en exceso de caja desde 2026-10-01:
- Canasta: SPY y QQQ (precio ajustado de desarrollo hasta 2026-09-30 y retorno total del diario sellado encadenado, igual que las demás
  patas). Dos variantes de Connors prespecificadas por activo, peso 1/4 cada combinación (exposición máxima 1):
  1. **DOBLE7**: al cierre, cierre > SMA200 y cierre = mínimo de 7 cierres → entra; sale al cierre cuando el cierre = máximo de 7 cierres.
  2. **RSI2**: al cierre, cierre > SMA200 y RSI(2) de Wilder < 10 → entra; sale al cierre cuando el cierre > SMA5.
- Sin fin de semana (pedido de Nico, `sqx_catalogo_20261117/RESULTADO.md`): plano al cierre del último día hábil de cada semana; esa
  salida cierra la operación y volver a entrar exige una señal nueva.
- Sólo cierres (no usa o/h/l: el OHLC incoherente del FX no la toca). Posición tomada al cierre de t, retorno de t+1. Costo 2 pb por lado
  sobre el cambio de exposición. Exceso de caja: r − p·rf (rf como en las demás patas).
- Desviaciones declaradas respecto de la pista: ETF en lugar de futuros (ES, NQ, YM, RTY), porque la fuente diaria sellada es Yahoo; YM y
  RTY quedan afuera porque el mapa de potencia de la ronda 2 mide N efectivo 1,28 en la canasta de Equity_US (sumarlos casi no agrega
  potencia) y no están en el diario sellado. Buy dips (orden límite intradía) queda afuera: necesita o/h/l y su efecto vive en el fin de
  semana. Las reglas de Nullius (Cutler RSI(3), Triple RSI, 3 días rojos) quedan afuera para no sumar variantes elegidas después: RSI2 y
  DOBLE7 son las dos con antecedente propio en el registro.

## Cómo se lee (e-proceso, válido en todo momento)
Igual que `forward_eproceso_20261211` (firmado): x_t = retorno / σ de desarrollo (DESC+REP); cotas ±max(8; 1,5 × el mayor |x| de
desarrollo); EDGE si el e-valor de H0: E[x] ≤ 0 llega a 20 (α 0,05); SUSPENDER_FUTILIDAD si el de H0: E[x] ≥ 0,30/√252 llega a 10
(α 0,10); SUSPENDER_DRAWDOWN si el drawdown en σ pasa 1,5 × el peor de desarrollo. Sale en el mismo `FORWARD_<HASTA>.json`.
Pregunta 1: el e-proceso es la versión secuencial de «¿gana?»: serie neta en exceso de caja contra cero, sólo días de forward (nunca usados
para elegir), familia BH de 1 prueba (esta) al leer el corte de 12 meses con `lectura_dos_preguntas.leer_familia` (q 0,10); el
estadístico es la media (pagos diarios de exposición acotada; la regla de la media recortada de `EVALUADOR_NULLIUS.md` es para pagos por
operación con colas).
Pregunta 2: en el corte de 12 meses, «¿de dónde?» contra la exposición equivalente más simple: la canasta SPY+QQQ comprada y mantenida con
la exposición media que tuvo la pata en esos 12 meses (mismo lado, sin señal), y la concentración publicada (fracción del neto en el 5 %
mejor y en los 5 mejores días).

## Antecedentes, lectura previa, potencia, diagnóstico y frecuencia
Antecedentes: «reversión corta índices» — `sqx_catalogo_20261117` (Buy dips, Double 7), `F-CONNORS-INDICES-SQX` en `FACTORES.jsonl`,
`generador_ronda2_20261211` (`EVALUADOR_NULLIUS.md`, `RESULTADO_MAPA.md`), `edgelab/research/estrategias/connors_rsi2_atr_mr.py`.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §0 (gobernanza), §2 (sólo DESC+REP para calibrar), §3 (K66 exceso de caja).
Potencia previa: la del e-proceso de `forward_eproceso_20261211` (retornos t(5), cota 8σ): EDGE con Sharpe real 1,0 → mediana 1.703 días
(≈ 6,8 años); 1,5 → 980; 0,5 → sólo 54 % cruza en 24 años. Con un efecto de +0,2 R por operación y ≈ 40 operaciones por año en la canasta,
el Sharpe anual esperable está entre 0,5 y 1: el e-proceso es una baranda de largo plazo; la decisión práctica es el corte de 12 meses.
Diagnóstico de mecanismo: no aplica — sin grilla ni perillas; dos variantes fijas con los parámetros publicados de Connors (7 días, SMA200,
RSI 2 < 10, SMA5), promediadas antes de mirar.
Frecuencia: ≈ 3 a 5 entradas por mes en la canasta (5–12 por año por índice y variante en la pista, más las re-entradas por la salida del
viernes); mayor que 1 evento por mes, como pide el mapa de potencia.

## Justificación económica
Provisión de liquidez de corto plazo en índices amplios: caídas de pocos días dentro de una tendencia alcista (SMA200) las compran los
que reequilibran o cubren, y el precio revierte en días (Connors y Alvarez; reversión de un día a una semana documentada en índices de
EE. UU.). El filtro de tendencia la limita a regímenes donde la reversión, no la continuación, domina.

## Cómo podría refutarse
SUSPENDER_FUTILIDAD o SUSPENDER_DRAWDOWN la saca del forward hasta que Nico decida; LIMITE_VIOLADO la invalida como medida. En el corte
de 12 meses, NO_GANA o NO_CONCLUYENTE según LECTURA-A1 con el MDE publicado. Si la pregunta 2 muestra que la exposición equivalente explica
el neto, la pista pasa a «beta de días alcistas» y no a ventaja.
