# Auditoría de profundidad: generador de regímenes, U1-CRUZADO en R, N0 y ZGAP M15

Estado: VIGENTE — auditoría sin lecturas nuevas de holdout. Usa DESC+REP de A5 (ya leídos por las corridas auditadas) y el
resultado ya publicado del holdout terminal de U1-CRUZADO. No es una campaña: no elige candidatas ni registra pruebas nuevas.

Fecha: 2026-12-08 · Herramienta: `tools/auditar_generador_pool_curado.py` · Datos: `RESULTADOS_AUDITORIA.json`

Audita lo hecho entre el 2026-12-07 y el 2026-12-08:
- el mapa del proceso de U1 (`motor_regimen_2etapas_20261207/MAPA_PROCESO_U1_Y_MOTOR_REGIMEN.md`);
- la calibración del generador (`calibracion_generador_20261208`);
- la apertura de SEGUNDO_INTENTO_NQ;
- la re-corrida macro.

La pregunta de fondo es la de Nico: **¿se puede distinguir un régimen real de un sobreajuste, y tener un generador validado
que produzca estrategias de régimen?** Para responderla, primero hay que saber si lo medido hasta acá valida al generador o
a otra cosa.

## 1. G3 no demostró habilidad de selección: lo que se midió es la curaduría del pool

G3 (una etapa, meseta, `max_corr` 0,45) ganó la calibración con +61,9 R, Sharpe 0,84 y `p_regimen` 0,05. El pool del que
elige son 142 estrategias:
- 100 sobrevivientes del proyecto (`SERIES_DIARIAS`: T, R, Z, SOM, Franklin y sus variantes). Se eligieron a lo largo de
  meses de investigación con datos hasta 2026.
- 42 finalistas de los Tiers, elegidas con DESC de 2018–2026.

Las dos fuentes contienen información posterior a cada fold del walk-forward (2021–2026).

El nulo usado (volteo de signo por sesión) también destruye esa información, así que no puede separar «el generador elige
bien» de «el pool ya venía elegido». El nulo correcto para el generador es **elegir al azar, del mismo pool y en cada fold,
la misma cantidad de estrategias** (400 réplicas):

| Selección (mismos folds, mismo pool) | Sharpe total | Sharpe días DESC (811) | Sharpe días REP (255) |
|---|---:|---:|---:|
| **G3** | **0,84** | **0,34** | **2,14** |
| Todas las activas en IS, sin elegir | 0,80 | 0,63 | 1,30 |
| Azar entre activas en IS (mediana) | 0,27 (p de G3 0,095) | 0,16 (p 0,36) | 0,63 (p 0,035) |
| Azar entre las de R positivo en IS (mediana) | 0,59 (p de G3 0,30) | 0,48 (p 0,62) | 0,98 (p 0,085) |

Lectura:
- G3 rinde lo mismo que no elegir nada (0,84 contra 0,80).
- Contra «elegir al azar entre las que venían ganando», p = 0,30.
- En los días DESC rinde **peor** que la regla ingenua.
- Su ventaja aparece sólo en los días REP.

Contribución al R de G3:

| Origen \ Bloque | DESC | REP |
|---|---:|---:|
| Pool del proyecto | +21,1 R | +37,7 R |
| Finalistas Tier | −3,1 R | +6,1 R |

El 70 % del R viene del 24 % de los días (REP).

**Los meses REP son anómalamente buenos para el pool del proyecto, y sólo para él.** Por operación-día activa, el pool del
proyecto rinde 0,226 R en REP contra 0,064 R en DESC. Permutando 2 de los 9 meses no-holdout de cada año como «REP» (5.000
réplicas), la brecha observada tiene p = 0,052. Los Tiers no muestran brecha (p 0,74). La brecha la sostienen pocos meses
(2021-04, 2022-10, 2023-11, 2025-05).

Hay dos lecturas posibles y esta auditoría no las separa:
- suerte de calendario a p ≈ 0,05;
- **fatiga de REP**: las estrategias que sobreviven en el pool son, en parte, las que anduvieron bien en REP. REP se usó
  para «confirmar» pares de meseta, para el rescate de los Tiers, para el motor unificado y para la calibración.

Con cualquiera de las dos, el resultado de G3 no sirve como validación del generador.

**Corrección de alcance:**
- El factor `F-CALIBRACION-GENERADOR-G3` baja de PISTA_VIVA a EN_SEGUIMIENTO.
- El «Control 1 Etapa» del motor unificado (+134 R, Sharpe 1,84) tiene el mismo problema y no muestra que una etapa sea
  mejor que dos.
