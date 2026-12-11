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
