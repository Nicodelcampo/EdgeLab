# MOTOR_PROP: un motor cuya materia prima sirva en cuentas prop (diseño, 2026-12-05)

Estado: DISEÑO — sin corridas. Fija la arquitectura, la materia prima y el orden de fases. Cada fase con desenlaces va a llevar su propio
pre-registro. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

- **Pedido de Nico (2026-12-05):** «seguir trabajando en un motor con materia prima (mecanismos, lógicas, bloques, módulos) apta para que
  arroje estrategias que sí sirvan en propfirms […] los caminos son: estrategias que operen seguido o muchas estrategias poco frecuentes
  decorrelacionadas».
- **Antecedentes:** `python tools/antecedentes.py` y `docs/research/FACTORES.jsonl`. Las citas de abajo son ids de factores.

## 1. Qué aprendimos y condiciona el diseño

| Lección | Evidencia | Consecuencia |
|---|---|---|
| En intradía, el bruto existe pero la fricción se lo come | ORB5 +0,073 R bruto en HOLDOUT A5 y neto < 0 (F-ORB5-BRUTO-ESTABLE); Dual Thrust +0,05 bruto y +0,005 neto (externas A5); NYO informa pero no paga (F-NYO-RUPTURA-INFORMA-NO-PAGA) | Cada bloque declara su **fricción en R antes de mirar retornos**. Se descarta si supera 0,08 R. Palanca: stop grande frente a la fricción |
| La materia prima genérica no tiene dirección | Grilla masiva NQ 0/6.930 (F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO); generador v3 sin ventaja (F-PROCESO-GENERADOR-V3-SIN-VENTAJA); MetaSimu en futuros 0,15 (F-METASIMU-FUTUROS-SIN-MATERIA-PRIMA) | Sólo bloques con mecanismo y fuente, parámetros de la fuente, **sin grillas** |
| Elegir la canasta frecuente entre muchas celdas da ruido | p de selección 0,985 (F-FRECUENCIA-POR-SELECCION, NO_REPETIR) | La selección va dentro del proceso y se mide contra placebo; nunca la mejor canasta sobre datos ya mirados |
| La prima de los índices está de noche | Noche +0,067 ATR (t 3,72) contra sesión regular −0,005 (F-C2VZ-VENTAJA-NOCTURNA). La versión de sesión CME (18:00 → 16:40 ET) es PISTA_VIVA, bruto +0,084 (F-C2VZ-GLOBEX-SESION-CME) | **Ventana de sesión CME completa:** entrar desde la reapertura de las 18:00 y salir antes de las 16:40 ET. Es intradía para la prop (el día de operación empieza a las 18:00), así que entran mecanismos diarios |
| Las intradía de índices son casi una sola apuesta | Correlación mensual 0,6–0,7 entre carteras locales (F-CARTERAS-LOCALES-INTRADIA-REDUNDANTES). T, R, Z-banda y RQ5 en cambio quedan entre −0,05 y 0,27 (F-CANASTA-T-R-Z-RQ5-DIVERSIFICA) | La decorrelación se busca por **mecanismo y horario**, no por instrumento. Tope de correlación diaria dentro del selector |
| En props, la gestión simple gana y el DLL intradía manda | 1 micro por estrategia, 1/N (F-GESTION-PROP-SIMPLE-GANA); simular sólo cierres infla (F-SIM-PROP-SOLO-CIERRE-SESGADA); el DLL intradía baja el EV de los tamaños grandes un 35–40 % (F-PROP-POR-MES-VS-POR-INTENTO-B/C) | El simulador de cuenta es `tools/cartera_lucid.py`, calibrado, con mínimo intradía y DLL. Tamaño fijo de 1 micro |
| Más operaciones sirven si el R/mes no cae | AtrPhase: R/op baja y R/mes sube (F-FRECUENCIA-PROP-R-POR-MES); en Z no | Se compara por **R/mes, t mensual y % de meses positivos**, no por R/op |
| Una regla rara no se decide nunca | Holdouts con potencia 0,05–0,15 que no decidieron nada (F-FRECUENCIA-MINIMA) | El camino «muchas poco frecuentes» se evalúa **como canasta**, con potencia de canasta |