- La única validación limpia de un generador en el repo sigue siendo la del **Pool B** de
  `motor_regimen_2etapas_20261207`. Ahí las estrategias se generaron desde cero, sin curaduría:
  - selección de 1 etapa: Sharpe −0,25 (sobreajuste);
  - 2 etapas: +0,58, `p_regimen` 0,06.
  - Ojo: ese mismo nulo dejaba pasar 0,26 falsas sobrevivientes por fold contra 0,19 reales.

## 2. Qué separa régimen de sobreajuste: el pool tiene que ser «as-of»

Para validar un generador hay que reproducir lo que habría hecho en cada fecha **con lo que existía en esa fecha**. Si el
pool lo armó una búsqueda que miró el futuro, el walk-forward hereda esa mirada. Tres reglas concretas para el motor:

1. **Pool as-of.** El universo de cada fold se genera en el fold, desde grillas crudas (como el Pool B). Las series
   curadas (`SERIES_DIARIAS`, finalistas de los Tiers) sólo sirven como tablero operativo, nunca para calibrar el generador.
2. **Nulo de selección, no de signo.** El generador se compara contra elegir al azar la misma cantidad dentro del mismo
   pool as-of. El volteo de signo responde otra pregunta («¿hay algo en el pool?»).
3. **Arquitectura evaluada fuera de REP.** Elegir entre G1–G4 es otra selección (multiplicidad 4). Se compara en DESC o en
   forward, y REP queda para la confirmación de familias, que es su uso declarado.

Con esto, la pregunta de Nico tiene una forma medible. Un generador está «validado como generador de regímenes» cuando,
en el pool as-of:
- sus elegidas rinden más que las elegidas al azar en los meses siguientes a cada fold;
- esa ventaja decae con la edad de la elección (la firma de un régimen: vida media medible);
- esa ventaja no viene de una sola parte del calendario (estabilidad por bloque y por año).

Sobreajuste es lo contrario: la ventaja sobre el azar está sólo dentro de la ventana de elección y vale ≈ 0 desde el día
siguiente.

## 3. Tasa de acierto del método «barrido → top-K → réplica» en este repo

La idea de que el barrido que «falló el nulo» igual sirve se apoya en un solo caso: U1-CRUZADO. Para estimar qué tan
seguido el método produce algo real hay que contar todos sus intentos, no el que salió.

| Programa (07–08 dic) | Familias | Sobreviven | Mejor resultado |
|---|---:|---:|---|
| Tier 1A en A5 | 7 | 0 | 1B CVGAP2 NQ→ES +0,107 R (n 22, p 0,12) |
| Tier 1B en A5 | 7 | 0 | todas con p_Simes ≥ 0,94 |
| Tier 2/3 en A5 | 10 | 1 a holdout | SEGUNDO_INTENTO_NQ, **rechazada** en HOLDOUT A5 (−0,107 R) |
| Macro M5/M15 en A5 | 11 | 0 (1 pista débil) | ZGAP NQ M15, p 0,05 |
| **Total** | **35** | **0 confirmadas** | |

Lo que eso dice del método:
- Con 35 familias, una tasa de pistas de ≈ 1/35 es lo que produce el azar con α 0,05 dentro de cada familia.
- El método todavía no mostró una tasa de acierto por encima de la base.
- U1 sigue siendo la única confirmación (§4), y su variante «sensor en USATECH» se agregó **después** de ver REP: es
  descubrimiento, no método.

Esto no refuta la idea de los regímenes. Dice que la evidencia a favor del **método** es un caso. Lo que la resuelve es el
experimento del §2 sobre un pool as-of: el generador produce N estrategias por fold y se mide qué fracción rinde fuera de
su ventana.

## 4. U1-CRUZADO en R (holdout terminal 2026-10-01 a 2026-12-03, ya publicado)

| Medida | Valor |
|---|---|
| Operaciones / sesiones | 79 / 26 |
| R total (R medio) | +7,00 R (+0,089) |
| t por sesión en R (en puntos) | 1,78 (2,14) |
| p de volteo de signo por sesión, en R (100.000) | 0,043 |
| R medio por tercio de stop (chico / medio / grande) | +0,056 / +0,065 / +0,146 |
| Spearman(stop, R) | +0,30 |
| R sin la mejor sesión | +5,25 R |

Respuesta a la pregunta de Nico:
- **No es un sesgo de puntos.** Es positivo en los tres tercios de stop y sobrevive a quitar la mejor sesión.
- La evidencia en R es más débil que en puntos (t 1,78 contra 2,14), porque las ganancias se concentran en stops grandes.
- El tamaño fijo de 1 micro que «gana» en el estudio de asignación de riesgo explota justamente esa correlación. Se eligió
  mirando OOS, así que queda como hipótesis de sizing a pre-registrar, no como regla.

