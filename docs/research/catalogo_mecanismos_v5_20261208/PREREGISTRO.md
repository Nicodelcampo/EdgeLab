# CATALOGO_MECANISMOS_V5: ¿combinar mecanismos con señal y contextos supera a los mecanismos solos? (pre-registro, 2026-12-08)

Estado: PRE-REGISTRO — EF2. Sólo meses **DESC** de A5 (14 futuros D1 de sesión, roll ajustado por razón, 2006-01 → 2025-07); REP,
HOLDOUT A5 y TERMINAL no se leen.
- Familia nueva `CATALOGO_MECANISMOS_V5`. Padres: `METASIMU_FUTUROS_D1_CONECTADO`, `CARRIL2_A5` y `MOTOR_MINI_BUILDER`.
- **Pruebas:** 3, BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico: «probemos realmente el universo de combinaciones rentables y no cometamos errores o sesgos al hacerlo», y luego
  «armá el catálogo que proponés pero considerá que quizás hay más».
- Catálogo, compuertas y auditoría sin retornos: `CATALOGO.md` de esta carpeta (`tools/mecanismos_v5.py`, 11 tests).
- El módulo de la corrida se commitea antes de correr y llama a `registro_global.exigir_contada` antes de leer datos.

## Hipótesis

- **Justificación económica.** Los mecanismos del catálogo tienen prima declarada por su fuente:
  - reversión de corto plazo por provisión de liquidez (IBS, D7, RSI2, TT);
  - flujos de calendario (TOM, fin de mes en Tesoros);
  - primas de volatilidad (VBB, EVRP, VZ);
  - tendencia por subreacción (TSMOM, Donchian, Turtle).
  Si las primas dependen del estado (tendencia, régimen de VIX, compresión) y difieren entre instrumentos, un proceso que elige
  as-of qué mecanismo × instrumento × contexto operar debería superar a sus placebos y a la canasta fija que no elige.
- **Cómo podría refutarse.**
  - El proceso queda dentro de sus placebos de dirección o de momento con el mismo lado: lo que gana es exposición, no acierto.
  - O no supera a la canasta de pesos fijos de los mismos mecanismos: combinar no agrega nada a operarlos todos.

## Enmienda 1 (2026-12-08, ANTES de correr: no se leyó ningún retorno ni existe el módulo de la corrida)

Pedido de Nico: revisión de errores y ampliación del universo con fundamento (`CATALOGO.md` §Revisión 2, `MAPA_HIPOTESIS.md`).
- **Qué cambia:** universo, M1 en el motor, celdas de cartera, compuerta de fricción y `viernes=False`.
- **Qué no cambia:** las pruebas (k = 3), el selector, K, los topes ni la lectura.
- **Conteo:** el que ya estaba en el registro global (3 pruebas) sigue siendo el correcto. La multiplicidad del universo mayor la paga
  el nulo que repite la elección entera.

## Enmienda 2 (2026-12-08, ANTES de correr: sigue sin leerse ningún retorno y sin existir el módulo de la corrida)

Pasada contra el historial de errores K (`LEER_ANTES_DE_CADA_CORRIDA.md` §6–§10; detalle en `CATALOGO.md` §Revisión 3). Cambia:
1. **Posición continua.** Las reglas de posición (MetaSimu, TSMOM252, XSMOM) re-entran tras el stop de catástrofe si la posición sigue.
   Antes, un stop dejaba una tendencia de meses plana hasta el próximo cambio de signo.
2. **K61.** Los contextos de VIX se usan sólo en los índices de EE. UU.: el VIX no es insumo local de oro, bonos, monedas ni el Nikkei.
3. **Resolución del p.** Con 20 placebos el mínimo p era 1/21 = 0,048, por encima del umbral de BH para una prueba sola (0,10/3 = 0,033):
   P1 o P2 no podían pasar solas aunque el efecto fuera enorme.
   - **Corrección:** 200 placebos en P1 y en P2, con p mínimo 1/201.
4. **K58.** Hora de los proxies verificada contra ES en invierno y en verano (`mecanismos_v5.py hora` → `HORA_PROXIES_K58.json`): 6J y NKD
   pasan.
5. **K54.** Se publica la cobertura de los insumos externos en DESC: VIX ≈ 97,5 %; las sesiones de CME en feriados de CBOE no tienen VIX y
   quedan sin entrada en ese contexto. VIX3M arranca en 2006-07.