## 2. Arquitectura (reutiliza; no se escribe un simulador nuevo)

```
 contrato de cuenta ──► catálogo de bloques prop ──► generador (bloque × instrumento × lado) ──► universo de series diarias en R
   (ventana, micros,       (config/motor_prop/          (estrategias con contrato de tablas.py,         (ejecucion.py, costos.py)
    DLL, flat)              bloques.json)                 salidas de la familia corta)                            │
                                                                                                                   ▼
    forward NT8 ◄── HOLDOUT A5 (una apertura) ◄── simulador prop (cartera_lucid) ◄── selector anual (2 modos) ◄─┘
                                                     P(cobrar), EV/mes              medido como proceso contra placebo
                                                                                     (validador_proceso, NULO_DIR)
```

1. **Contrato de cuenta** (en código, en un módulo nuevo `edgelab/motor_prop/cuenta.py`):
   - toda tenencia empieza y termina dentro del mismo día de operación CME (18:00 → 16:40 ET); se verifica la regla de cada firma antes de
     operar;
   - tamaño de 1 micro por estrategia;
   - el DLL y el piso de la cuenta los aplica el simulador, no la estrategia.

   El generador rechaza un bloque cuya ventana viole el contrato.
2. **Catálogo de bloques** (`config/motor_prop/bloques.json`). Por bloque se declara:
   - mecanismo y justificación económica, fuente y año de publicación (`fechas_publicacion`), cómo podría refutarse;
   - ventana ET de entrada y de salida, y lados (pares L/S simétricos);
   - parámetros de la fuente, frecuencia esperada y fricción en R (fase 0);
   - estado de evidencia: banda `C1..C4` del calibrador V3 y factor citado.

   Las estrategias se escriben con el contrato de `edgelab/research/estrategias/*.py`: `senales(barras) → [{available_at, dir, stop_pts,
   target_pts, time_stop_min}]`, ejecutadas por `ejecucion.py`.
3. **Instrumentos** con costo medido en `costos.py`: ES, NQ, YM, RTY, GC, 6E y 6B.
   - EMD, CL, ZN, ZB, SI, HG y NG tienen costo **estimado**: entran sólo si Nico lo autoriza (K33).
   - Los bonos y la energía son la vía principal de decorrelación del camino «muchas poco frecuentes».
4. **Selector anual** (orígenes 2012–2025, sólo DESC+REP de A5, regenerado cada 12 meses como V3-T). Dos modos, ambos pre-registrados:
   - **FRECUENTE:** K = 3–5 estrategias de las que operan en ≥ 60 % de las sesiones; ≤ 1 por mecanismo.
   - **DIVERSIFICADO:** K = 6–9, con N_eff 3–6, el óptimo medido por el calibrador V3. Topes: ≤ 2 por mecanismo, ≤ 3 por instrumento y
     correlación diaria dentro de muestra ≤ 0,30 con lo ya elegido.

   En los dos modos se ordena por la t del R/mes dentro de muestra.
5. **Medida:**
   - fuera de muestra: R/mes, t mensual, % de meses positivos y caída máxima en R;
   - en la cuenta, con `cartera_lucid` (LucidFlex 25K/50K/150K, media tal cual y contraída): P(cobrar) y EV por mes neto del costo de
     evaluaciones.
6. **Validación del proceso:** `edgelab/metasimu/validador_proceso.py` contra 20 placebos NULO_DIR. Cada placebo conserva bloque, horario,
   dirección y frecuencia por mes, y sortea los días.
   - Una prueba por modo: 2 pruebas, con BH a q 0,10.
   - Después, una apertura del HOLDOUT A5 por modo y forward en papel en NT8.
   - Pagar una evaluación lo decide Nico.

## 3. Materia prima inicial: tres niveles

**A. Piezas con evidencia propia, ya miradas.** Entran al catálogo como piezas conocidas: se registra su estado. En la prueba del proceso
se marcan como vistas y se informa el resultado con y sin ellas.