## 5. N0_r2_ah2_d0_CONF_2R: ¿vale la pena indagar el «REP malo, holdout bueno»?

Medias netas 18–26 publicadas, con el error estándar deducido del p por sesión:

| Bloque | n | R medio | se |
|---|---:|---:|---:|
| DESC | 207 | +0,163 | 0,094 |
| REP | 72 | −0,134 | 0,153 |
| HOLDOUT A5 | 105 | +0,206 | 0,117 |

Combinación de efecto fijo:
- **Los tres bloques:** +0,121 R (z 1,83). Heterogeneidad Q 3,5, p 0,17: el REP negativo es compatible con ruido alrededor
  de un efecto chico.
- **Sin DESC**, donde N0 fue elegida como pareja y por eso está inflada: REP+HOLDOUT da **+0,081 R, z 0,87**.

Conclusión:
- No es curioso. Con estos n, un mismo efecto de ≈ +0,08 R produce de vez en cuando un bloque en −0,13 y otro en +0,21.
- El número del holdout no es evidencia nueva a favor de N0. Además, el holdout de la familia ya se gastó en la primaria,
  así que N0 no se puede rescatar con él (sería elegir mirando).
- Lo que sí vale indagar es el **mecanismo**: por qué la primaria y N0 (corr +0,07) reaccionan distinto. El dato que
  decide es el forward, con N0 congelada.

## 6. ZGAP NQ M15: antes de abrir su HOLDOUT A5

- **Multiplicidad.** Fue la mejor de 11 familias macro (p_Simes 0,0504). La familia ZGAP ya se había medido en M1 (Tier
  1A: 2A y 2B) y en M5. BH sobre las 11 familias macro da **q mínimo 0,55**. Dentro de su programa es una pista, no un
  hallazgo.
- **Potencia** (K27; plan exigido ≥ 0,8). Con el n esperado en HOLDOUT A5 (≈ 980 operaciones, 3 meses de holdout por cada
  2 de REP) y un se de ≈ 0,056 R:

  | Efecto verdadero | Potencia (α 0,05 unilateral) |
  |---:|---:|
  | +0,112 (el observado) | 0,64 |
  | +0,080 | 0,42 |
  | +0,056 (contraído a la mitad) | 0,26 |

  **No llega a 0,8 ni con el efecto observado**, que además está inflado por haber elegido la mejor de 11.
- **Recomendación.** No abrir todavía. Primero, sumar N de mecanismo idéntico **pre-registrado antes de mirar**: ZGAP M15
  en ES e YM y el ancho M30 que está corriendo `profundizar_zgap_macro_a5.py`. Eso vale sólo si se declara como canasta
  congelada antes de leer sus REP. Si no, cada instrumento extra es otra prueba y no suma potencia. Después, abrir una vez,
  con la canasta.

## 7. Mejoras concretas al generador y al simulador

1. `motor_regimen_2etapas`: un modo `pool_asof` que genere el universo de cada fold desde grillas crudas (el Pool B ya lo
   hace; generalizarlo). Rechazar en código calibrar arquitecturas con `SERIES_DIARIAS` o con finalistas de los Tiers.
2. Nulo de selección dentro del pool como prueba primaria de cualquier generador (la función de `tools/auditar_generador_pool_curado.py`).
3. **Ledger de uso de REP por estrategia.** Contar cuántas veces REP de A5 se usó para decidir sobre una serie que después
   entra a un pool. Un pool cuyo REP esté gastado no se mide en REP.
4. **Firma de régimen.** Reportar para cada generador la curva «ventaja sobre el azar en función de los meses desde la
   elección». Régimen: positiva y decreciente, con vida media. Sobreajuste: ≈ 0 desde el mes 1.
5. Tasa de acierto del método como métrica de primera clase: familias intentadas, familias que pasan cada etapa y
   confirmadas. Un método vale por su tasa, no por su mejor caso.

## Diagnóstico de mecanismo

- **G3:** el mecanismo propuesto (elegir mesetas decorrelacionadas en régimen) no se distingue de elegir al azar dentro de
  un pool curado.
- **U1-CRUZADO:** el mecanismo (zonas de desequilibrio del CFD 24h ejecutadas en NQ) mantiene signo en R y en cada tercio
  de stop.
- **N0:** su efecto combinado sin el bloque de selección es ≈ +0,08 R con z 0,9.