6. **K38, K42 y K67.** Se agregan descriptivos post-publicación, potencia al nivel de BH y la banda de confianza esperada (abajo).
7. **RTY.** El M1 de Kaggle (`edgelab-nt8-m1-futuros`, actualizado el 2026-12-02) coincide con la copia local y entra desde 2017-07: el
   contrato de CME empezó ahí.
   - Los ticks de RTY están en `edgelab-holdout-sellado` (TERMINAL): esta corrida no los lee.
   - El Russell 2000 de Dukascopy empieza en 2019-03 y no extiende la historia.

Pruebas, selector, K, topes y lectura no cambian. El conteo sigue siendo 3.

## Universo (enumerado antes de mirar; nada se agrega después) — vigente tras la enmienda 2

- **55 mecanismos D1:**
  - Carril 2: 10;
  - MetaSimu CME: 28;
  - MetaSimu sólo ETF: 5;
  - SQX públicas: 6;
  - propios: 6 (TESOROS_FIN_MES, PRE_FOMC_D1, PRE_FERIADO, OPEX_SEMANA, XSMOM_12_1, TSMOM252_LS).
- **16 activos:**
  - 14 futuros con M1 de NT8: ES, NQ, YM, RTY, EMD, ZN, ZB, 6E, 6B, GC, SI, HG, CL, NG;
  - 2 con proxy de Dukascopy y la fricción canónica del futuro: 6J (USDJPY invertido) y NKD (Nikkei, desde 2011-09).
- **5 contextos:** SIN_FILTRO, TEND_SMA200 (direccional), COMPRESION_ATR, y en índices de EE. UU. también VIX_ALTO y VIX_INVERTIDO
  (VIX(t−1) > VIX3M(t−1)).
- **Celdas por instrumento:** 669 pares mecanismo × instrumento (cada mecanismo sólo donde lo declara su fuente) y 2.485 celdas
  (3 contextos × 669 + 2 contextos de VIX × 239 pares en índices). Pasan la tasa y la fricción en R ≤ 0,08: **2.138**.
- **Celdas de cartera:** cada mecanismo × contexto sobre todos sus instrumentos. Son 267 y pasan **248**: ≥ 30 entradas en DESC, tasa
  de la unión ≤ 80 % y fricción ≤ 0,08 R.
- **Conjunto de elección: 2.386 celdas**, auditadas sin retornos en `AUDITORIA_V5.json`.
- **N efectivo (proxy de entradas):** ≈ 46 celdas y ≈ 8 mecanismos.
- **Sin perillas.** Cada mecanismo usa su lado y su salida de origen. No hay grilla de parámetros, ni salidas intercambiadas, ni
  combinaciones Y entre mecanismos. Una combinación es una cartera de celdas elegida as-of.

## Ejecución (fija)

- **Datos:** `mecanismos_v5.cargar(<este pre-registro>, con_m1=True)`.
  - Futuros: `barras_futuro(..., con_m1=True)`, con roll ajustado por razón (K68).
  - 6J y NKD: `barras_dukascopy`.
  - Las señales se calculan sobre la serie completa anterior al TERMINAL (son causales) y se usan sólo en sesiones DESC.
- **Motor:** `edgelab.research.sqx_catalogo.simular(B, sig, viernes=False, m1=<índices M1>)`, calibrado y sin cambios, con el `sig` de
  cada celda (`mecanismos_v5.senales` + `con_contexto`).
  - El M1 resuelve el minuto de llenado y el orden stop/objetivo dentro de la barra. Sin M1, el motor supone lo peor y sesga en
    contra de la reversión (enmienda 1, error 1).
  - Entradas anuladas fuera de DESC y en la última sesión de cada bloque DESC.
  - Salida forzada al cierre de la última sesión del bloque: ninguna operación cruza a REP, HOLDOUT ni al embargo.
- **R** = (puntos netos) / distancia del stop inicial de la celda. Los stops son de origen, salvo el de catástrofe de 3 ATR20 en las
  series de posición del MetaSimu.
- **Fricción:**
  - canónica (`edgelab/costos.py`, escenario base), convertida con `fric_rt_pct` × precio de entrada;
  - **estimados declarados (K33): EMD, ZN, ZB, SI, HG, CL, NG, 6J y NKD**;
  - para 6J y NKD: costo del futuro sobre el precio del proxy (con 6J como 1/USDJPY).
- **Serie de cada celda:** R por mes DESC, imputado al mes de salida. Un mes sin operaciones vale 0.
- **Serie de una celda de cartera:** la suma de R de sus instrumentos dividida por el número de instrumentos del mecanismo (1 R de riesgo
  por celda). En los topes cuenta como el «instrumento» CARTERA (≤ 2).

