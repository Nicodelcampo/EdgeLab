# Auditoría de descartes y pruebas incompletas (2026-12-05)

Estado: AUDITORÍA — sin pruebas nuevas contadas. Pedido de Nico (2026-12-05): «revisa en qué otras partes de los proyectos recientes
podríamos estar descartando algo que no se conoce o no se probó bien y que podría ofrecer señal o utilidad. Sobre todo lo que pueda
multiplicar la diversidad de estrategias con la cantidad con la rentabilidad y reducir el esfuerzo por crear cada una».
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Fuentes: los factores PISTA_VIVA, EN_SEGUIMIENTO y NO_REPETIR desde el 2026-11-18 (`FACTORES.jsonl`), `DISENO_MOTOR_Y_GENERADOR_UNIFICADO_20261201.md`,
`config/generador/`, el catálogo del Mini-Builder y el código de los lectores de datos.

## 1. Error de medición encontrado: el continuo de futuros no estaba ajustado por roll (K68)

El M1 de NT8 (`edgelab-nt8-m1-futuros`) es `MergeNonBackAdjusted`. El día del cambio de contrato el precio salta por la diferencia entre
contratos. Las reglas intradía no lo ven, pero toda tenencia que cruce esa sesión suma el salto como si fuera ganancia o pérdida.

**Detector** (`edgelab/metasimu/roll_nt8.py`, sin retornos, sólo forma del dato): el empalme de NT8 reabre **fuera de la hora habitual**
tras ≥ 4 h de pausa (01:00 NY en bonos, divisas y energía; 22–23 h en metales e índices). Los feriados y fines de semana reabren a la
hora habitual. Con esa firma salen, 2006 → 2026-09:

| Producto | Rolls/año | Deriva de un comprado sin ajustar |
|---|---|---|
| ES, NQ, YM, RTY, EMD | 4 | ES +0,33; NQ +1,25; YM −0,09; RTY +1,20; EMD +0,18 %/año |
| ZN, ZB | 4 | −1,39; −1,26 %/año |
| 6E, 6B | 4 | +0,94; +0,23 %/año |
| GC, SI | 5–6, 5 | +2,53; +3,13 %/año |
| CL, NG | 12 | +5,63; +27,1 %/año |

El salto queda en 0 después de `ajustar` en las 83–218 sesiones de roll de cada producto (`tests/research/test_roll_nt8.py`).

**Quién lo usó:**
- **Carril 2:** la única pata confirmada **resiste** (`python tools/roll_nt8.py cruces <OPS>`):

  | Lote | REP antes | REP sin roll |
  |---|---|---|
  | 1 (2006–2025) | t 6,16 | 5,98 |
  | 2 (2006–2025) | t 4,32 | 4,13 |
  | 1, extensión a 2026-09 | t 6,24 | 6,01 |
  | 2, extensión a 2026-09 | t 4,70 | 4,39 |

  Lo único que cambia de tamaño es Double Seven en GC (0,090 → 0,052 R) y la rotación ES/GC (cruza un roll en un tercio de sus operaciones).
- **Motor V2/V3 del MetaSimu:** usa ES, NQ, YM, RTY, EMD y GC en D1 y H1 sin ajustar. La cartera vigente sólo tiene IBS en NQ y ES entre
  esos futuros (tenencia corta, mismo caso que Carril 2). Lo que falta medir es si, en orígenes pasados, eligió reglas de tendencia en GC
  o NQ por una deriva que no se cobra. Se mide como sensibilidad dentro de la corrida pre-registrada del MetaSimu en futuros (§3, paso 1).
- **Mini-Builder:** salida a 48 barras de 1 h, así que cruza pocos rolls. El efecto es del mismo orden que en Carril 2, no se re-mide.
- **Intradía** (T, R, Z, RQ5, Franklin, SOM, ORB, NYO, A20): no afectado.

Guardas: K68 en `ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md` y `LEER_ANTES_DE_CADA_CORRIDA.md` §8, y el cambio de medición
`CM-ROLL-FUTUROS-NT8` en `CAMBIOS_DE_MEDICION.jsonl` (`REMEDICIONES_CANDIDATAS.md`).

## 2. Lo descartado o incompleto que puede multiplicar estrategias

