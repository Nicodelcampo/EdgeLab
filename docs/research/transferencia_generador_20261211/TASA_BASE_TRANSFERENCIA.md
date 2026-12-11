# TRANSFERENCIA_GENERADOR: tasa base de la transferencia y cola pendiente (diagnóstico, 2026-12-11)

Estado: DIAGNÓSTICO descriptivo, no prueba: no lee precios ni suma ensayos. Fuente: `docs/research/FACTORES.jsonl` (último estado de cada
factor cuyo id, factor o familia habla de transferir un mecanismo a otros mercados) más el [RESULTADO.md](RESULTADO.md) de hoy. La
clasificación dentro / entre clases es manual; cada renglón nombra su factor para que se pueda revisar.

Pregunta: después de medir la transferencia de TESOROS y PRE_FOMC, ¿conviene armar otro lote de transferencias del libro o cambiar qué
hace el generador con ellas?

## 1. Transferencias medidas en el proyecto
| Mecanismo → mercados | Clase | ¿Sobrevivió? | Factor |
|---|---|---|---|
| SOM → MidCap, Russell | misma | sí (pista) | F-SENALES-ESTABLES-SOM-FRANKLIN |
| Carril 2 → EMD | misma | sí (en seguimiento) | F-CARRIL2-EMD-VIRGEN |
| Carril 2 → índices de otros países | misma | sí, decae después de 2009 (pista) | F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO |
| Compresión de vol (VIX de EE. UU.) → índices no EE. UU. | misma | sí (en seguimiento) | F-GLOBAL-VOLCOMP-M1DK-B |
| PRE_FOMC → EMD, RTY | misma | débil (t 0,8 y 0,56) | F-PRE-FOMC-LIMPIO-20Y |
| Z → RTY, EMD | misma | no, la réplica colapsa | F-Z-RTY-REP-COLAPSA |
| A20 → YM, RTY, EMD | misma | no | F-A20-NO-TRANSFIERE |
| T y R → índices europeos | misma | no | F-TR-NO-TRANSFIERE-EUROPA |
| R AtrPhase → fuera del NQ | misma | no | F-SENALES-ESTABLES-SOM-FRANKLIN |
| Carril 2 → ETF sectoriales y de países | misma | no desde 2009 | F-CARRIL2-ETF-NO-TRANSFIERE-DESDE-2009 |
| RQ5, Franklin, ES5N → YM, RTY | misma | no (sin ventaja propia) | F-MULTIACTIVO-INDICES-ORO-NO-DIVERSIFICA |
| Donchian GC → SI, HG | misma | no | F-DONCH-SOLO-ORO |
| Carril 2 → FX y materias primas | otra | no | F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES |
| Donchian GC → índices, tasas, FX, energía | otra | no | F-DONCH-SOLO-ORO |
| SOM → oro, euro | otra | no | F-SOM-TRANSFER-NO |
| Franklin, T, R → oro | otra | no | F-MULTIACTIVO-INDICES-ORO-NO-DIVERSIFICA |
| Mini-Builder → GC, 6E, CL, ZB | otra | no | F-MOTOR-MINI-BUILDER-NO-TRANSFIERE |
| TESOROS fin de mes → 12 futuros (hoy) | otra | no | [RESULTADO.md](RESULTADO.md) |
| PRE_FOMC → tasas, FX, metales, energía (hoy) | otra | no concluyente, con acierto: forward | [RESULTADO.md](RESULTADO.md) |

**Dentro de la clase: 5 de 12 sobreviven (uno débil). Entre clases: 0 de 6, más PRE_FOMC pendiente de forward.** Ninguna llegó a edge
promovido (el proyecto tiene 0).

## 2. Cola del libro (`docs/cartera/EDGES_PROBABLES.md`)
| Edge | ¿Queda transferencia sin medir que no choque con NO_REPETIR? |
|---|---|
| CARRIL2 | No: dentro de acciones ya medido (EMD, países, sectores); fuera de acciones es NO_REPETIR |
| C2VZ_GLOBEX | No: ya opera en NQ ES YM RTY y su señal es el VIX; la compresión de vol ya se transfirió a índices no EE. UU. |
| FXF3 | No: es fin de mes de TLT/IEF, el mismo mecanismo que TESOROS, que hoy no transfirió |
| PRE_FOMC | No: todo el universo M1 ya está medido (hoy y el 2026-11-28) |
| SOM_FRANKLIN, RQ5, NQ_TR | No: dentro de índices medido (NO_REPETIR multiactivo); oro y FX medidos |
| TESOROS_FIN_MES_LARGO | Sólo ZF y TLT/IEF, que ya tienen forward pre-registrado |
| CRIPTO_COMBO, CM4, OFI, CRIPTO_V3 | Fuera del M1 de futuros: otras monedas (no está en el dataset de Kaggle) |
| PRIMAS_CANASTA, MACRO_RP, MVC1, MOTOR_V2 | Ya son multiactivo por construcción |

El lote que propuse (CARRIL2, C2VZ_GLOBEX y FXF3) choca con estos antecedentes, así que no se corrió.

## 3. Qué cambia en el generador
- La transferencia no es una fuente de mecanismos nuevos: con el libro actual la cola está vacía y la tasa entre clases es 0 de 6.
- Sí es un **multiplicador de N** para cada mecanismo nuevo: hoy la canasta valió 4,4 y 5,0 mercados independientes. Por eso el
  generador ahora tiene `transferir.misma_clase` y `hipotesis(..., solo_misma_clase=True)`: cada mecanismo nuevo se pre-registra con su
  canasta de la misma clase desde el primer día, en vez de medirse en su mercado y transferirse meses después.
