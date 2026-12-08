# METODO_HOBBIECODE: el método de un usuario de StrategyQuant con cuentas auditadas, medido como proceso (pre-registro, 2026-12-08)

Estado: PRE-REGISTRO — EF2. Sólo meses **DESC** de A5 (M1NT8 H1, 2008-01 → 2025-07); REP, HOLDOUT A5 y TERMINAL no se leen.
- Familia nueva `METODO_HOBBIECODE` (padres `PROCESO_GENERADOR_VIABLE`, `MOTOR_MINI_BUILDER`).
- **Pruebas:** 2, BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-08), tras investigar a hobbiecode, un usuario de StrategyQuant X con cuentas públicas en Darwinex que enseña su
  método: «Dale, probalo en todo lo que sea conveniente».
- Módulo: `tools/metodo_hobbiecode.py` (más `tests/research/test_metodo_hobbiecode.py`), commiteado antes de correr.

## Qué se copia del método (fuentes públicas)

Fuentes: entrevista «How Ramon Uses StrategyQuant to Build Robust Trading Portfolios» (canal de StrategyQuant, 2026) y su video «Los
requisitos que le pido a StrategyQuant para crear sistemas rentables» (2026). Lo que dice que hace:
1. **Entrada primero.** Busca entradas con una sola salida para todas, «exit after bars», unas 7 barras, sin stop, sin objetivo ni
   trailing. Recién después agrega la salida con Improve. «El 70 % de por qué sos rentable es entrar en una ventana rentable.»
2. **Universo amplio.** No restringe bloques: «dejá que StrategyQuant trabaje con todo el universo».
3. **Filtros:** más de 200 operaciones, factor de beneficio > 1,2, retorno/caída > 4, R² de la curva > 0,8 (él dice «RS cuart»),
   acierto > 40 %, menos de 7 pérdidas seguidas, estancamiento < 365 días. Después pasa Monte Carlo y permutación de parámetros.
4. **Cartera:** varios activos, reglas poco correlacionadas, en varias cuentas; reemplaza robots más o menos una vez por año.

Sus cuentas auditadas (Darwinex, normalizadas a VaR 6,5 % mensual): QNZ desde 2021, +2,6 % anual con caída −24,5 %; IQE desde 2024,
+6,9 % anual con caída −15,7 %. Sharpe aproximado 0,2–0,5.

## Hipótesis

- **Justificación económica:**
  - Si la entrada lleva información de dirección, una ventana fija de 7 barras la mide sin que la salida la tape.
  - Elegir entre muchas entradas con filtros de estabilidad y regenerar cada año sigue las ventajas que se mueven.
  - Una cartera de varios activos suma ventajas chicas que una regla sola no muestra. Es el mecanismo que explicaría una cartera con
    Sharpe 0,2–0,5.
- **Cómo podría refutarse:**
  - El proceso real queda dentro de la distribución de sus placebos. Sin potencia (abajo) eso es NO_CONCLUYENTE, no refutado.
  - Le gana al placebo de dirección pero no al de timing. Entonces lo que gana es exposición (beta: estar comprado en activos que
    suben), no acierto del momento, y eso se consigue más barato con una posición larga simple.

## Diseño

- **Materia prima:** el catálogo por defecto del Mini-Builder (`config/mini_builder/catalogo_bloques.json`).
  - 33 contextos por 30 gatillos dan 990 reglas por instrumento, en 14 futuros: NQ, ES, YM, RTY, EMD, GC, SI, HG, CL, NG, 6E, 6B, ZN, ZB.
  - Son 13.860 reglas en total.
  - Es el universo amplio más cercano a «todo StrategyQuant» que existe en el repo. Los gatillos son en su mayoría largos (sesgo de
    construcción conocido: por eso el nulo de timing).
- **Ejecución:**
  - H1. Entra en la apertura de la barra siguiente a la señal y sale al cierre de la 7.ª barra.
  - Una operación a la vez por regla.
  - Entrada y salida dentro de la misma sesión CME (K68: sin roll en la tenencia; las señales de las últimas 6 barras de la sesión no
    se operan).
  - No cruza huecos entre bloques A5 (`CORTAR_HUECOS`).
- **Unidad: R = neto / ATR(20) H1** de la barra de señal. No hay stop, así que la unidad de riesgo declarada es 1 ATR.
- **Costos:** fricción canónica (`edgelab/costos.py`, escenario base) restada en R.
  - Medidos: NQ, ES, YM, RTY, GC, 6E y 6B.
  - **Estimados declarados (K33): EMD, SI, HG, CL, NG, ZN y ZB.**
- **Proceso** (`validador_proceso.simular_proceso_pasado`, sin cambios):
  - En cada origen anual 2010–2025 elige con los datos anteriores y opera lo elegido el año siguiente, sólo en meses DESC.
  - K = 10, máximo 2 por instrumento y 4 por gatillo, |ρ| ≤ 0,5, al menos 160 días previos, sin tope de ventaja requerida.
  - Pesos inversos a la volatilidad previa.
- **Filtros de hobbiecode como puntaje relativo, no como cortes duros.**
  - Por origen, cada regla con más de 200 operaciones previas suma cuántos de los 6 filtros cumple.
  - Son elegibles las reglas del umbral más alto que deja al menos 3·K = 30 reglas. Entre ellas el validador ordena por t previo.
  - Motivo, declarado antes de mirar retornos de la corrida: en la prueba de construcción, con sólo conteos, **0 reglas de NQ pasan
    los 6 filtros en ningún origen**.
  - La causa está verificada con datos sintéticos: con reglas de 700 o más operaciones previas (mediana 713 en NQ), «menos de 7
    pérdidas seguidas» casi nunca se cumple aunque la regla sea buena. Por ejemplo, una regla con 60 % de acierto y factor de
    beneficio 1,9 tiene una racha de 7 en 1.000 operaciones. Él aplica el filtro a estrategias de StrategyQuant de unas 200–400
    operaciones.
  - Se publica igual cuántas reglas pasan los 6 por origen.