Ordenado por estrategias nuevas por unidad de esfuerzo. «Falla» es por qué no se probó bien.

| # | Qué | Falla | Qué multiplica | Costo |
|---|---|---|---|---|
| A | **MetaSimu en futuros multiclase** (14 futuros D1+H1 con roll ajustado) | Bloqueado por el roll; el universo V2 tenía 4 índices casi iguales (ρ 0,87, N_eff ≈ 1,1) | N_eff ×3–5: bonos, metales, energía y divisas en el mismo proceso que ya validó en HOLDOUT A5 | Bajo: generador y selector existen. Falta el lector de futuros (§3) |
| B | **Generador viable multiclase v3** (`config/generador/plantillas_multiclase_v3.json`) | Escrito el 1-dic, nunca corrido | 8 mecanismos de sesión × 9 futuros para cuentas prop (cierre ≤ 16:40), con control pasivo propio | Bajo: `tools/generador_viable.py generar` |
| C | **Validador de procesos** (`edgelab/metasimu/validador_proceso.py`) | Escrito, sólo aplicado al motor V2 | Valida una vez el proceso (generador, Mini-Builder, SQX) en orígenes pasados contra placebos: sus salidas ya no necesitan validación una por una, sólo forward | Medio: adaptar la entrada de cada generador |
| D | **Bloques del Mini-Builder mal especificados** | IBS, TOM y REV_DIA son mecanismos diarios calculados en cada barra de 1 h. TOM dispara en todas las barras de los últimos días. Las salidas CPU (stop/TP ancho, trailing) nunca entraron a la búsqueda. Sin paridad por bloque | Corregidos, son los mecanismos de Carril 2 dentro del motor validado (p_Fisher 0,029 en índices) | Medio: barras D1 de sesión (`barras_desde_m1(D, "D1")`), TOM de un disparo |
| E | **Mecanismos con señal fuera del catálogo del Mini-Builder** | SOM/Franklin, R AtrPhase, compresión de vol, C2_VZ, Pre-FOMC, Tesoros fin de mes, ruptura NYO | Cada uno como bloque gatillo/contexto se combina con todo el catálogo | Medio |
| F | **Pistas que sólo esperan más N, en instrumentos nunca mirados** | Gaussian H4 (RTY/EMD reservados), Z en RTY, Franklin días volátiles (YM/EMD/RTY/GC), pre-feriado (GEN-SESION2), ruptura tras rechazo del IB | Una prueba pre-registrada de canasta en RTY/EMD (ahora locales) junta potencia que ninguna tiene sola | Bajo–medio |
| G | **Hijo operable de LUX-IMB** | Reversión bruta estable 2006–2022 en NQ, medida sólo con stops de 0,2–0,5·D (fricción) | Stop amplio (fricción ≤ 0,08 R) o la zona como filtro de fades | Bajo |
| H | **RQ5 + RQ6 en ES+NQ** (F-ROBOQUANT-BRUTO-SIN-NETO) | Pre-registro pedido, nunca escrito | Dos reglas de baja correlación con la mañana | Bajo |
| I | **Salida del motor Mini-Builder como fábrica** | Validado en REP (p_Fisher 0,029), pero en DESC partido no le gana a sus nulas (MEJORAS, p 0,99): ventaja frágil | Recién después de corregir el catálogo (D, E) | — |
| J | **Cripto OI y Top-Trader L/S** | Sugerido el 27-nov, nunca medido | Frente no-OHLC ortogonal a XSMOM/OFI/CM4 | Medio (datos de data.binance.vision) |

Lo que **no** se rescata (descartado con potencia y por el mecanismo correcto): fade del borde del IB, escaleras de picos como señal,
confluencias de la primera media hora, filtros de contexto VIX/GEX/COT sobre T y RQ5, carry de funding cripto, transferencias de índices
como diversificador (F-MULTIACTIVO), FXF3 con pata vendida, MOTOR_V4 desmediado (89 % era fricción cancelada).

## 3. Plan (aprobado por Nico el 2026-12-05: pasos 1 y 2 del MetaSimu en futuros)

