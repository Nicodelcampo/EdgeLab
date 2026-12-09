# ATH-PLANTILLAS: las 4 plantillas de AlgoTradingHub medidas en EdgeLab (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO. Se commitea antes de correr sobre datos de mercado.
- **Autor:** Claude, a pedido de Nico: «Si medí todas en edgelab. Evitá cometer errores u omisiones que podrían representar sesgos en
  la medicion. Luego de correr todas en edgelab y analizarlas, proponé variantes o mejoras.»
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `ATH_PLANTILLAS` (reglas de terceros, fijas). Linaje declarado: IBS y Turnaround Tuesday son variantes de reglas de
  `CARRIL2` (no se transporta su presupuesto ni sus resultados: se miden solas). **Etapa:** EF2 en DESC (tamiz), EF3 en REP (réplica
  única por regla).
- **Herramienta:** `tools/ath_plantillas.py`. **Reglas exactas:** texto fuente leído de AlgoTradingHub con `get_strategy` el
  2026-12-09 (revisión 1 de cada plantilla), copiado en `REGLAS_FUENTE.md`.

Antecedentes: «internal bar strength turnaround tuesday range breakout usdjpy vela ATR oro» — familias parecidas: CARRIL2 (IBS+VIX,
Double Seven, Turnaround Tuesday, cambio de mes); NO_REPETIR: F-REELS-20261108 (ruptura del rango de Londres en oro −0,05 R),
F-SQX-CATALOGO-NO (range breakout 13:00 en 6E/CL, inside bar H4 en GC/6J), F-C2-VBB-DBO-P80 (IBS/TT en 2020–25 dentro de esas
variantes); PISTA_VIVA: F-REVERSION-CORTA-APAGADA-2018 (IBS/TT positivas 2006–2017, ≈ 0 o negativas 2018–2025, pierden en crisis),
F-CANASTA-CARRIL2-REPLICA, F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO-B (TT afuera de EE. UU. no supera al placebo desde 2009);
EN_SEGUIMIENTO: F-CARRIL2-LOTE1-SIN-EVIDENCIA (MDE 0,14–0,21 R), F-FX-MACRO-FIX-20Y (reloj FX USDJPY pierde neto); PALANCA:
F-LUCID-SIN-OVERNIGHT (Lucid no permite tenencia nocturna). Código: el de Carril 2 (no usado acá), edgelab/metasimu/roll_nt8.py,
edgelab/research/m1_intradia.py (ficha de `tools/antecedentes.py` + FACTORES.jsonl, 2026-12-09)

Cambio respecto a falla previa:
- **F-REVERSION-CORTA-APAGADA-2018:** no se lee el promedio de 20 años como «vivo». La decisión exige el tramo 2018+ por separado y se
  publica por período (2006–2011, 2012–2017, 2018–2025) y con/sin meses de crisis.
- **F-REELS / F-SQX-CATALOGO-NO:** el range breakout de USDJPY no es el de Londres en oro ni el de las 13:00: es el rango 03:00–06:00
  hora servidor (≈ 20:00–23:00 NY, sesión de Tokio) con salida a las 18:00 servidor. Se mide igual, como regla nueva, sin rescatar
  aquéllas.
- **Selección del autor:** el autor eligió 4 entre muchas plantillas (no sabemos cuántas probó). Por eso no se elige nada acá: las 4
  reglas se corren tal cual, sin grilla, y la confirmación es REP una vez y forward.
- **Contaminación declarada (no se oculta):** el 2026-12-09 se corrieron en AlgoTradingHub las 4 plantillas sobre 2016-01→2026-09 y se
  vieron sus métricas agregadas y curvas, que incluyen meses HOLDOUT A5. No se eligió ni ajustó nada con eso (las reglas son de
  terceros y fijas), pero **el HOLDOUT A5 de estas 4 reglas queda gastado como confirmación**: si alguna pasa REP, su confirmación es
  TERMINAL (desde 2026-10-01) / forward, nunca HOLDOUT A5.

