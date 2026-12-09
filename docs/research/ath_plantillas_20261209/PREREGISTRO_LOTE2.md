# ATH-PLANTILLAS lote 2: el resto de las plantillas de AlgoTradingHub con datos, y variantes de IBS (pre-registro, 2026-12-09)

Estado: PRE-REGISTRO. Se commitea antes de correr sobre datos de mercado.
- **Autor:** Claude, a pedido de Nico: «dale con las variantes pero no solo pruebes esas 4, corré el resto (en las que haya datos) de
  estrategias que corriste anteriormente en tradinghub».
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `ATH_PLANTILLAS` (la misma del lote 1; la multiplicidad se suma). **Etapa:** EF2 en DESC, EF3 en REP (una vez, sólo
  nominadas). **Herramienta:** `tools/ath_lote2.py` (motor genérico M1 de operaciones) + `tools/ath_plantillas.py` (IBS).
- **Reglas exactas:** texto fuente de las 19 plantillas leído con `get_strategy` el 2026-12-09 (revisión 0). Copiado en
  `REGLAS_FUENTE_LOTE2.md`.

Antecedentes: «internal bar strength turnaround tuesday donchian ruptura ATR expansión oro sweep asia londres RSI EMA viernes lunes
nuevo máximo» — familias parecidas: CARRIL2 (IBS, TT; F-REVERSION-CORTA-APAGADA-2018: positivas 2006–2017, ≈ 0 desde 2018;
F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO-B: TT fuera de EE. UU. no supera al placebo); NO_REPETIR F-REELS-20261108 (rango de Londres en oro),
F-SQX-CATALOGO-NO (rupturas de catálogo en GC/6E/CL); lote 1 de esta familia (F-ATH-IBS-NQ-REPLICA viva; F-ATH-ATR-ORO-SIN-EVIDENCIA).
Código: edgelab/metasimu/roll_nt8.py, edgelab/research/m1_intradia.py (ficha de antecedentes + FACTORES.jsonl, 2026-12-09)

Cambio respecto a falla previa:
- **F-REVERSION-CORTA-APAGADA-2018:** se publica 2018+ por separado para toda regla; un promedio de 20 años no se lee como «vivo».
- **F-ATH-ATR-ORO-SIN-EVIDENCIA:** la ganancia de geometría (stop corto, objetivo largo en un activo alcista) se separa con el placebo de
  momento (mismo lado, misma geometría, momento al azar) y además con el placebo de dirección (mismo momento, lado al azar).
- **Selección del autor:** son las plantillas oficiales que la plataforma muestra; no se elige entre ellas: se corren todas las que tienen
  datos, tal cual, sin grilla.
- **Holdout:** estas 11 plantillas NO se corrieron en la plataforma (`backtestCount` 0 al 2026-12-09); su HOLDOUT A5 está intacto y no se
  lee en este lote. IBS-ES e IBS-YM comparten mecanismo con IBS-NQ, cuyo resultado agregado en la plataforma sí se vio (declarado).

Potencia previa: estimada por frecuencia de la regla (sin operaciones propias): IBS-ES/YM ≈ 3/mes → ≈ 350 en DESC (sd ≈ 0,9 R) → MDE ≈
0,12 R; TT ≈ 2/mes → ≈ 250 → MDE ≈ 0,15 R; Go Long ≈ 12/mes → MDE ≈ 0,07 R; Friday-Monday ≈ 0,5/mes → ≈ 60 → SIN_POTENCIA probable
(se declara antes); FU Retest ≈ 3/mes; RSI+EMA ≈ 1/mes (≈ 120, MDE ≈ 0,25 R); TJR ≈ 8/mes; Donchian ≈ 6/mes; ATR-Expansión ≈ 10/mes.
Diagnóstico de mecanismo: no aplica — reglas fijas de terceros sin perillas; el mecanismo se lee con los dos placebos y por período.
Frecuencia: la fija cada regla (arriba); se compara también en R neto por mes y meses positivos.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- §4: 15 pruebas fijas (abajo), BH q 0,10 sobre las 18 de la familia (3 del lote 1 + 15); nunca por P&L máximo aislado.
- K60: partición A5; HOLDOUT A5, EMBARGO y TERMINAL no se leen (máscara antes de simular; posición que llegaría a un día no permitido
  se cierra al último cierre permitido, «salida forzada»).
K68: excluye — no se usa código de Carril 2; el roll se ajusta con edgelab.metasimu.roll_nt8 (razón) en todas las reglas.
Pregunta 1: ¿gana? serie mensual de R neto en meses REP de A5 (no usados para elegir), sólo para las nominadas en DESC por BH q 0,10 sobre las 18 de la familia; `lectura_dos_preguntas.pregunta_gana`.
Pregunta 2: ¿de dónde? placebo de momento (mismo lado, misma geometría de salida, misma hora del día en un día al azar del mismo año, 300 réplicas) y placebo de dirección (mismo momento y salida, lado al azar, 300 réplicas); `pregunta_fuente`.

## Espacio de eventos y elección
La población la fija cada regla de terceros. Alternativas no medidas acá (estado continuo, umbrales, horarios): fuera de alcance.
Refutación de la población: los placebos rinden igual.