- Con los dos mecanismos de hoy esa canasta es vacía (toda su clase ya estaba mirada), lo que confirma que la prueba de hoy fue entre
  clases por construcción.

Aporte al referente: mide por primera vez la tasa base de la transferencia (5 de 12 dentro de la clase, 0 de 6 entre clases), cierra la cola
de transferencias del libro con su antecedente y convierte la transferencia en un paso automático de cada hipótesis nueva.

## 4. Revisión con la ronda 2 del generador (PR 211, mapa de potencia) y las subastas del Tesoro (2026-12-11, tarde)

Fuentes: `docs/research/generador_ronda2_20261211/RONDA2.md` y `RESULTADO_MAPA.md` en la rama `claude/generador-ronda2-20261211`
(sólo DESC), y [../literatura_subasta_tesoro_20261211/RESULTADO.md](../literatura_subasta_tesoro_20261211/RESULTADO.md).

**La tasa 5 de 12 dentro de la clase vale menos de lo que parece.** Los 5 que sobreviven son índices de acciones (EMD, RTY, MidCap,
índices de otros países). El mapa mide N efectivo 1,28 para los 5 índices de EE. UU.: pasar un mecanismo de ES a EMD o RTY es casi el
mismo dato. Esas transferencias cuentan como **robustez, no como réplica independiente** (decisión (b) de la ronda 2). Las únicas con
dato propio son las de índices de otros países (Carril 2, compresión de vol), y una decae después de 2009.

**0 de 6 entre clases es lo que predice el mapa.** Juntar clases diluye cuando el mecanismo vive en una sola (Equity 0,26 → 0,15 en la
canasta de 14). Hoy suma TESOROS fin de mes → 12 futuros (no) y queda 0 de 7, con PRE_FOMC pendiente de forward.

**PRE_FOMC entre clases sigue en forward, sin REP.** Son 8 comunicados por año (≈ 0,67 eventos por mes en DESC, menos después del filtro
A5). Con ≤ 1 evento por mes la ronda 2 manda forward con e-proceso o pre-muestra, no REP. Su canasta tuvo N efectivo 5,03 porque mezcla
clases, pero eso no la vuelve confirmable antes: la potencia por mes sigue chica. No se cambia la decisión `FORWARD_REGLA`.

**Las subastas del Tesoro se midieron dos veces hoy.** La ronda 2 (`subastas_tesoro_20261211`, familia SUBASTAS_TESORO, 2 pruebas,
costos propios más livianos) y esta tarea (`literatura_subasta_tesoro_20261211`, familia SUBASTA_TESORO, 2 pruebas, costos de
`costos.py`). Es el mismo mecanismo en los mismos meses DESC: **4 pruebas para una idea**, y así hay que leerlas. Las dos coinciden en
el fondo: la venta previa no paga y dos tercios o más de la pata larga posterior es el fin de mes. Esta corrida contesta la duda que dejó
la ronda 2: con el costo canónico, la parte fuera de fin de mes pierde neto (ZN −2,6 pb, ZB −0,7 pb por evento), así que **el forward
de V1 que recomendó la ronda 2 no suma nada propio**; lo que paga ya está en el forward de TESOROS_FIN_DE_MES.

**Qué cambia en el generador (aplicado en esta rama):**
- `transferir.canasta_que_suma(origen, candidatos, corr, minimo=0.2)`: arma la canasta de cada hipótesis sumando un mercado sólo si
  sube el N efectivo al menos 0,2, con la correlación del mapa (DESC, medida antes) y nunca con la de los eventos. Con el mapa:
  Equity_US → ES + RTY (N 1,20; NQ, YM y EMD suman < 0,08), Rates → ZN solo (ZB suma 0,07), FX → 6E + 6B (1,42), Metals → GC + HG
  (1,85; SI suma 0,06), Energy → CL + NG (1,96). Para tasas la canasta útil no está en el dataset: harían falta ZT/ZF o bonos de otros
  países con sus propias subastas.
- Orden del próximo lote (para el motor de hipótesis de la ronda 2, que es quien lo reparte): primero mecanismos económicos de 4 o más
  eventos por mes, o de baja frecuencia en Metals y Energy, donde la canasta sí suma; después todo lo demás. Un mecanismo de calendario
  en bonos que cae cerca del fin de mes se separa del fin de mes antes de contarse (lección de las subastas).
- Coordinación (aplicada en esta rama): cada mecanismo se mide en una sola familia. `tools/antecedentes.py` ahora lee también los
  pre-registros y los factores nuevos de los PR abiertos hacia foundation de los últimos dos días (sección «Ramas abiertas» y cola
  «ramas abiertas: …» en la línea final). Con la idea de las subastas devuelve `subastas_tesoro_20261211 (PR 211)` y
  `F-SUBASTAS-TESORO-CICLO`: habría frenado el duplicado. Sin red lo dice («sin consultar») y sigue; `--sin-ramas` lo apaga. El
  registro global también mira las otras ramas: `python tools/registro_global.py --total --proyecto` suma, sin escribir, las campañas
  que sólo existen en PR abiertos (una vez cada una), y `preregistrado` imprime esa cuenta al contar. El 2026-12-11 dio PR 211 +4
  pruebas (COT_LIQUIDEZ, SUBASTAS_TESORO) y PR 207 +8 (FORWARD_EPROCESO, FORWARD_REVERSION_INDICES).