## Proceso que se prueba (el mismo selector del MetaSimu V2/V3, sin tocar)

- **Orígenes:** el 1-ene de 2011 a 2025.
- **Datos para elegir:** todos los meses DESC anteriores al origen.
- **Elegible:** ≥ 30 operaciones antes del origen.
- **Orden:** por t de la serie mensual.
- **Elección:** K = 10 celdas con los topes siguientes:
  - ≤ 2 por instrumento;
  - ≤ 2 por mecanismo (en cualquier contexto e instrumento);
  - |ρ| ≤ 0,5 entre series mensuales previas.
- **Fuera de muestra:** los meses DESC del año del origen, con la suma de R de las 10 celdas (1 R de riesgo por operación).
- **Serie del proceso:** la concatenación de esos meses, ≈ 105 meses.

## Pruebas (k = 3, BH q 0,10; estadístico: Sharpe de la serie mensual fuera de muestra)

1. **P1 DIRECCIÓN.** 200 placebos (enmienda 2) con el lado de cada operación al azar: R = ±bruto − fricción. Cada placebo **repite la
   elección entera** en cada origen. p = (1 + #placebos ≥ real) / 201. Semillas fijas 0–199.
2. **P2 MOMENTO, MISMO LADO.** 200 placebos (semillas 1000–1199). Cada operación conserva su lado, sus barras de tenencia y su stop, pero el movimiento sale de
   otra sesión DESC al azar del mismo año e instrumento:
   - bruto = lado · (c[j+b] − c[j]) / stop;
   - **repite la elección entera**;
   - p como en P1.
3. **P3 CONTRA LO SIMPLE.** Diferencia de Sharpe entre el proceso y la **canasta de pesos fijos**: todas las celdas SIN_FILTRO de
   mecanismos con prior que pasan la tasa, cada una con 1 R por operación, sin elegir.
   - Bootstrap estacionario pareado de los meses fuera de muestra: bloque medio de 3 meses y 2.000 réplicas.
   - p unilateral.

**Lectura:**

| Resultado | Veredicto |
|---|---|
| P1, P2 y P3 pasan BH | `COMBINACION_APORTA` |
| P1 y P2 pasan, P3 no | `MECANISMOS_SI_COMBINACION_NO`: operar la canasta fija; la elección no agrega |
| Otro caso | `NO_LANZAR` |

Un p alto es NO_CONCLUYENTE (ver potencia), no refutación del catálogo.

**Descriptivos (no cuentan como pruebas):**
- Cada mecanismo solo (sus celdas SIN_FILTRO con igual peso) en el mismo período fuera de muestra.
- La canasta sellada de Carril 2 como referencia.
- La canasta fija con los 4 contextos.
- Sharpe por origen.
- Fricción media en R por familia.

## Lectura previa, antecedentes, potencia, diagnóstico y frecuencia

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v7 — §0 estado y factores, §2 datos A5 (sólo DESC, salida forzada al fin de bloque), §3 R y
escala K35–K39 (R por stop de origen), §5 conteo K32 y potencia K27, §10 frecuencia; K28 (motor `simular` calibrado y selector del MetaSimu
sin cambios), K33 (costos estimados), K66 (sin apalancamiento ni tasa: R por operación), K68 (roll ajustado por razón).

Antecedentes:
- `F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO` (NO_REPETIR).
  - Bloques genéricos con nombre de mecanismo.
  - La auditoría del 2026-12-08 (`auditoria_bloques_builder_20261208/AUDITORIA.md`) mostró 0/16 patas de Carril 2 bien traducidas.
- `F-METODO-HOBBIECODE-D1-SIN-SENAL` (NO_REPETIR con ese catálogo genérico).
- `F-METASIMU-FUTUROS-D1-SIN-H1`: sacar H1 y «buscar primas netas nuevas antes de ampliar el pozo».
- `F-METASIMU-V2-MOTOR-TIMING`: el selector Top-10 por t da timing fuera de muestra.
- `F-FILTROS-CONTEXTO-SIN-FILTRO` (NO_REPETIR en intradía): baja el prior de los contextos.
- `F-N-DILUYE-SOLO-CON-MECANISMOS-DISTINTOS`.
- `F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO`.
- `tools/antecedentes.py "catalogo mecanismos D1 contexto seleccion K celdas placebo direccion timing canasta pesos fijos"`.

Cambio respecto a falla previa:
- **Builder y hobbiecode** probaron bloques genéricos que no eran los mecanismos. Acá cada mecanismo es su función de origen con su
  salida (paridad por construcción, con test).
- **MetaSimu en futuros** no tenía a Carril 2 fiel, ni las SQX públicas, ni Tesoros, ni contextos, ni deduplicación.
- **Comparador nuevo:** la canasta fija (P3). Sin él, un proceso que «gana» podría estar sólo operando todo.

Potencia previa:
- La serie fuera de muestra tiene ≈ 105 meses DESC (15 orígenes × 7).
- MDE del Sharpe anual con potencia 0,8, al nivel de BH y no a α 0,05 (K42):
  - ≈ 0,90 si una prueba pasa sola (α 0,033);
  - ≈ 0,72 si pasan las tres (α 0,10).
- La canasta sellada de Carril 2 (Sharpe esperado en vivo 0,4–0,6) no se detectaría sola: P1/P2 altos con efecto chico son
  NO_CONCLUYENTE.
- Resolución del p: 1/201 (con 1/21 una prueba sola no podía pasar BH; enmienda 2).
- P3 sólo detecta una mejora grande sobre la canasta fija (diferencia de Sharpe ≳ 0,6 con correlación ≈ 0,5 entre ambas).

Banda de confianza esperada (K67, `calibracion_confianza_v3.json`):
- **Pieza:** el proceso es una canasta D1 de arquetipo mixto (reversión, tendencia, calendario), con K = 10 celdas: N_eff ≈ 5–9 por los
  topes y |ρ| ≤ 0,5, dentro del óptimo medido de 3–6 a 9.
- **Aun si pasa en DESC, la banda es C3 (0,25x)** hasta REP y forward. EF2 no habilita tamaño.

Descriptivos post-publicación (K38, no cuentan como pruebas):
- Sharpe en DESC de cada mecanismo antes y después del año en que su fuente lo publicó, para ver si la prima sobrevive a su difusión.
- Años declarados ahora:
  - TOM: Ariel 1987;
  - PRE_FERIADO: Ariel 1990;
  - D7, IBS y RSI2: Connors 2008–2009;
  - TSMOM: 2012;
  - XSMOM: 2013;
  - OPEX_SEMANA: 2013;
  - PRE_FOMC_D1: 2015 (documento de trabajo de 2011);
  - Turtle: 2003;
  - Carril 2: su pre-registro de 2026;
  - SQX públicas: la fecha de cada ficha.

Diagnóstico de mecanismo:
- No hay perillas que barrer. Las celdas son mecanismo × instrumento × contexto, con lado y salida fijos.
- Se reporta:
  - operaciones por celda y tasa;
  - qué celdas eligió cada origen (episodios);
  - mecanismos e instrumentos distintos elegidos;
  - cuántas veces una celda con contexto le ganó la elección a su gemela SIN_FILTRO (dosis-respuesta del contexto);
  - fricción en R por familia;
  - paisaje completo: el Sharpe de las 2.386 celdas en desarrollo, publicado entero y nunca usado para elegir fuera del selector
    declarado.

Frecuencia:
- Cota superior, estimada sin retornos con las tasas de `AUDITORIA_V5.json` (la tasa cuenta barras con señal, no entradas
  efectivas): mediana de la tasa SIN_FILTRO ≈ 3–5 % de las sesiones, o sea ≈ 0,6–1
  entrada por mes por celda.
- Con K = 10: **≈ 6–10 operaciones por mes DESC**.
- **Por qué no más:** la escala es D1. La frecuencia mayor vive en los sub-universos H4 e intradía (`MAPA_HIPOTESIS.md` §4), que se
  pre-registran aparte.
- **Variante más frecuente contra la que se compara:**
  - la canasta fija de P3, que opera todas las celdas;
  - descriptivamente, K = 20.
  - Se compara por R/mes, t mensual y % de meses positivos.
- Se reportan R/mes, t de la serie mensual y % de meses positivos del proceso, de la canasta fija y de cada mecanismo solo. Las
  variantes se comparan por R/mes y consistencia, no por R por operación.

## Qué NO se hace

- No se cambian catálogo, contextos, K, topes, selector ni costos después de ver resultados.
- No se agregan mecanismos al universo después de mirar. Uno nuevo va a un pre-registro aparte, con su propio conteo.
- Si algo pasa, la lectura siguiente es REP con el proceso congelado, pre-registrada aparte.
- No se mira REP, HOLDOUT ni TERMINAL.