Potencia previa: sin operaciones propias todavía; conteo esperado desde los conteos de la plataforma (2016–2026, sólo cantidades):
IBS ≈ 1,7 ops/mes → ≈ 240 en DESC NQ 2006–2025 (sd ≈ 1 R) → MDE ≈ 0,16 R; ATR-oro ≈ 11 ops/mes → ≈ 1.300 en DESC GC (sd ≈ 2,5 R
por el objetivo de 7 R) → MDE ≈ 0,17 R; RB-USDJPY ≈ 21 ops/mes → ≈ 1.600 en DESC 2016–2025 (sd ≈ 1 R) → MDE ≈ 0,06 R. Se recalcula
con `tools/potencia_previa.py` sobre las operaciones DESC y se publica; con < 30 operaciones en REP la regla queda SIN_POTENCIA.
Diagnóstico de mecanismo: no aplica — no hay grilla ni perillas: 4 reglas fijas de terceros (la lectura por mecanismo es el placebo de
exposición y el corte por período).
Frecuencia: IBS ≈ 1,7, ATR-oro ≈ 11, RB-USDJPY ≈ 21 operaciones por mes (las fija la regla del autor). Se compara en R neto por mes y
consistencia mensual contra su placebo de igual frecuencia; la variante más frecuente se propone recién en la fase de variantes.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: selección. 4 reglas fijas, sin grilla; BH q 0,10 sobre las 4 en DESC; nunca por P&L máximo aislado.
- K60: partición A5; los datos HOLDOUT A5, EMBARGO y TERMINAL no se leen (se enmascaran antes de simular; una posición abierta que
  llegaría a un día no permitido se cierra al último cierre permitido y se cuenta como «salida forzada»).

## Espacio de eventos (regla de población) y la elección
Las reglas son de terceros: la población la fija cada regla (IBS: cierre débil a las 15:55; TT: lunes bajo la SMA40; ATR-oro: vela H1
> 2,5 ATR que cierra en su 25 % extremo; RB-USDJPY: ruptura del rango 03:00–06:00). Alternativas enumeradas y NO medidas acá: estado
continuo (exposición diaria a la señal), umbrales distintos, otros horarios, otros instrumentos — son la fase de variantes, con
pre-registro propio. Refutación de la población: el placebo de exposición (abajo) rinde lo mismo que la regla.

## Venue de medición (decisión declarada)
- **IBS Nasdaq → futuro NQ** (M1 NT8 2006–2026-09, roll ajustado por razón, `roll_nt8`), costos canónicos NQ. Es lo operable en props
  de futuros. La plantilla usa el CFD USATECH: la paridad con el CFD se chequea aparte (2023–2026, Kaggle Dukascopy) sin decidir.
- **ATR-oro → futuro GC** (M1 NT8 2008–2026-09, roll por razón), costos canónicos GC. Futuros: sin swap (el carry está en el roll).
  Paridad con XAUUSD CFD aparte (2022-07–2026-09).
- **RB-USDJPY → CFD USDJPY Dukascopy bid/ask** (no hay M1 de 6J). Costos: el spread se mide en el dato (llenado contra bid/ask);
  comisión y slippage no tienen fuente canónica para CFD → escenarios **ESTIMADOS declarados**: comisión 0 / 0,7 pip / 1,4 pip por
  viaje y slippage 0 / 0,2 pip por pata. Decide el escenario 0,7 pip + 0,2 pip. Queda pendiente hasta tener 2016–2022.
- **TT-DE40:** sin datos (ni FDAX ni DEUIDXEUR). **No se mide** hasta tenerlos; no se reemplaza por TT en NQ/ES (eso es Carril 2, ya
  medido).

## Reglas (texto fuente de AlgoTradingHub, traducido)
- **IBS (NQ):** cada día hábil a las 15:55 NY (cierre de la vela M1 que abre 15:54), IBS = (cierre − mínimo)/(máximo − mínimo) del
  rango 09:30–15:55 de la sesión. Compra si IBS < 0,10 y no hay posición. Sale al cierre de las 15:55 del primer día posterior con
  IBS > 0,5. Sin stop ni objetivo. Unidad R = ATR(20) diario de sesiones completas previas (su dimensionamiento: 100 por ATR).
- **ATR-oro (GC):** velas H1 UTC desde M1. Si el rango de la vela cerrada > 2,5 × ATR(200, media simple del rango verdadero) de la
  vela anterior y cierra en su 25 % extremo a favor, entra a mercado en esa dirección al cierre; stop 0,5 % y objetivo 3,5 % del cierre
  (en %, sobre la serie ajustada por razón). Sin límite de tiempo; puede apilar posiciones (la plantilla no lo impide). Stop/objetivo
  en M1: con hueco se llena a la apertura; si una vela toca los dos, cuenta el stop. Unidad R = 0,5 % de la entrada.
