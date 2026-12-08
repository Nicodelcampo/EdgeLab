# Auditoría de bloques del Mini-Builder contra los mecanismos de EdgeLab (paso 1, 2026-12-08)

Estado: VIGENTE — auditoría sin retornos (target-free): sólo disparos de señal en meses DESC de A5; no cuenta pruebas. Pedido de Nico
(2026-12-08): determinar si los bloques que Antigravity extrajo de los mecanismos con señal se usaron y probaron en el Mini-Builder, si
son todos y si están bien traducidos; incluir los mecanismos que ya forman parte de estrategias rentables, no sólo los que dan señal.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Herramienta: `tools/auditoria_bloques_builder.py` (paridad de disparos bloque contra regla fuente y tasa de activación de cada bloque).
  Datos: `PARIDAD.json` y `TASAS.json`.

## Conclusión

1. **El catálogo de Antigravity (v1, 3-dic) no es una extracción de las estrategias de EdgeLab.** De 23 contextos y gatillos, 9 citan un
   paper y 14 citan EdgeLab, pero los 14 tienen el nombre del mecanismo y no su regla: sin el filtro, sin la salida, en otra resolución.
2. **Los dos mecanismos de Carril 2 que entraron están mal traducidos, y medido:**
   - IBS v1 (`GAT_IBS_EXTREMO_LONG`) se calcula en cada barra de 1 h: dispara en el 86 % de las sesiones contra el 9 % de la regla. Sólo el
     8 % de sus disparos son días de Carril 2.
   - IBS diario (v2, corrección propia) recupera el 82–85 % de los días de la regla, pero dispara el doble: le falta el filtro de VIX > SMA100.
   - Fin de mes: ninguno de los tres bloques (v1, v2, v3) coincide en un solo día con `C2_TOM` (entrada 5.º día hábil antes del cierre).
     v1 dispara en todas las barras de los dos últimos días; v2/v3 en el penúltimo. Son otras ventanas.
   - El gatillo de reversión diaria no es ni Turnaround Tuesday (15 % de coincidencia) ni Double Seven (24–29 %).
3. **Un bloque estuvo muerto en todas las corridas:** `CTX_COMPRESION_IV_LOCAL` (la parte de volatilidad implícita de Carril 2) espera una
   serie `IV_LOCAL` que el cargador nunca trae; dio «falso» en el 100 % de las barras. Las reglas con ese contexto nunca operaron, y
   ocuparon lugares de la grilla (también en las 990 reglas de METODO_HOBBIECODE). Otro es casi trivial: `CTX_VOL_TARGET_INVERSE` activo
   en el 90 % de las barras.
4. **Faltan casi todas las reglas de las estrategias que se operan o se quieren operar.** De las 16 patas selladas de Carril 2 entraron 0
   bien traducidas; de los mecanismos PROBABLE/POSIBLE de `EDGES_PROBABLES.md`, sólo SOM, Franklin y RQ5 (con NYO e IBS) entraron, en el
   builder intradía, con entrada fiel y salidas genéricas.
5. **Las salidas no son las de los mecanismos.** El builder usa un menú común (horizonte fijo, stop/objetivo, trailing). Carril 2 sale por
   estado (IBS > 0,8, cierre > máximo previo, cierre = máximo de 7, VIX vuelve a la banda); SOM sale con trailing de EMA 120; Franklin con
   stop en el rango 09:30–10:00 y 2R. Una entrada buena con la salida de otro mecanismo es otra regla.

Lectura: los resultados negativos del builder (MEJORAS, TRANSFERENCIA, INTRADÍA, hobbiecode) **no** midieron los mecanismos de las
estrategias de EdgeLab. Midieron bloques genéricos con nombres de esos mecanismos. Eso no los vuelve positivos: deja la pregunta abierta.

## Paridad de disparos (DESC de A5, sesiones CME)

