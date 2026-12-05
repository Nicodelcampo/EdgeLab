# MOTOR_V4_PRIMAS: resultado (2026-12-05)

Estado: RESULTADO — EF2 (DESC+REP, 144 meses, orígenes 2010–2025). Familia `MOTOR_V4_PRIMAS`, 1 prueba.
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Pre-registro: `PREREGISTRO.md`. Datos: `RESULTADO.json`. Herramienta: `tools/motor_v4_primas_20261205.py`.

## Veredicto: NO_CONCLUYENTE

| Variante | Sharpe en exceso | t | Reglas nuevas elegidas por origen | Activos distintos | Entradas por mes |
|---|---|---|---|---|---|
| BASE (V3-T) | 0,452 | 1,57 | 0 | 8,3 | 10,0 |
| V4 (V3-T + primas) | **0,502** | 1,74 | 2,7 | 8,4 | 9,2 |
| 20 placebos (NULO_DIR de las reglas nuevas) | media 0,436 (0,29–0,65) | — | — | — | — |

- V4 supera a la base por +0,05, pero sólo al 85 % de sus placebos: **p = 0,19 > 0,10**. Corresponde NO_CONCLUYENTE; las primas no se
  refutan.
- El timing también sube, de 0,457 a 0,524 (t 1,82).
- El motor sí toma la materia prima nueva: elige 2,7 reglas nuevas de 10 por origen. Por eso la tercera vía de refutación («no elige
  ninguna») no se cumple.
- **Cartera V4 del origen 2026:**
  - de la base: EMA 20/100 y Donchian 50 en SHY, IBS en NQ y ES, TOM en IEI, martes en XLK, TSMOM 126 en GLD y RSI2 en NQ;
  - nuevas: **PREFOMC_L en EWW** y **PREHOL_L en EWH**.

Diagnóstico de grilla: sin grilla. Hay una sola configuración por regla, la de la fuente. Cada regla nueva sola, Sharpe en exceso de DESC+REP
2006–2025 por activo (descriptivo; no elige nada):
- Lado L, coherente con lo publicado: PREHOL_L mediana +0,30 (32/45 positivas), PREFOMC_L +0,29 (40/45), HALLOWEEN_LS +0,31 (42/45),
  TERM_LS +0,12 (4/4), FOMCCYC_L +0,04 (24/45).
- Lado S, la imagen especular negativa, como se espera de un par simétrico: PREHOL_S −0,71 (0/45), PREFOMC_S −0,55 (2/45), FOMCCYC_S −0,30
  (4/45).
- Las primas existen como exposición. Lo que no se demuestra es que el motor gane más eligiéndolas que eligiendo una exposición igual con
  entradas al azar.

Episodios: Sharpe en exceso por origen (año fuera de muestra), BASE → V4:
- 2010: 0,02 → 2,09; 2011: 0,72 → 0,75; 2012: 1,00 → 0,58; 2013: 0,53 → 0,65; 2014: 0,76 → 1,09; 2015: −0,82 → −0,44;
- 2016: 0,55 → −0,20; 2017: 1,33 → 1,91; 2018: −1,13 → −1,24; 2019: 4,63 → 1,44; 2020: 0,74 → 0,24; 2021: 0,48 → 0,53;
- 2022: 1,63 → 1,78; 2023: 0,08 → 0,05; 2024: 0,16 → 0,31; 2025: 0,77 → 0,87.
- V4 gana en 10 de 16 orígenes, pero la mejora no es pareja:
  - sin 2010 (0,02 → 2,09), la diferencia media por origen es **−0,21**, por la caída de 2019 (4,63 → 1,44);
  - la mejora agregada de +0,05 sale de 2010 y de una serie menos volátil.
- Otro motivo para no darle peso.

## Paridad con lo publicado: causa raíz (K69)
La base regenerada dio 0,452, no el 0,663 publicado el 30-nov (`docs/research/motor_v3_20261130/RESULTADO.md`). Causa raíz verificada:
- El 1-dic, el commit `ea6de4ae6` corrigió la fricción de las series cotizadas al revés de 6J (`datos_v2.INVERSE_QUOTED_CME`). USDJPY de
  Dukascopy cotiza en JPY por dólar (≈ 110) y 6J en dólares por yen, así que la fricción en % se calculaba como `pts / px` en lugar de
  `pts × px`, unas 10.000 veces menor.
- Las corridas del 28 al 30-nov usaban el universo armado antes de esa corrección. Las 25 estrategias H1 de USDJPY operaban casi sin costo.
- **Reproducción exacta:** con el universo actual y sólo esas 25 columnas recalculadas con la fricción vieja (parche en memoria,
  `INVERSE_QUOTED_CME = ∅`), la base vuelve a dar **0,663, t 2,30**, idéntico a lo publicado. Ningún otro dato difiere: las barras terminan
  el 30-sep y el catálogo es idéntico. Los 35 ETF con otro hash son reajustes de dividendos de Yahoo, que no cambian retornos.

Cifras corregidas de la línea del motor (DESC+REP, 144 meses, en exceso de caja):

| Variante | Publicado (fricción USDJPY ≈ 0) | Corregido |
|---|---|---|
| V2 de referencia | 0,558 (t 1,93) | **0,334 (t 1,16)** |
| V3-T (adoptado) | 0,663 (t 2,30) | **0,452 (t 1,57)** |
| V3-X | 0,509 | 0,123 |
| V3-M | 0,198 (timing 1,29) | −0,256 (timing 1,27) |

- V3-T sigue por encima de V2 por +0,12, así que la regla operativa del 30-nov (adoptar V3-T) no cambia.
- La cartera V3-T del origen 2026 cambia en una pieza: sale `H1_TSMOM24_LS__USDJPY_H1` y entra `RSI2_L__NQ`.
- **No se recalculó** el HOLDOUT A5 del motor V2 (0,84, t 1,73, del 29-nov), que también usó el universo viejo. Recalcularlo significa leer
  de nuevo los meses HOLDOUT de una familia ya abierta. Eso es una decisión de protocolo que queda para Nico (regla: «una corrida lanzada
  con código que después se corrigió no se mira: se documenta como descartada y se relanza»).
- Lo mismo vale para la entrada MOTOR_V2 del libro de evidencia (`EDGES_PROBABLES`, P(>0) 0,86, Sharpe 0,34): se basa en cifras con
  la fricción vieja. Queda marcada para revisión.

## Qué sigue
- V4 queda NO_CONCLUYENTE, sin adopción, y no reemplaza a V3-T. Puede seguirse en forward en paralelo (la cartera V4 del origen 2026 tiene
  sólo 2 piezas nuevas), pero no hay evidencia para darle peso.
- **Prioridad mayor que V4:** decidir el relanzamiento del HOLDOUT A5 del motor con la fricción corregida y recalibrar MOTOR_V2 en el libro.
  Con 0,45 en DESC+REP, el motor queda por debajo del efecto mínimo detectable (≈ 0,77) y su confirmación depende del forward.