## Venue (decisión declarada)
Futuros con M1 de NT8 ajustado por roll (razón), costos canónicos (`costos.friccion_rt_puntos`, base; adverso reportado):
US100 → NQ, US500 → ES, US30 → YM, XAUUSD → GC. Sin datos (no se miden): JP225, DE40 (2 plantillas), USDJPY (2 plantillas: Range
Breakout y Daily Range Breakout, a la espera de la descarga JForex); la canasta IBS incluye JP225 → no se mide como tal.

## Las 15 pruebas
1. **IBS-ES** (US500): 15:55 NY, IBS < 0,20 → compra; sale a las 15:55 del primer día con IBS > 0,5. R = ATR20 D1.
2. **IBS-YM** (US30): ídem con YM.
3. **TT-NQ** (US100): desde el domingo 18:05 NY hasta el lunes 16:10 NY, compra en el primer cierre M1 debajo de la SMA9 diaria
   (sesiones CME; la barra diaria en curso incluida, como el texto `MA(9,0,…) on D1` sin desplazamiento); sale el martes 16:10 NY.
   R = ATR20 D1.
4. **TT-YM** (US30): ídem con SMA25.
5. **GOLONG-NQ:** 11:05–15:30 NY, compra al cierre de la vela M1 siguiente a la que hizo un nuevo máximo de la sesión CME; una por día;
   sale a las 15:30 NY. R = ATR20 D1.
6. **FRMS-NQ** (Friday Range Monday Short): lunes, primera vela M5 de las 09:30; si el máximo RTH del viernes ≤ el del jueves y la
   apertura del lunes está dentro del rango RTH del viernes (y hubo sesión jueves y viernes), vende al cierre de esa vela; stop =
   apertura + 0,1 × ATR14 D1 previo, objetivo = apertura − 1 × ATR14; cierre a las 16:00. Guarda del texto: stop ≤ 50 puntos.
   R = distancia de entrada al stop.
7. **FURETEST-ES** (US500 M15): rango A 02:00–05:59, B 06:00–09:59 NY. Largo: mínimo B < mínimo A y cierre de la última vela de B >
   máximo A; corto simétrico. 10:00–14:00: la primera vela que toca la mitad del lado (largo: máximo ≥ mínimo B y mínimo ≤ medio B)
   entra al cierre; stop 4 × ATR14 M15, objetivo 0,5 × stop; sin cierre por hora. Una por día, sólo sin posición. R = stop.
8. **RSIEMA-NQ:** velas H4 ancladas a las 18:00 NY. RSI14 (Wilder) < 30 y vela entera bajo EMA200 → buy stop en máximo + 0,25 válido la
   vela H4 siguiente (si el precio ya está arriba, mercado); stop = mínimo de la señal, objetivo = máximo + rango. Corto simétrico. Sólo
   sin posición. R = entrada − stop.
9. **TJR-NQ** (Asian Session Sweep, M5 NY): rango Asia = 60 velas M5 que cierran a las 03:00; 03:00–07:00 espera que se barra un lado y
   la ruptura de estructura en contra (traducción literal de los `hold` del texto, evaluados simultáneamente con valores de la vela
   anterior); stop = extremo de Londres (03:00–08:00 hasta la vela), objetivo = otro lado del rango asiático; cierre a las 08:00. R = stop.
10. **DONCH-GC:** M1; largo si cierre > máximo de 175 velas H1 (desplazado 2 velas H1); stop 0,5 %, objetivo 1 %, trailing a 0,1 % que se
    activa con +0,5 %; ese lado se bloquea hasta cruzar el medio del canal; largo y corto independientes. R = 0,5 %.
11. **ATREXP-GC:** H1 UTC, rango > 2,5 × ATR120 (media simple, vela anterior), cierre en su 20 % extremo a favor; stop 1 %, objetivo 2 %;
    apila. R = 1 %.
12–14. **Variante V1, IBS-NQ (umbral 0,10) transferida a ES, YM, RTY** (prior: el mecanismo replicó en NQ; la transferencia suma
    operaciones para el forward).
15. **Variante V2, canasta IBS** (promedio mensual de las series IBS-NQ 0,10, IBS-ES 0,20, IBS-YM 0,20; prior: misma prima en
    tres índices, diversifica el ruido idiosincrático).

## Decisión
DESC: BH q 0,10 sobre 18 → nominadas a REP (una vez). REP: pregunta 1 con BH sobre las nominadas. Fuente: pregunta 2. Una regla con
< 30 operaciones en DESC queda SIN_POTENCIA. Desenlaces y factores en `RESULTADO_LOTE2.md` en el mismo commit.

## Cómo podría refutarse / justificación económica
- IBS/TT: reversión de liquidez de corto plazo; refuta si placebo de momento ≈ regla o 2018+ ≤ 0.
- Go Long: continuación intradía de la tarde (momentum de cierre); refuta si comprar a la misma hora cualquier día rinde igual.
- FRMS, FU Retest, TJR: trampas de liquidez (barridos de rango); refuta si el placebo de dirección rinde igual.
- RSI+EMA: agotamiento en tendencia; Donchian / ATR-Expansión: continuación tras ruptura o shock; refuta si el placebo de momento rinde igual.

## Registro
`tools/registro_global.py preregistrado ATH_PLANTILLAS_LOTE2_20261209 ATH_PLANTILLAS 15 <este archivo>`.