| Bloque del builder | Regla fuente | ES: fuente / bloque / ambos | Recall de la fuente | Precisión del bloque |
|---|---|---|---:|---:|
| `GAT_IBS_EXTREMO_LONG` (v1, Antigravity) | `C2_IBS` | 265 / 2.586 / 222 | 0,84 | 0,09 |
| `GAT_IBS_DIARIO_LONG` (v2) | `C2_IBS` | 265 / 489 / 222 | 0,84 | 0,45 |
| `GAT_REBALANCEO_TOM_LONG` (v1) | `C2_TOM` | 144 / 258 / 0 | 0 | 0 |
| `GAT_TOM_DIARIO_LONG` (v2) / `GAT_TOM_VENTANA_LONG` (v3) | `C2_TOM` | 144 / 123 / 0 | 0 | 0 |
| `GAT_REV_DIA_DIARIO_LONG` (v2) | `C2_TT` | 195 / 192 / 29 | 0,15 | 0,15 |
| `GAT_REV_DIA_DIARIO_LONG` (v2) | `C2_D7` | 352 / 192 / 103 | 0,29 | 0,54 |

NQ y YM dan lo mismo (recall IBS 0,82–0,85; TOM 0; TT 0,13–0,14; D7 0,24–0,29): `PARIDAD.json`. Un bloque bien traducido debería dar
recall y precisión ≥ 0,95 contra su fuente (las diferencias aceptables son de calendario y de hora de corte).

## Inventario: mecanismo → ¿está en el builder?

Niveles de `docs/cartera/EDGES_PROBABLES.md` y estado de `docs/cartera/CANASTAS_VIGENTES.md`.

| Mecanismo (fuente) | Nivel / uso | En el builder | Traducción | Qué falta |
|---|---|---|---|---|
| Carril 2 — `C2_IBS` (`tools/carril2.py`) | PROBABLE, 2 patas selladas | v1 y v2 | Mala (v1) / parcial (v2): sin VIX > SMA100, salida genérica | Filtro de VIX y salida por estado |
| Carril 2 — `C2_D7` Double Seven | 3 patas (ES, NQ, GC) | No | — | Todo |
| Carril 2 — `C2_TT` Turnaround Tuesday | 3 patas | No | — | Todo |
| Carril 2 — `C2_TOM` T−5 → T+3 | 3 patas (NQ, YM, RTY) | No (los TOM del builder son otra ventana) | 0 % de coincidencia | Todo |
| Carril 2 — `C2_VBB` pico de VIX/VXN | 3 patas | No (el contexto de IV estaba muerto) | — | Serie de VIX/VXN en el cargador |
| Carril 2 — `C2_ROT` rotación mensual ES/GC | 2 patas | No | — | Razón mensual ES/GC |
| Carril 2 — `C2_VZ`, `C2_EVRP` | lote 2 (no sellados) | No | — | VIX, VIX9D, VXN |
| Tesoros fin de mes (`tools/tesoros_fin_de_mes_20261130.py`) | POSIBLE, forward | No (TOM del builder es de índices, otra ventana) | — | Regla en ZN: antepenúltimo → último día hábil |
| Pre-FOMC (`tools/pre_fomc_limpio_20261127.py`) | POSIBLE | No (excluido: < 2 ops/mes) | — | Calendario FOMC; vale como contexto, no como gatillo |
| MVC1, tendencia no-equity (`MACRO_CTA_VRP_20Y`) | POSIBLE | Parcial: `GAT_TSMOM_*` | Signo del retorno medio, sin escalar por volatilidad ni cartera | Escalado por vol y universo no-equity |
| Macro RP (RP4, curva y crédito en ETF) | PROBABLE | No | — | Datos de ETF de crédito (fuera de M1NT8); la pata de curva (ZN/ZB) es construible |
| SOM (`quantlab_mt5/session_open_momentum.py`) | POSIBLE | Builder intradía | Entrada fiel; salida genérica (sin trailing EMA 120 ni factor adaptativo) | Su salida |
| Franklin (`estrategias_scrapeadas.franklin`) | POSIBLE | Builder intradía | Entrada fiel; stop/2R aproximado (`STOP_OBJ`) | Stop en el rango 09:30–10:00 exacto |
| RQ5 banda de ruido (`edgelab/research/rq5_regimen.py`) | POSIBLE, NT8 | Intradía fiel en forma; v1 `GAT_BANDA_RUIDO` no lo es (usa el cuerpo de cada vela) | v1 mala; intradía parcial (k = 1, sin su stop) | Su stop `max(s·ATR20, 0,5·banda)` |
| Compresión de volatilidad (`F-COMPRESION-VOL-CRECE`) | pista | `CTX_COMP_ATR_BAJA` | Plausible (ratio de ATR) | Paridad contra la fuente |
| OFI, CM4, Cripto V3 | PROBABLE (cripto) | No: viven en `edgelab/cripto_builder_v2.py` (otro builder, Binance) | — | Universo cripto, no M1NT8 |
| Motor V2 / V3-T | PROBABLE | No aplica: es un proceso de selección de primas, no un bloque | — | — |
| T, R, Z, A20 (FundedSync, Cartera B) | NQ_TR POSIBLE | No | — | Excluidos: lógica de un producto con licencia |
| Cartera v2/v3: CVGAP, U1 racimos/zonas, CONF-CVR, PREAPERTURA, DRC, AVCL | papel/forward | No | — | REFUTADA_ATRAS en M1 2006+ (−193 R, `VEREDICTO_M1_20261117.md`); dependen de indicadores NT8 propios |

