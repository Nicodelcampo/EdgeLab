# Revisión del motor, de los simuladores y de las conclusiones de cada estrategia; estructura propuesta (2026-11-30)

Estado: VIGENTE — revisión con verificaciones puntuales en código y datos ya publicados; no suma pruebas ni lee holdouts.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico: «hacé una revisión de fallas del motor, del simulador de edgelab y proponé una nueva estructura, un complemento o una
  mejora, para maximizar los hallazgos, el n, el edge. También repasá en todas las estrategias si las conclusiones que sacamos son
  correctas o tienen más y mejor potencial del que se pensaba».
- Contexto leído: chat y traspaso de Antigravity (`metasimu_v2_20261128/TRASPASO_A_CLAUDE_20261129.md`), commits `36369598`, `2cd462da` y
  `2417bd33`.

## 0. Estado de lo que dejó Antigravity (verificado hoy)
| Pendiente del traspaso | Estado |
|---|---|
| Leer V2 y escribir su RESULTADO | Hecho (`metasimu_v2_20261128/RESULTADO.md`). **Su corrida local y la de la nube dan idénticos** (Top-10 fechada 0,576/0,843; P1 0,585/0,853; P2 0,663 contra 0,662): se descarta la sospecha de que Yahoo bajado en días distintos moviera los números |
| Cripto spot 2018–2020 (pata compradora, margen) y ASX con volatilidad local | Hechos el 29-nov (`cripto_ofi_pre_2017_2020_20261128/RESULTADO.md`, `carril2_vol_local_20261127/RESULTADO.md`) |
| Tests K28 de `cartera_operativa` (FTMO, Lucid) | **Cerrado hoy.** Calibración real en `tests/research/test_cartera_operativa_k28_calibracion.py`: FTMO con trayectorias deterministas (fases exactas, pérdida máxima el día 10, límite diario el día 1); bootstrap que conserva la media; e-proceso que respeta Ville; Lucid como envoltorio de `_sim_cuenta`. Los 6 simuladores quedan registrados en `config/simuladores_baseline.json` y la guarda K28 pasa |
| `M5 --completo` local de Antigravity | Superado por la corrida de la nube; su `completo/RESULTADO.md` local queda como antecedente |

## 1. Fallas del motor (meta-simulador V2)
| # | Falla | Evidencia | Efecto | Arreglo propuesto |
|---|---|---|---|---|
| M1 | **Retorno total sin financiación (K66)** | `motor_v2.py`: `r1 = (bruto − costo) × lev`, lev hasta 3, ETF ajustados | Inflaba un tercio del Sharpe del holdout (1,38 → 0,84) | **Exceso de caja en el propio motor** (`r1 − p_daily × tasa`), no como corrección posterior |
| M2 | **La selección premia el carry** | SHY entra en los 17 orígenes (3 a 6 de 10). Elegir por t del exceso da 0,33 en DESC+REP, peor que por t del total (0,56 en exceso) | No se sabe cuánto de la selección es timing de tasas y cuánto carry. El orden por t total eligió bien, pero por una razón mezclada | Pre-registrar la selección por **t del timing** (ya calculado en `r_timing`) y compararla en forward contra P1 |
| M3 | **Concentración** | Cartera vigente: 70 % del riesgo en 5 patas de tendencia sobre el mismo activo | Top-10 ≈ 4 apuestas: el N efectivo es bajo y la cartera depende de un solo régimen de tasas | **Tope por activo (≤ 2) y por arquetipo (≤ 4)**, pre-registrado |
| M4 | **Apalancamiento irreal en ETF** | vol mínima 4 %, lev máximo 3: SHY a 2,5 veces | Lo medido no se puede operar con ETF en una cuenta chica | Universo **en futuros** cuando existan (ZT/ZF/ZN, 6J/6E, CL, GC): exceso de caja automático y apalancamiento real |
| M5 | **Pocas series independientes** | 56 series, mayoría acciones y ETF de acciones. La V2 subió el timing de ≈ 0,3 (9 series) a ≈ 0,6 (56) | La información crece con series independientes, no con estrategias | Sumar clases de activo en futuros y cripto diario (§3) |
| M6 | **Nulo de timing para reglas lentas** | Desplazamiento circular con mínimo de 60 días. Verificado sólo en TSMOM126 de ES (timing ≈ 0 con 60, 252 y 504) | Las tendencias de SHY (EMA 20/100, TSMOM 126) mantienen la señal más de 60 días: su timing podría estar sobre o subestimado. **No verificado en SHY** | Medir la sensibilidad al mínimo de desplazamiento en las reglas que elige el motor, antes de leer su timing |
| M7 | **Sin forward automático** | La cartera vigente no se registra mes a mes | La evidencia del motor no crece sola | **Foto mensual commiteada** de la selección y de sus posiciones; el forward se lee con el e-proceso (§3) |
| M8 | **Datos de Yahoo sin versionar** | Ajustes que se revisan; SHY con efecto de fin de mes de t 3,9 | Un ajuste mal fechado podría crear el efecto | Copiar los precios a `datos.py` con sha256, y contrastar SHY con una serie de retorno total independiente o con ZT |