| Pieza | Evidencia | Frecuencia | Nota |
|---|---|---|---|
| R AtrPhase NQ | +0,269 R neto, 16/19 años (F-R-ATRPHASE-EN-R) | alta | — |
| RQ5 NQ/ES/YM/RTY | +0,050 R/op, 54,7 ops/mes en DESC; HOLDOUT +0,027 NO_CONCLUYENTE | alta | bot `EdgeLabRQ5.cs` |
| SOM NQ y Franklin | SOM +0,04/+0,09 R; Franklin neto +0,082 en 2020–25 (F-SOM-QUANTLAB-NQ, F-SENALES-ESTABLES-SOM-FRANKLIN) | media | no transfiere fuera de NQ |
| T y Z-banda | pista fuerte en NQ | alta | **con licencia: no se portan a NT8**; quedan fuera del motor |

**B. Mecanismos diarios llevados a la ventana de sesión CME** (camino frecuente). Entran desde las 18:00 o desde la apertura y salen antes
de las 16:40.

| Bloque | Mecanismo y fuente | Evidencia previa |
|---|---|---|
| Prima nocturna de índices | Lou, Polk y Skouras 2019; Kelly y Clark 2011 | Noche +0,067 ATR, t 3,72 |
| IBS de sesión → sesión CME siguiente | Reversión de cierre extremo | El bloque calibra contra placebo (p_Fisher 0,014); versión sesión CME bruto +0,084 |
| Momento de la primera media hora → última media hora | Gao, Han, Li y Zhou 2018 | Existe el módulo `intraday_first_last_momentum.py`, sin medir en A5 con stop de fricción baja |
| Víspera de feriado y día de FOMC (desde la reapertura) | Ariel 1990; Lucca y Moench 2015 | +0,045 R neto (GEN_SESION2); pre-FOMC Sharpe 0,39 |

**C. Bloques decorrelados poco frecuentes** (camino diversificado):
- consolidación de la apertura con VWAP en CL: n 76, +0,178 R, banda C3;
- Dual Thrust en GC: +0,05 R neto;
- sesión de Londres en 6E y 6B (`london_asian_box_breakout.py`);
- fin de mes en ZN/ZF: POSIBLE en el libro, versión intradía de la última sesión;
- vencimiento de VIX y la semana de FOMC en los índices.

Los de CL y ZN dependen del permiso de costos estimados.

## 4. Fases

| Fase | Qué | Sin retornos | Salida |
|---|---|---|---|
| 0 | Escribir los bloques B y C con el contrato; causalidad por prefijo; ops/mes y fricción en R por bloque × instrumento; solapamiento de actividad entre bloques | sí (E0) | Catálogo con los que pasan fricción ≤ 0,08 R y la frecuencia declarada |
| 1 | Calibrar cada bloque nuevo contra su placebo en DESC, como hizo `mini_builder_paridad_placebo` | no (EF2) | Bloques `SUPERA_PLACEBO` habilitados |
| 2 | Proceso: selector anual de los dos modos contra 20 placebos, DESC+REP 2012–2025 | no (EF2–EF3) | 2 pruebas, veredicto por modo |
| 3 | Simulador prop sobre la salida fuera de muestra del proceso; HOLDOUT A5 (una apertura por modo) | no (EF4) | P(cobrar), EV/mes y cartera vigente |
| 4 | Portar a NT8 la cartera vigente (sin T ni Z), forward en papel en la cuenta demo | — | Decisión de Nico sobre evaluaciones pagas |

**Recursos:**
- fase 0 y fase 1 de índices corren acá, con M1 de NT8 local (15 futuros);
- las tablas de 18 años con muchos bloques van a Kaggle (`tools/tablas.py lanzar`);
- el Debian puede tomar la fase 1 en paralelo.

## 5. Justificación económica
La prop paga por trayectoria: llegar al objetivo sin tocar el DLL ni el piso. Eso premia el R por mes estable y castiga la varianza
concentrada.
- **Camino frecuente:** mecanismos con prima conocida que actúan casi todos los días (nocturna, reversión de cierre, momento intradía) dan
  N mensual alto.
- **Camino diversificado:** mecanismos de horario, activo y clase distintos dan muchas apuestas casi independientes con la misma
  frecuencia total.

La ventana de sesión CME recupera para la prop las primas que hoy sólo cobra Carril 2 en cuenta propia.

