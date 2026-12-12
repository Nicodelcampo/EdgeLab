# METASIMU_BETA_TIMING (M5): la ventaja del motor es mitad timing y mitad exposición, y ninguna parte se distingue de cero con este N (resultado, 2026-11-28)

Estado: RESULTADO v3 — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (3 pruebas, `METASIMU_BETA_TIMING`). HOLDOUT A5, EMBARGO y
TERMINAL nunca se leen.
- Herramienta: `python tools/metasimu_m5_beta_timing.py` (`RESULTADO.json`, `UNIVERSO_DR.csv.gz`). El nulo vive en
  `edgelab/metasimu/nulo_timing.py`, con test.
- Universo de este entorno: 241 estrategias del catálogo de Antigravity sobre CME D1 (ES, NQ, YM, RTY, GC) y CME H1 (ES, NQ, YM, GC).
- **Versiones:**
  - v1 y v2 usaban 20 desplazamientos. La partición entre timing y exposición se movía hasta 0,1 de Sharpe según el sorteo (en la v1,
    P3 llegó a CONFIRMA con t 1,67, y en la v2 no).
  - v3 usa 100 desplazamientos y es la vigente.
  - Las conclusiones de la v1 («el edge es exposición») quedan descartadas: ver `auditoria_claude_20261128/REVISION_PROPIA_20261128.md`.

> **AFECTADO por K69 (2026-12-05)**: cifras del motor calculadas con el caché anterior a la corrección de fricción de USDJPY. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

## 1. Fuera de muestra (7 orígenes 2012…2024, 126 meses DESC+REP)
| Cartera elegida con datos < T_k | Total: Sharpe (t) | Timing | Exposición |
|---|---|---|---|
| Top-1 por t | 0,32 (1,05) | 0,30 (0,96) | 0,06 (0,20) |
| Top-5 | 0,43 (1,39) | 0,18 (0,58) | 0,51 (1,65) |
| **Top-10 (P1, P3)** | 0,47 (1,52) | **0,29 (0,95)** | **0,38 (1,22)** |
| Top-25 | 0,52 (1,69) | 0,27 (0,86) | 0,47 (1,51) |
| **No validadas, 0,8 ≤ t < 2 (P2)** | 0,43 (1,38) | **0,21 (0,67)** | 0,41 (1,32) |
| Top-10 con generador fechado (descriptivo) | 0,52 (1,67) | 0,38 (1,22) | 0,35 (1,14) |

- **Veredictos pre-registrados:** P1, P2 y P3 son NO_CONCLUYENTE. Ninguna pasa BH q 0,10.
- **Intervalo:** con 126 meses, el error estándar del Sharpe anual es ≈ 0,31. Lo mínimo detectable es 0,51 (t 1,645), y 0,77 con potencia 0,8.
- Timing de la Top-10 por origen (suma de 24 meses): +0,023, +0,004, +0,061, −0,018, +0,008, +0,039 y −0,009. **Positivo en 5 de 7.**

## 2. Qué se puede concluir
1. **El meta-simulador sobrestimaba el motor.** Su ventaja medida (Sharpe contra un nulo de signo) incluye exposición: en la Top-10, ≈ 0,4
   de los ≈ 0,5 de Sharpe total podrían ser exposición.
2. **El timing es positivo y del mismo orden que la exposición (≈ 0,2–0,4), pero no se distingue de cero con 9 series y 126 meses.** Con
   la tasa actual de información, distinguir un timing de 0,3 con potencia 0,8 pide ≈ 6 veces más meses-cartera. La forma realista es
   más series independientes, no más años.
3. **Más estrategias no suben el timing:** de K = 1 a K = 25 queda en ≈ 0,18–0,30; la exposición sí crece. Promediar estrategias no
   validadas da el mismo timing que elegir las mejores (0,21 contra 0,29).
4. **El generador fechado es el mejor en timing** (0,38, t 1,22): sacar las reglas que todavía no se conocían no empeora nada. Es
   descriptivo, pero apoya usarlo por defecto.
5. **El prior de EdgeLab es exposición:** sesgo comprado +0,17 contra −0,10, con timing más bajo. La exposición a la prima de acciones
   era conocimiento ex ante; el error era medirla como timing.
6. **H1 contra D1:** timing parecido; lo que hunde al H1 es la fricción (mediana total −0,65).

Diagnóstico de grilla: sin grilla. Catálogo, motor y orígenes de Antigravity sin cambios; 100 desplazamientos circulares por estrategia
(≥ 60 barras, semilla fija); K = 1, 5, 10, 25 fijados en el pre-registro.
Episodios: timing de la Top-10 positivo en 5 de 7 orígenes; el mayor, 2016–2017 (+0,061); los negativos, 2018–2019 y 2024–2026.

Aporte al referente: corrige la medida del meta-simulador (separa timing de exposición) y deja el número que decide cómo seguir: el
timing del motor es ≈ 0,3, plausible pero no demostrado. Lo que falta es N independiente, no más estrategias.

## Universo completo (`--completo`, 2026-11-29): 39 series con FX H1, 16 ETF y las 12 multi-activo
Corrido en la nube con el código de Antigravity. Salida: `completo/RESULTADO.json`.

| Cartera (7 orígenes, 126 meses) | Total | Timing (t; t por origen) | Exposición |
|---|---|---|---|
| Top-5 | 0,50 | **0,52 (1,69; 2,77)** | 0,03 |
| **Top-10 (P1)** | 0,74 (2,38) | **0,49 (1,59; 2,29)** | 0,47 (1,53) |
| Top-10 fechado | 0,70 | 0,51 (1,64; 2,45) | 0,36 |
| Top-25 | 0,51 | 0,23 (0,75) | 0,43 |
| No validadas (P2) | 0,60 | 0,19 (0,60) | 0,50 |

- **Con más series independientes, el timing pasa de ≈ 0,3 (sólo CME) a ≈ 0,5.**
  - P1 queda en t 1,59 (t por origen 2,29): NO_CONCLUYENTE por poco.
  - P2 sigue en ≈ 0 de timing.
- Coincide con la V2 (`metasimu_v2_20261128/RESULTADO.md`): timing ≈ 0,6 con 56 series y 16 orígenes, y el óptimo en K = 5–15.