## 2. Fallas de los simuladores de cuenta
| # | Falla | Estado / efecto | Arreglo |
|---|---|---|---|
| S1 | K28: seis simuladores de `cartera_operativa` sin calibrar | **Cerrado hoy** (§0) | — |
| S2 | FTMO no cobra los swaps de CFD | Carril 2 sostiene 1 a 8 días; el swap ronda tasa + 2–3 % anual sobre el nocional. **No medido**: puede comerse la ventaja | Swap por instrumento en `config/costos`, aplicado por noche abierta |
| S3 | FTMO cobra cada 10 días (la firma, 14) y no tiene restricción de noticias | Efecto chico | Parametrizar desde el catálogo de la firma |
| S4 | Los simuladores toman «creencias» de Sharpe escritas a mano | Pueden divergir del libro de evidencia | **Leer el posterior del libro** (`tools/vias_rentabilidad.py`) como Sharpe de entrada |
| S5 | Binance | Incluye funding real (verificado en `cripto_pit_v2.py`, `cripto_microestructura`, `cripto_ofi`) | Sin cambio |
| S6 | Cartera maestra | Usa Macro RP sin corregir K66 | Remedir Macro RP en exceso y volver a correr |

## 3. Estructura propuesta: EdgeLab como fábrica bayesiana continua
El cuello de botella medido no son las ideas ni las estrategias: es **N independiente** (series, clases de activo y meses fuera de muestra).
La estructura se ordena alrededor de eso:
1. **Libro de evidencia como fuente única de decisión** (ya instalado: `vias_rentabilidad` y `edges_probables`). Todo resultado nuevo es una
   línea del libro. Los simuladores de cuenta y el tamaño leen el posterior; nadie copia un Sharpe a mano.
2. **Forward automático para todo lo PROBABLE y POSIBLE** (la palanca de N más barata).
   - Foto semanal: M1 de NT8 a Kaggle y el runner de `regimen_forward` y de `seguimiento_forward`.
   - Foto mensual de la cartera del motor.
   - El e-proceso agrega cada mes al libro.
   - Hoy la confirmación de T+R espera este flujo.
3. **Motor V3**: arregla M1–M4 y M6.
   - Exceso de caja nativo.
   - Selección pre-registrada por timing contra la de t total.
   - Topes por activo y arquetipo.
   - Universo en futuros, con el mapeo de cada ETF a su futuro.
   - Nulo de timing con mínimo de desplazamiento sensible a la persistencia de la regla.
4. **Transferencia de mecanismos confirmados a clases no miradas.** Es la forma más rápida de sumar N a lo que ya confirmó.
   - Las reglas de Carril 2 (TOM, TT, D7, IBS, VBB) se prueban congeladas sobre tasas, materias primas y FX.
   - El motor ya lo sugiere: TOM sobre SHY e IEI y fin de mes en bonos.
   - Cada clase es un pre-registro con su potencia, en datos que nadie miró para elegir esas reglas.
5. **Datos nuevos antes que reglas nuevas.** Lo que más información agrega por esfuerzo:
   - futuros de tasas, energía, granos y FX en M1 (NT8);
   - cripto diario;
   - CFD de índices de Dukascopy;
   - el intradía de bonos AR.

   Cada serie suma N al motor y a las transferencias.