## Cómo no equivocarse con la combinatoria (pedido de Nico: «probar realmente el universo de combinaciones rentables sin errores ni sesgos»)

Los errores de esta auditoría son justamente los de una combinatoria grande: bloques que no disparan, que disparan siempre, o que llevan el
nombre de un mecanismo sin su regla, y que se combinan por miles sin que nada lo avise. Antes de cualquier corrida del builder nuevo:

1. **Compuerta de paridad por bloque.** Todo bloque que dice venir de una regla de EdgeLab pasa recall y precisión ≥ 0,95 contra su fuente
   (`tools/auditoria_bloques_builder.py`), con test que lo fija. Sin paridad no entra.
2. **Compuerta de tasa.** Un bloque activo en < 0,5 % o > 80 % de las barras se rechaza (muerto o trivial), y un dato opcional que falta
   corta la corrida en vez de devolver «falso».
3. **Universo enumerado antes de mirar.** El pre-registro lista todas las combinaciones permitidas (mecanismo × contexto × salida propia),
   su número y su número efectivo (correlación entre reglas). La búsqueda es sobre esa lista entera; nada se agrega después.
4. **Lado y salida de cada mecanismo fijos.** Sin lados libres (evita «ventas en tendencia alcista») y sin intercambiar salidas entre
   mecanismos salvo como variante declarada.
5. **El nulo corre la búsqueda completa.** Cada placebo (dirección, y momento con el mismo lado) repite todo el proceso de elección; así el
   sesgo de selección del universo grande queda dentro de la comparación.
6. **Se compara contra lo simple.** La combinación tiene que superar al mecanismo solo y a la canasta de mecanismos con pesos fijos, en
   R/mes y consistencia (línea «Frecuencia:»), no sólo a las nulas.
7. **Se publica el paisaje completo** (todas las celdas), con diagnóstico de grilla y episodios; nada se elige por el máximo aislado.

## Siguiente (paso 2: decisión)

La condición del plan se cumple de sobra: hay al menos 8 mecanismos de estrategias vigentes que nunca entraron bien (D7, TT, TOM T−5, VBB,
ROT, IBS con VIX, Tesoros fin de mes, la pata de curva de Macro RP) y 3 intradía con salidas genéricas (SOM, Franklin, RQ5). Propuesta:
catálogo v5 de mecanismos con paridad ≥ 0,95 y sus salidas propias, las compuertas 1–2 en código y test, y recién después el pre-registro
de la corrida con el universo enumerado (3–7).

**Hecho (2026-12-08):** catálogo v5 con 50 mecanismos D1, compuertas en código y test, y pre-registro de la corrida con el universo
enumerado: `docs/research/catalogo_mecanismos_v5_20261208/CATALOGO.md` y `PREREGISTRO.md`.