1. **MetaSimu en futuros (A + K68):**
   - lector `datos_fut` con los 14 futuros M1NT8 ajustados por roll, en D1 de sesión y H1, con costos canónicos (estimados declarados);
   - sin ETF ni pesos cruzados de ETF;
   - V2_ref y V3-T por origen anual en DESC+REP, contra el universo ETF (0,56 / 0,66);
   - sensibilidad: el universo V2 original con los futuros sin ajustar contra ajustados.
   - Pre-registro antes de correr.
2. **Bloques nativos (D):** IBS/TOM/REV_DIA en barras D1 de sesión, TOM de un disparo, salidas CPU dentro de la búsqueda; paridad de cada
   bloque contra su placebo en DESC.
   - **Estado (2026-12-05): construido, sin medir.** Catálogo `config/mini_builder/catalogo_bloques_v2.json` (v1 congelado):
     - `GAT_IBS_DIARIO_LONG`, `GAT_REV_DIA_DIARIO_LONG` y `GAT_TOM_DIARIO_LONG` calculan el OHLC de la sesión CME y disparan una sola
       vez, en la última barra de la sesión; TOM dispara una vez por mes. Reemplazan a `GAT_IBS_EXTREMO_LONG` y
       `GAT_REBALANCEO_TOM_LONG`, que se calculaban en cada barra de 1 h.
     - `SAL_SL_TP_ATR_DIR` y `SAL_TRAILING_ATR_DIR` llevan stop, objetivo y trailing a la Fase 1 matricial. Cada barra de entrada
       tiene un resultado para el largo y otro para el corto (`fase2_cpu_numba.resultado_por_entrada`, con la lógica intrabarra del
       simulador calibrado K28). Un test exige que reproduzca exactamente a `simular_estado_cpu`.
     - `compositor.ejecutar_fase1` evalúa las columnas largas y cortas por separado, cada una con sus nulos.
     - Tests: `tests/research/test_mini_builder_v2.py`; la causalidad y la monodireccionalidad se exigen en v1 y en v2.
   - **Paridad contra placebo (MINI_BUILDER_BLOQUES_NATIVOS, 2026-12-05):**
     - IBS SUPERA_PLACEBO (p_Fisher 0,014).
     - La racha negativa NO_SUPERA_PLACEBO.
     - TOM NO_SUPERA_PLACEBO porque está mal especificado: medía el día −2 del mes.
     - Sólo IBS queda habilitado. TOM se re-especifica en un pre-registro aparte.
     - Ver `docs/research/mini_builder_bloques_nativos_20261205/RESULTADO.md`.
3. **Generador viable multiclase v3 (B) bajo el validador de procesos (C):** una corrida da el veredicto del proceso para 8 mecanismos × 9
   futuros.
   - **Hecho (2026-12-05), NO_LANZAR:**
     - v3 Sharpe −0,70 y ampliado −0,03, ninguno supera a sus placebos de dirección.
     - Queda el banco `tools/proceso_generador.py` para medir cualquier generador como proceso.
     - Ver `docs/research/proceso_generador_viable_20261205/RESULTADO.md`.
4. **Canasta de pistas sin potencia en RTY/EMD (F)**, pre-registrada como una sola prueba.
   - **No se corre (2026-12-05):** potencia previa ≈ 0,3 combinando Franklin en días volátiles (0,18–0,23, `mejora_sf_20261119/CONF.json`),
     Gaussian H4 (REP 0,06–0,07) y víspera de feriado. RTY/EMD quedan reservados (K27). Ver `docs/research/paneo_conexion_20261205/PANEO.md` §3.
5. ~~Forward en papel de la salida del motor Mini-Builder (I)~~: descartado por MOTOR_MINI_BUILDER_MEJORAS (2026-12-05); vuelve a evaluarse tras el paso 2.

Diagnóstico de grilla: sin grilla. Auditoría de lectura y contabilidad (resta del salto de roll) sobre operaciones ya registradas.
Episodios: rolls por año por producto (§1); Carril 2 por lote y bloque (§1).

Aporte al referente: corrige un sesgo de medición que inflaba toda tenencia comprada en metales, energía y Nasdaq. Confirma que Carril 2 no
dependía de él. Deja ordenadas las diez vías baratas para multiplicar estrategias, encabezadas por la que el roll bloqueaba.