## 4. Repaso de las conclusiones, estrategia por estrategia
| Estrategia | Conclusión vigente | ¿Correcta? | Potencial que no se estaba viendo |
|---|---|---|---|
| **Carril 2** | Confirmada; en vivo 0,4–0,6 | Sí | **Más del que se medía:** el motor elige sus mismos mecanismos fuera de acciones (TOM en bonos, IBS en NQ). La transferencia a tasas y materias primas es N nuevo para un edge ya confirmado |
| **Motor V2** | PROBABLE (0,84 en el holdout en exceso; 0,34 posterior) | Sí, con salvedades | Hoy es casi una apuesta de tendencia en tasas. Con topes y futuros (M3, M4) puede ser más diversificado y operable. Riesgo: M6 sin verificar en SHY |
| **Fin de mes en Tesoros (FXF3 y el TOM del motor)** | PISTA (0, sin muestra limpia) | **Demasiado severa** | **Tres señales independientes del mismo mecanismo:** FXF3 en TLT/IEF (DR 0,39); el motor elige TOM en SHY e IEI con t 3,8 y 3,6 en su desarrollo; SHY gana 2,8 pb en los dos últimos días del mes contra 0,5 pb el resto (t 3,9). Es el rebalanceo de índices de bonos documentado. **Candidata a pre-registro** en futuros de tasas y en su HOLDOUT A5 (FXF3 lo tiene sellado) |
| **NQ T+R** | POSIBLE (p(real) 0,55) | Sí | Si es real, es el edge de más información por mes del proyecto (0,33/mes). Lo decide el flujo semanal de datos |
| **OFI / CM4** | PROBABLES | Sí. Funding incluido (verificado) | — |
| **Macro RP** | PROBABLE en el borde | **Probablemente optimista** (K66 sin corregir; quita declarada de 0,2) | Remedir en exceso; puede quedar POSIBLE |
| **MVC1** | POSIBLE | Sí. Redundante con el motor (corr 0,49) | — |
| **Pre-FOMC** | POSIBLE al mínimo | Sí | — |
| **RQ5** | POSIBLE | Sí | NQ +0,077 (p 0,06) contra ES ≈ 0 en el holdout. Elegir NQ ahora sería selección; si se quiere, va al forward por separado |
| **SOM / Franklin** | Señal real, neto chico | Sí | Bajar la fricción no tiene vía: las órdenes límite tienen selección adversa (medido) |
| **A20** | Débil (n 29) | Sí como edge | **Valor de cobertura no medido:** es 100 % corta y correlación −0,51 con NQ, frente a una cartera comprada. Merece una medición como cobertura, no como edge |
| **C2_VZ / C2_EVRP / Global VolComp** | Sin holdout limpio (las corridas NT8 leyeron los meses HOLDOUT) | Sí | Sólo forward |
| **Cripto v3** | PISTA, redundante con CM4 | Sí | — |
| **Turtles oro** | No replica | Sí | — |
| **Canastas del embudo, CVGAP, PREAPERTURA** | Refutadas en 18 años | Sí | — |
| **Bonos GD30/AL30** | Falta dato | Sí | Primer paso: grabación diaria e intradía histórico |

## 5. Qué hacer, en orden de valor por esfuerzo
1. **Flujo semanal de datos y foto mensual del motor:** forward automático de todo lo PROBABLE y POSIBLE.
2. **Pre-registrar «fin de mes en Tesoros»:** las reglas congeladas (FXF3 y TOM del motor) sobre futuros de tasas y su HOLDOUT A5, con plan de
   potencia combinado.
3. **Remedir en exceso de caja** Macro RP, MVC1 y FXF3, y volver a correr las vías.
4. **Motor V3:** exceso nativo, topes, futuros y nulo para reglas lentas, pre-registrado antes de correr.
5. **Swaps de CFD en el simulador de FTMO** antes de comprar esa cuenta.
6. **Transferencia de Carril 2** a tasas, materias primas y FX.
7. **A20 como cobertura** de la cartera comprada (una prueba, con potencia).

Aporte al referente: identifica dónde el motor y los simuladores pierden o inflan ventaja (financiación, concentración, swaps, nulo lento)
y dónde falta N. Cierra la calibración K28 de los simuladores de cuenta, y encuentra una candidata subestimada (fin de mes en Tesoros)
respaldada por tres señales del mismo mecanismo.

## 6. Estado de los pasos (2026-11-30, ejecutados)
| Paso | Resultado | Dónde |
|---|---|---|
| 1. Forward automático | Foto mensual congelada (`FOTO_202612.json`), registro append-only, estado de frescura y flujo semanal | `tools/forward_mensual.py`, `docs/forward/FLUJO_SEMANAL.md` |
| 2. Fin de mes en Tesoros | La regla FXF3 da ≈ 0 en la pre-muestra limpia 2002–2004. La compra de los últimos 2 días se replica en el descriptivo (t 2,0–3,1). Pasa a forward como POSIBLE. El HOLDOUT de FXF3 no se abrió (contaminado para el mecanismo) | `tesoros_fin_de_mes_20261130/RESULTADO.md` |
| 3. K66 medido | Macro RP en el holdout: 0,38 → 0,29 (sigue PROBABLE). MVC1 en DESC+REP: 0,43 → 0,24 | `k66_remedicion_20261130/RESULTADO.md` |
| 4. Motor V3 | Con topes, 0,56 → 0,66 en exceso, con 8 activos en lugar de 5. Elegir por timing da 1,29 de timing (hipótesis V4). Se adopta V3-T | `motor_v3_20261130/RESULTADO.md` |
| 5. Swaps de CFD | Arrastre de 0,15–0,31 de Sharpe en Carril 2. FTMO Swing con R 300 queda en valor esperado ≈ 0 o negativo. Carril 2 se opera en futuros o ETF | `ftmo_swap_20261130/RESULTADO.md` |
| 6. Carril 2 en otras clases | EN_CONTRA (−0,32): no transfiere a FX ni materias primas. En Tesoros el bruto existe (0,43 en exceso) y lo decide el costo | `carril2_multiclase_20261130/RESULTADO.md` |
| 7. A20 como cobertura | CUBRE: correlación −0,38. Con 20 % del riesgo, igual Sharpe y −38 % de caída máxima | `a20_cobertura_20261130/RESULTADO.md` |