## 6. Cómo podría refutarse
- Fase 0: ningún bloque B o C pasa fricción ≤ 0,08 R con frecuencia útil. Entonces no hay materia prima prop más allá de las piezas A.
- Fase 2: el proceso no supera a sus placebos en ninguno de los dos modos (p > 0,10). Elegir con lo pasado no agrega nada a una exposición
  igual en días al azar.
- Fase 3: con media contraída, el EV por mes en la cuenta no supera al de «sin ventaja» por al menos el costo de las evaluaciones.

## 7. Decisiones de Nico (2026-12-05)
> «Lo ideal es intradía, pero usemos reglas generales; la idea es obtener edge y después vemos qué hacemos con eso. Construí sobre lo que
> ya hay, que es mucho.»

- **Ventana:** intradía, con cierre diario antes de las 16:40 ET (regla general de las props de futuros); nada de reglas de una firma en
  particular.
  - Los bloques de sesión CME (desde la reapertura de las 18:00) quedan como variante a medir aparte. No son el camino principal.
- **Instrumentos:** sólo con costo medido (ES, NQ, YM, RTY, GC, 6E, 6B). No se pidió autorizar costos estimados.
- **Objetivo:** edge neto, no un plan de cuenta. El simulador de prop (fase 3) se usa después.
- **Construir sobre lo existente.** La primera materia prima son las entradas de las 28 estrategias externas (114 variantes de
  `edgelab/research/estrategias/`). Murieron en EXTERNAS-28 por su stop de 1 minuto, no por sus entradas, y la fase 0
  (`tools/motor_prop_fase0.py`) las vuelve a medir con un stop de sesión, sin mirar retornos.

### Preguntas originales (quedan como referencia)
1. Confirmar en las reglas de las firmas objetivo que se puede mantener una posición desde la reapertura de las 18:00 hasta las 16:40 ET
   del mismo día de operación. Es el supuesto que habilita el bloque B.
2. Autorizar o no costos estimados (K33) para CL, ZN, ZB y EMD, que son la principal vía de decorrelación del camino C.
3. Firmas y tamaños objetivo (LucidFlex 25K/50K/150K u otras), para fijar el simulador de la fase 3.

## 8. Adenda E0-b (2026-12-05, escrita antes de calcular; sigue sin retornos)
**Qué se vio en E0 (NQ, ES, YM y RTY terminados; GC, 6E y 6B en curso):**
- Con el stop de sesión (0,5 × ATR diario), las 114 variantes pasan la fricción contra el riesgo en los cuatro índices (mediana 0,02–0,07 R).
- La regla declarada también exige fricción ≤ 0,08 contra el movimiento mediano hasta la salida. Esa parte falla: sólo pasan 4 variantes
  de Dual Thrust en RTY.
- La causa es la salida, no la entrada. Las externas cierran por tiempo a los 120–180 min (más objetivo y stop), con un movimiento
  mediano de ≈ 0,2 del stop de sesión. La regla no se afloja: queda como veredicto de la geometría E0-a.

**Geometría alternativa E0-b, declarada ahora.**
- Misma vela de entrada y dirección.
- Stop de sesión 0,5 × ATR.
- **Sin salida por tiempo:** se mantiene hasta el cierre plano de las 16:40 ET.
- Una posición por sesión, la primera señal del día.
- La regla de paso es la misma (fricción/riesgo ≤ 0,08, fricción/recorrido ≤ 0,08, ≥ 1 operación por mes).

**Justificación económica:**
- Es la «palanca de diseño» de `FACTORES_CON_VENTAJA` (stop grande frente a la fricción) llevada a la salida.
- La entrada sólo elige el día y el lado. Lo que paga la fricción es el recorrido de la sesión.

**Cómo podría refutarse:** si E0-b tampoco deja variantes, las entradas externas no sirven como materia prima intradía en estos
instrumentos, y el motor depende de las piezas A y B (§3).

**Riesgo declarado:** E0-b se eligió después de ver la métrica de recorrido de E0-a. Esa métrica no contiene retornos con signo, y E0 es la
etapa prevista para ajustar la geometría a la fricción. Igual, las dos geometrías cuentan como especificaciones distintas en la fase 1.
Las señales se guardan (`data/motor_prop_fase0/<INST>_parcial/<variante>_senales.npz`) para no recalcularlas.