- **RB-USDJPY:** a las 06:00 servidor (NY + 7 h) rango = máximo y mínimo de las 180 velas M1 previas; buy stop en el máximo (llena
  con ask ≥ máximo), sell stop en el mínimo (bid ≤ mínimo); OCO; stop en el lado opuesto; cierre a las 18:00 servidor; órdenes vencen
  a las 18:00. Unidad R = ancho del rango.

## Métrica, decisión y controles
- **Métrica primaria:** R neto medio por operación (escenario base de costos; adverso reportado). DESC = meses DESC de A5; REP =
  meses REP de A5, una vez.
- **Inferencia:** bootstrap por bloques de mes (2.000), IC 90 %, p unilateral; **MDE** publicado. Tamiz DESC: BH q 0,10 sobre las
  reglas medidas. REP: misma dirección y p unilateral < 0,10 (con n ≤ 4 reglas, umbral de LORD++ más laxo no aplica).
- **Dos canales:** direccional (R medio) y no direccional (distribución completa de R: percentiles, tasa de acierto, cola).
- **Placebo de exposición (obligatorio, misma salida):** IBS → entradas a las 15:55 en días al azar (mismo número, mismos años, IBS
  ≥ 0,10) con la misma salida (300 réplicas). ATR-oro → velas H1 al azar con dirección = la de la vela y misma geometría stop/objetivo
  (300 réplicas). RB-USDJPY → mismo esquema OCO con el rango de 3 h en una hora al azar del día. Se publica regla − placebo.
- **Por período:** 2006/08–2011, 2012–2017, 2018–2025/09 y meses de crisis aparte (2008-09–2009-03, 2020-02–2020-04, 2022).
- **Ejecutabilidad:** IBS y ATR-oro mantienen posición de noche → no operables en Lucid (F-LUCID-SIN-OVERNIGHT); se declara.
- **Desenlaces:** REFUTADA (IC superior DESC < 0 o placebo igual o mejor), SIN_POTENCIA (IC cruza 0 con MDE > efecto plausible),
  NOMINADA (BH) → REP. Variantes: sólo después, con pre-registro propio y contadas.

## Cómo podría refutarse / justificación económica
- IBS: reversión de corto plazo por presión de liquidez al cierre; refuta si el R neto DESC ≤ 0 en 2018+ o no supera al placebo.
- ATR-oro: continuación tras shock de información; refuta si el placebo (vela cualquiera con la misma geometría) rinde igual.
- RB-USDJPY: el rango de Tokio contiene información de dirección para Londres/NY; refuta si el placebo de hora al azar rinde igual.

## Registro
`tools/registro_global.py preregistrado ATH_PLANTILLAS_20261209 ATH_PLANTILLAS 3 <este archivo>` (IBS-NQ, ATR-GC, RB-USDJPY; TT-DE40
se registra cuando haya datos). Paridad CFD: target-free sobre fechas de operación, no cuenta.

## Adenda 1 (2026-12-09, DESPUÉS de correr DESC y REP de IBS y DESC de ATR-oro)
Las guardas de LECTURA-A1 (enmienda firmada el 2026-12-08) llegaron a esta rama con el rebase posterior a la corrida; el conteo original
(3 pruebas) se había aceptado antes. Se agregan las líneas exigidas describiendo lo que efectivamente se hizo, sin cambiar la corrida:
K68: excluye — el código de Carril 2 sólo se citaba como antecedente (la cita a su archivo se reemplazó por texto en esta adenda); esta corrida no lo usa y ajusta el roll con edgelab.metasimu.roll_nt8 (razón).
Pregunta 1: ¿gana? serie mensual de R neto en meses REP de A5 (no usados para elegir; las reglas son de terceros y fijas), BH q 0,10 sobre la familia de 3 pruebas (IBS-NQ, ATR-GC, RB-USDJPY), `lectura_dos_preguntas.pregunta_gana`.
Pregunta 2: ¿de dónde? placebo de momento con el mismo lado (entrada en día/vela al azar del mismo año, mismo lado o lado de la vela, misma salida) en R por operación; no se corrió el placebo de dirección al azar ni la exposición continua equivalente (pendiente, declarado).