- **Lo que NO se copia:** la búsqueda genética de StrategyQuant (el universo acá es fijo), Monte Carlo, permutación de parámetros
  (`ortogonalidad_mesetas_20261208` mostró que elegir por meseta no mejora fuera de muestra), la salida agregada después con Improve,
  y su capital, sus cuentas y la normalización de Darwinex.

## Pruebas (k = 2, BH q 0,10)

Mismo proceso, con los mismos filtros recalculados en cada conjunto, corrido en el conjunto real y en 20 placebos de cada tipo:
1. **P1 DIRECCIÓN:** cada operación toma su lado o el opuesto al azar (misma hora, tenencia y costo).
   - p = (1 + #placebos con Sharpe ≥ real) / 21.
   - Mide si el proceso gana más que operar al azar con las mismas reglas, incluida la exposición larga.
2. **P2 TIMING:** cada operación conserva su lado y su día de registro, pero toma el movimiento de 7 barras de otra barra válida
   elegida al azar, del mismo instrumento y el mismo año.
   - Conserva exposición, deriva del año y costo; destruye el momento. Misma p.
   - Mide si hay información más allá de la beta.

**Descriptivos (no son pruebas):**
- el mismo proceso sin filtros (sólo el t previo, como `PROCESO_GENERADOR_VIABLE`);
- cuántas reglas pasan los 6 filtros por origen;
- la referencia de beta: largo en todas las barras válidas, mismos instrumentos, misma ventana y costo, peso igual;
- Sharpe por origen, curva por antigüedad, activos distintos, la fracción de largos del universo y la compuerta del validador.

## Lectura previa, antecedentes y potencia

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0 estado y factores, §1 antes de diseñar, §2 datos y A5 (sólo DESC), §3 R y escala
K35–K39 (R por ATR declarado), §5 conteo K32 y potencia K27; K28 (sin simulador nuevo: motor del Mini-Builder y validador ya
calibrados), K33 (costos estimados declarados), K58 (reloj NY del cargador), K68 (sin roll en la tenencia).

Antecedentes:
- `tools/antecedentes.py "entrada salida fija por tiempo N barras builder cartera regenerada anual placebo dirección beta multiactivo"`.
  Familias parecidas: MULTIACTIVO_MECANISMOS, CRIPTO_BINANCE, CARRIL2_CONFIANZA.
- NO_REPETIR:
  - F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO;
  - F-PROCESO-GENERADOR-V3-SIN-VENTAJA (el proceso con t previo sobre plantillas v3 no le ganó al placebo de dirección);
  - F-MINI-BUILDER-STOP-V4-NO-LANZAR;
  - F-DELTASWEEP-PATRONES.
- A favor:
  - `builder_v2_validacion_20261203`: Sharpe fuera de muestra +0,16 a +0,36 en EURUSD, contra nulos negativos.
  - `motor_mini_builder_20261204`: Fisher p 0,029 en índices.
  - `metasimu_v2_holdout_20261129`: regenerar cada año sostiene ≈ 0,6.

Cambio respecto a falla previa:
- `PROCESO_GENERADOR_VIABLE` falló con plantillas de mecanismos y salidas con stop, elegidas por t.
- Acá cambian tres cosas:
  - la salida es fija por tiempo, así que se mide la entrada;
  - el universo es el catálogo amplio de 13.860 reglas;
  - la elección usa los filtros de estabilidad de hobbiecode.
- Además se agrega el nulo de timing, que separa beta de acierto. Esa falla previa no lo tenía.

Potencia previa:
- El validador lee la serie mensual fuera de muestra: 16 orígenes por 7 meses DESC son ≈ 112 meses.
- MDE del Sharpe anual con potencia 0,8: ≈ 2,49·√(12/112) ≈ 0,81.
- El Sharpe auditado de hobbiecode (0,2–0,5) está **por debajo del MDE**: no hay potencia para detectar una ventaja de ese tamaño en un
  solo proceso. Un p alto se lee como NO_CONCLUYENTE.
- La diferencia contra los placebos tiene más potencia que el Sharpe absoluto, porque los placebos comparten días y costos. Se publica
  su desvío.
- La resolución del p es 1/21.

Diagnóstico de mecanismo:
- Sin grilla de proceso: un solo juego de parámetros del selector (el de `PROCESO_GENERADOR_VIABLE`, con el tope de ventaja requerida
  quitado) y la tenencia fijada por el método (7 barras).
- Se reporta:
  - reglas y operaciones del universo, fracción de largos y fricción media en R;
  - elegibles y reglas que pasan los 6 filtros por origen, y el umbral usado;
  - Sharpe y t fuera de muestra, orígenes positivos y Sharpe por origen (episodios);
  - activos distintos, concentración de riesgo y curva por antigüedad;
  - placebos por semilla.

## Qué NO se hace

- No se cambian la tenencia, el catálogo, los filtros ni el selector después de ver resultados. Si P1 o P2 dan algo, el paso
  siguiente es una lectura única de REP con la regla congelada, pre-registrada aparte.
- No se mira REP, HOLDOUT A5 ni TERMINAL.
- No se infiere nada sobre las cuentas de hobbiecode más allá de su mecanismo. Sus resultados son de otra muestra y otro builder.
