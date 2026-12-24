# Identidad de T, R y Z antes de comparar estrategias

Estado: conciliación documental y de código, 2026-12-17. Sin nueva medición ni cambio de reglas.

| Objeto | Población | Qué no se debe trasladar |
|---|---|---|
| B histórica | T + Z + R, retirada por HANDOFF_PLAN_NICO_20261211 §7 | El estado de la cartera no es un veredicto sobre toda versión de cada pata. |
| Canasta de correlaciones | T + R + Z-banda + RQ5 NQ | La banda promedia nueve variantes (10/30, 15/20, 30/10 por 35/45/55), no es una posición en Z40. |
| INTRA8 de tools/cartera_lucid.py | NQ T/R/Z/V/RQ5/Franklin y ES RQ5/ES5N | Traduce a economía de micros, no reconstruye señales con barras de MNQ/MES. R usa volumen para VWAP. |
| EdgeLabCartera Intradia local | MNQ T/R/Z 1/1/1, stop R/Z 0,50 ATR, Z 15/20/40, plano 16:40 NY | Predeterminados observados en fuente, no parámetros de la instancia activa. |
| EdgeLabTRZ local | T/R/Z 5/5/1, stop R/Z 0,25 ATR, Z 15/20/45, banda apagada, plano 16:45 NY | Una cantidad por cada submódulo no reproduce el promedio de la banda. |

T requiere rango 09:30–09:45 NY, 120 rangos elegibles y tendencia previa en el motor de cartera. El KNN trimestral
no invierte por probabilidad con menos de 100 filas de entrenamiento. En R hay que comparar también el volumen y
el filtro VWAP. En Z la víspera debe calificar y la primera M1 del día puede cancelar la entrada si toca la EMA.
No adjudicar un fill a la apertura de esa vela usando su mínimo o máximo.

La objeción original a T en `docs/research/m1_largo_20261117/RESULTADO.md` se corrigió en
`RESULTADO_T_2020.md` §1 y `docs/research/versiones_20261118/PREREGISTRO.md` (nota del 18-nov).
Medir en riesgo propio en vez de ATR puede cambiar pesos. Una señal bruta pequeña consumida por fricción no es un edge neto.
La decisión posterior de retirar B se conserva. Ver también `docs/research/canasta_correlacion_20261120/PREREGISTRO.md`,
`tools/neto_pistas.py` y `docs/research/mecanismos_trz_20261212/PREREGISTRO.md`.

Identificación SHA-256 del código local revisado, no distribuido:

- EdgeLabCartera.cs E23F1D4D0DC69DD4FECB7FBC460B47B84D582D07DE475E52EC6F26AFA9F3F5CA
- EdgeLabTRZ.cs 61A953CA456B0A79AAB13446FDA8AB1C034DC7E73EFFB7864A6226E4B561D1AD
- EdgeLabFundedSyncCore.cs 2CA2B27C34BCF5012F702803B4F346FDB01DF314DA46A452493561D18A01E4C0

Pendiente de paridad: comparar por contrato, sesión, instante de decisión, estado, lado, cantidad y orden.
No se equiparan perfiles por el nombre de la letra ni se cambia el estado de promoción.
