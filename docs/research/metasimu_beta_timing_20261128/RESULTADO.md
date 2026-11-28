# METASIMU_BETA_TIMING: la medida del meta-simulador mezclaba exposición con timing; el timing no es concluyente (resultado, 2026-11-28)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (3 pruebas, `METASIMU_BETA_TIMING`). HOLDOUT A5, EMBARGO y
TERMINAL nunca se leen.
- Herramienta: `python tools/metasimu_m5_beta_timing.py` (`RESULTADO.json`, `UNIVERSO_DR.csv.gz`).
- Universo de este entorno: 241 estrategias del catálogo de Antigravity sobre CME D1 (ES, NQ, YM, RTY, GC) y CME H1 (ES, NQ, YM, GC).

## 1. Fuera de muestra (7 orígenes 2012…2024, 126 meses DESC+REP concatenados)
| Cartera elegida con datos < T_k | Total: Sharpe (t) | **Timing** (real − desplazados) | **Exposición** (media de desplazados) |
|---|---|---|---|
| Top-1 por t | 0,32 (1,05) | 0,25 (0,80) | 0,10 (0,31) |
| Top-5 | 0,43 (1,39) | 0,16 (0,51) | 0,51 (1,64) |
| **Top-10 (P1, P3)** | 0,47 (1,52) | **0,19 (0,63)** | **0,52 (1,67)** |
| Top-25 | 0,52 (1,69) | 0,16 (0,52) | 0,58 (1,88) |
| **No validadas, 0,8 ≤ t < 2 (P2)** | 0,43 (1,38) | **0,07 (0,24)** | 0,54 (1,75) |
| Top-10 con generador fechado (descriptivo) | 0,52 (1,67) | 0,26 (0,84) | 0,52 (1,68) |

- **Veredictos pre-registrados:** P1 (timing Top-10) NO_CONCLUYENTE; P2 (timing de las no validadas) NO_CONCLUYENTE; P3 (exposición Top-10)
  CONFIRMA individualmente (t 1,67). Ninguna pasa BH q 0,10 sobre 3.
- **Lectura:**
  - Agregar estrategias (K de 1 a 25) sube el total de 0,32 a 0,52, pero lo que crece es la exposición; el timing queda en 0,16–0,25.
  - Promediar las no validadas da timing ≈ 0.
  - En este universo, el «edge del motor» del meta-simulador es sobre todo estar comprado en índices y oro durante 2012–2026.
- **Por qué el meta-simulador no lo vio:** su `GEN_NULO` sortea el signo. Una regla sólo comprada le gana a ese nulo en un mercado
  alcista sin acertar ningún momento.
- **Lo elegido está sesgado a comprado:** posición media +0,21 a +0,29 en todos los orígenes.

## 2. El «prior» de EdgeLab elige el lado comprado
Mediana del universo en todo DESC+REP:

| | Total | Timing | Sesgo comprado |
|---|---|---|---|
| Prior = sí | −0,03 | +0,010 | **+0,17** |
| Prior = no | −0,34 | +0,031 | −0,10 |

- La ventaja del prior es exposición; en timing es peor. El catálogo marcó como prior los lados comprados de las reglas de reversión,
  sabiendo en 2026 que el mercado subió.
- Correlación entre sesgo comprado y retorno total: +0,40. Contra el timing: −0,11.
- H1 contra D1: medianas totales −0,65 y +0,06, con timing parecido (+0,013 y +0,020). Lo que hunde al H1 es la fricción, no la falta de
  timing.

## 3. Qué cambia
- El meta-simulador tiene que medir **timing contra un nulo de exposición igual**, no Sharpe contra un nulo de signo. La exposición se
  compra más barata comprando y manteniendo, y no se diversifica: todas las patas compradas de índices caen juntas.
- La tesis «el motor es el edge; cuantas más estrategias, mejor» no se sostiene para el timing en lo que se puede medir acá. Sí se
  sostiene para la exposición, que no es la ventaja que se busca.
- El generador fechado (sólo reglas publicadas antes de cada origen) no cambia el resultado (timing 0,26, t 0,84). El sesgo retrospectivo
  del catálogo está en el prior, no en las reglas.
- **Falta el universo completo:** FX H1, los 16 ETFs y las 12 reglas multi-activo están en la máquina de Antigravity. La herramienta lo
  corre con `--completo` (sin las multi-activo, cuyo nulo requiere desplazar matrices de pesos).

Diagnóstico de grilla: sin grilla. Catálogo, motor y orígenes de Antigravity sin cambios; 20 desplazamientos circulares por estrategia
(≥ 60 barras, semilla fija); K = 1, 5, 10, 25 fijados en el pre-registro.
Episodios: el timing de la Top-10 por origen es +0,018, −0,003, +0,056, −0,023, +0,004, +0,030 y −0,010 (suma en 24 meses). Positivo en 4
de 7, con un solo origen grande (2016).

Aporte al referente: separa en el meta-simulador la ventaja de acertar el momento de la exposición a un mercado alcista. Muestra que,
en futuros CME, lo que más estrategias agregan es exposición; la medida que decide si el motor tiene ventaja es el timing.

## Revisión (2026-11-28, `auditoria_claude_20261128/REVISION_PROPIA_20261128.md`)
- La primera versión de este documento concluía «el edge del motor es exposición». **Fue demasiado estricta.**
  - Timing Top-10: Sh 0,19, IC 95 % [−0,41; 0,80]. Con 126 meses, el efecto mínimo detectable es 0,51 (0,77 con potencia 0,8).
  - No validadas: timing 0,07, IC [−0,53; 0,68].
  - La exposición tampoco pasa BH (IC [−0,09; 1,12]).
- **Lectura correcta:**
  - el meta-simulador atribuía al motor ≈ 0,5 de Sharpe que es exposición;
  - el timing es NO_CONCLUYENTE: un timing útil de hasta 0,5–0,8 no se descarta con este universo;
  - hace falta más N (el universo completo con `--completo`, más activos) para decidir.
- El sesgo comprado del prior no es conocimiento retrospectivo: la prima de las acciones era pública mucho antes de 2012. Lo que estaba
  mal era medirlo como si fuera timing.
- Detalle técnico sin efecto material: el desplazamiento circular lleva los ceros del calentamiento (≈ 4 % de las barras D1) a otra parte
  de la serie, lo que baja un poco la exposición del nulo. Si algo, favorece al timing.
