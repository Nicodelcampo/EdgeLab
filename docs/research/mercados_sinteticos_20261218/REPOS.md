# Repos de GitHub útiles para el banco de mercados sintéticos

Estado: VIVO — relevamiento 2026-12-18 (metadatos leídos de GitHub ese día). Nada instalado ni descargado; instalar algo requiere OK de Nico y pasar por `requirements/`.

Contexto: [APORTE.md](APORTE.md) y [PROMPT_INVESTIGACION.md](PROMPT_INVESTIGACION.md). El banco es la terna (G generador, S mecanismo plantado, M métricas de tamaño y potencia) sobre el procedimiento de descubrimiento D.

## Lo que EdgeLab ya tiene (no duplicar)

- PBO/CSCV y Deflated Sharpe: `edgelab/audit.py`, `edgelab/research/g2.py`, `g2_ratio.py` (`pbo_cscv`, `deflated_sharpe`, `dsr`). Los repos de PBO de abajo sirven solo como referencia para contrastar resultados.
- BH y bootstrap: `edgelab.sdk.stats`. LORD++ ya se usa en la escalera del embudo.

## Prioridad alta (encajan directo en G, S o M)

| Repo | Licencia | Actividad | Para qué en el banco |
|---|---|---|---|
| [bashtage/arch](https://github.com/bashtage/arch) (1,7k ★) | NCSA (BSD-like) | push 2026-12 | **G**: bootstrap estacionario/circular por bloques con largo óptimo (`optimal_block_length`), GARCH/EGARCH para la persistencia de volatilidad que hoy falta (0,30 vs 0,73). También trae Reality Check, SPA y Model Confidence Set para comparar variantes de D. |
| [astrogilda/tsbootstrap](https://github.com/astrogilda/tsbootstrap) (98 ★) | MIT | push 2026-12 | **G**: bootstraps por bloques, Markov y por régimen; base para el "bootstrap con régimen emparejado" (APORTE §4.2). Usa numba, que ya está en el venv. |
| [X-DataInitiative/tick](https://github.com/X-DataInitiative/tick) (650 ★) | BSD-3 | push 2026-11 | **S**: simular y ajustar procesos de Hawkes. Sirve para plantar mecanismos como proceso (racimos de órdenes, eventos que se autoexcitan) en vez de como un sesgo fijo. Advertencia: la compilación en Windows suele ser difícil, así que probarlo en Kaggle. |
| [OliverHennhoefer/online-fdr](https://github.com/OliverHennhoefer/online-fdr) (6 ★) | BSD-3 | push 2026-12 | **M**: LORD, SAFFRON, ADDIS y LOND con p-valores y e-valores. Sirve como oráculo para verificar nuestro LORD++ en mundos sintéticos y para probar SAFFRON/ADDIS como variantes de D. Es chico y de un solo autor: leer el código antes de confiar en él. |
| [gostevehoward/confseq](https://github.com/gostevehoward/confseq) (91 ★) | MIT | push 2026-11 | **M**: secuencias de confianza y cotas uniformes. Base del detector de deterioro con e-procesos hacia adelante (APORTE §4.5). |
| [amspector100/knockpy](https://github.com/amspector100/knockpy) (42 ★) | MIT | push 2025-07 | **M / sensibilidad**: knockoffs model-X, que dan control de FDR al elegir entre muchas variantes correlacionadas de reglas. Útil cuando la grilla tiene vecinos casi iguales. |
| [bambinos/bambi](https://github.com/bambinos/bambi) (1,3k ★) | MIT | push 2026-12 | **Sensibilidad**: pooling jerárquico (efecto por instrumento y sesión encogido hacia la familia) para detectar efectos chicos con más N. Arrastra PyMC, así que va en un entorno aparte. |

## Prioridad media (validar el simulador y calibrarlo)

| Repo | Licencia | Actividad | Para qué |
|---|---|---|---|
| [AlexanderVNikitin/tsgm](https://github.com/AlexanderVNikitin/tsgm) (236 ★) | Apache-2.0 | push 2026-11 | Métricas de fidelidad listas para usar: puntaje discriminativo, MMD, distancia de estadísticos y utilidad aguas abajo (TSTR). También trae TimeGAN y VAE y un módulo ABC. Sirve para el "discriminador real-vs-sintético" (APORTE §2.3). |
| [sbi-dev/sbi](https://github.com/sbi-dev/sbi) (900 ★) | Apache-2.0 | push 2026-12 | Calibrar los parámetros de G (largo de bloque, persistencia, frecuencia de eventos) para que reproduzcan los hechos estilizados reales; incluye diagnósticos SBC y C2ST. Requiere torch. |
| [ICB-DCM/pyABC](https://github.com/ICB-DCM/pyABC) (221 ★) | BSD-3 | push 2026-12 | Alternativa a sbi sin redes (ABC-SMC): más simple de auditar si los parámetros de G son pocos. |
| [microsoft/MarS](https://github.com/microsoft/MarS) (1,9k ★) | MIT | push 2026-12 | Simulador de órdenes con un modelo generativo grande. Sirve solo si llegamos a probar ejecución pasiva y microestructura (pendiente de ticks). Es pesado y está entrenado en acciones chinas: no sirve para el banco M1. |

## Referencia o descarte

| Repo | Motivo |
|---|---|
| [SigCGANs/Conditional-Sig-Wasserstein-GANs](https://github.com/SigCGANs/Conditional-Sig-Wasserstein-GANs) (137 ★) | **Sin licencia**: no se puede reutilizar el código. Leer el paper (Sig-W1 como métrica de fidelidad sí es útil). |
| [jsyoon0823/TimeGAN](https://github.com/jsyoon0823/TimeGAN) | Licencia "Other" y código TF1 viejo. Si hace falta TimeGAN, está en tsgm. |
| [Data-Centric-AI-Community/fg-data-synthetic](https://github.com/Data-Centric-AI-Community/fg-data-synthetic) (ex ydata-synthetic) | GANs genéricos. Riesgo alto de que el motor aprenda el simulador; no aporta frente a bootstrap + mecanismo plantado. |
| [jpmorganchase/abides-jpmc-public](https://github.com/jpmorganchase/abides-jpmc-public) | **Archivado** desde 2024 y con licencia "Other". Simulador de agentes interesante solo para microestructura. |
| [nkaz001/hftbacktest](https://github.com/nkaz001/hftbacktest) (5,2k ★, MIT) | Backtest con colas y latencia sobre ticks reales. No genera mercados; sirve para el estudio de ejecución pasiva, no para el banco. |
| [esvhd/pypbo](https://github.com/esvhd/pypbo) | AGPL-3.0 (contagiosa en un repo público) y ya tenemos `pbo_cscv`. Solo sirve para contrastar números. |
| [CH4RL3I/fluke](https://github.com/CH4RL3I/fluke), amina-sb/backtest-audit | Repos chicos y recientes de PBO/DSR. Como referencia sí; como dependencia no. |
| R: [dsrobertson/onlineFDR](https://github.com/dsrobertson/onlineFDR) | Implementación de referencia de online FDR (Bioconductor). Sirve para verificar números, no como dependencia. |

## Orden sugerido para Astra

1. `arch` + `tsbootstrap`: arreglar G (largo de bloque óptimo, régimen emparejado, GARCH para la persistencia). No suman dependencias pesadas.
2. `tsgm` (solo métricas): poner la compuerta de fidelidad antes de medir potencia.
3. `tick`: plantar mecanismos como proceso de Hawkes.
4. `online-fdr` + `confseq`: comparar variantes de D (LORD++ vs SAFFRON/ADDIS, e-procesos) en los mismos mundos.
5. `sbi`/`pyABC` y `bambi` solo si 1–4 dejan claro que hacen falta.

Regla: ninguna librería entra en `edgelab/` sin pasar por el lock de requisitos; las pruebas exploratorias van en Kaggle o en un venv aparte.
