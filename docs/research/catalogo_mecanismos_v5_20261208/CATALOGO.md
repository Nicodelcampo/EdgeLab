# Catálogo v5 de mecanismos D1: inventario, compuertas y auditoría sin retornos (2026-12-08)

Estado: VIGENTE — catálogo construido y auditado SIN retornos (sólo disparos y tasas en meses DESC de A5). No mide P&L: la corrida con
desenlaces es `PREREGISTRO.md` de esta carpeta. North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.

Pedido de Nico: «eran unos 39 mecanismos aprox los que había extraído Antigravity y que posiblemente tenían señal. Armá el catálogo que
proponés pero considerá que quizás hay más. Al ser un módulo complejo tené cuidado en cada paso y siempre buscá corregir errores».

- Código: `tools/mecanismos_v5.py` (catálogo, compuertas, contextos, auditoría). Tests: `tests/research/test_mecanismos_v5.py` (11).
- Auditoría: `python tools/mecanismos_v5.py auditar --pre docs/research/catalogo_mecanismos_v5_20261208/PREREGISTRO.md` →
  `AUDITORIA_V5.json` (tasas por celda, pares parecidos, verificación de duplicados y N efectivo).

## De dónde salen los «≈ 39»

El número que Nico recordaba coincide con el universo V1 del MetaSimu («39 series», `metasimu_v2_20261128/LANZAR_EN_KAGGLE.md`), que
después creció a 53 mecanismos / 241 series (`metasimu_beta_timing_20261128/UNIVERSO_DR.csv.gz`). No es el único inventario: había
más mecanismos con señal repartidos en otras fuentes. Este es el inventario completo y qué pasó con cada parte.

| Fuente | Mecanismos | En v5 | Por qué |
|---|---|---|---|
| Carril 2 (`tools/carril2.py::_senales`, `_senales2`) | 10 (IBS-VIX, D7, TT, TOM T−5, VBB, P80, EVRP, VZ, DBO, ROT) | **10** | Patas de la canasta sellada; se importan de la fuente (paridad por construcción) |
| MetaSimu D1 CME (`generador._rules_cme_d1`) | 28 (+1 placebo) | **28** | Universo de futuros D1; el placebo `MIDMO_S_PLAC` no es mecanismo |
| MetaSimu D1 sólo ETF (`generador._rules_etf_d1`) | 5 exclusivas (RSI5_L/S, PB_SMA20_L, DONCH20_C_L, DONCH50_C_LS) | **5** | Existían sólo en ETF; se transfieren a futuros (prior de la fuente) |
| StrategyQuant públicas D1 (`sqx_catalogo.ESTRATEGIAS`) | 7 (MR_A, MR_B, BUY_DIPS, PRICE_DIP, DOUBLE7, TURTLE_55_20, TURTLE_20_10) | **6** | DOUBLE7 ≡ C2_D7 (deduplicado); cada una en el universo de instrumentos que declara su fuente |
| EdgeLab propia | Tesoros fin de mes (`EDGES_PROBABLES.md`) | **1** | ZN/ZB, del antepenúltimo al último día hábil |
| MetaSimu H1 (`generador._rules_h1`) | 24 | 0 | Sub-universo H1: la fricción lo mató (`F-METASIMU-FUTUROS-D1-SIN-H1`, `F-METODO-HOBBIECODE-H1-FRICCION`) |
| Firmas SQX extraídas (`builder_piloto_20261201/MECANISMOS_CANDIDATOS.md`) | 14 PROMOVER, 40 REVISAR | 0 | Órdenes stop BB/KC/ruptura con salida propia: cubiertas por `v4_stop`, NO_LANZAR; son H1/H4 |
| SQX públicas no D1 o con datos faltantes | COT1–3, VP_POC, RANGE_1300, ADX_TRAIL, INSIDE_BAR | 0 | COT necesita datos COT; el resto es H1/H4/M15 |
| Intradía (`kaggle_mini_builder/motor_intradia.py`) | SOM, Franklin, RQ5, NYO, IBS intradía | 0 | Sub-universo intradía aparte; su salida fiel es intradía (EMA120, rango 09:30–10:00, 2R) |
| Pre-FOMC (`tools/pre_fomc_limpio_20261127.py`) | 1 | 0 | Sale cerca de las 14:00 del día FOMC: intradía |
| Macro RP crédito, OFI, CM4 | 3 | 0 | ETF y cripto: otro builder |
| T, R, Z, A20 (FundedSync) | 4 | 0 | Lógica de un producto con licencia: no se porta |

Total D1 en v5: **50 mecanismos** (10 + 28 + 5 + 6 + 1). Lo excluido queda con su motivo; nada se descartó por resultado.

## Compuertas (en código, con test)

1. **Paridad por construcción.** Ningún mecanismo se reescribe: el catálogo importa la función de su fuente. Los tests verifican que el
   envoltorio reproduce exactamente las entradas de Carril 2, de SQX y de las transiciones de posición del MetaSimu.
2. **Paridad entre mecanismos (`paridad`, ≥ 0,95 en recall y precisión = mismo mecanismo).** Dos pares eran idénticos en todo
   instrumento donde coexisten (11/11 verificados): DOUBLE7 ≡ C2_D7 y TURN_TUE_L ≡ C2_TT. Se conserva la versión de Carril 2 (la de la
   canasta sellada) y el duplicado sale sólo donde ésta aplica (`DUPLICADOS`); TURN_TUE_L sigue en los 9 no índices.
3. **Tasa (`compuerta_tasa`).** Una celda con entradas en < 0,5 % o > 80 % de las sesiones DESC se rechaza (muerta o trivial).
4. **Dato faltante corta.** Si falta VIX, la serie CBOE o el filtro del S&P, `senales` levanta `DatoFaltante`; nunca devuelve «sin
   señal» (fue el error de `CTX_COMPRESION_IV_LOCAL` en el Mini-Builder).
5. **Lado y salida fijos.** Cada mecanismo usa su lado y su salida de origen. Las reglas del MetaSimu (series de posición) entran cuando
   la posición cambia a un lado y salen al cierre en que deja de serlo, con stop de catástrofe de 3 ATR20.

## Contextos (declarados antes de mirar; sólo filtran la entrada)

- `SIN_FILTRO`.
- `TEND_SMA200`, **direccional**: largos sólo sobre la SMA200 y cortos sólo debajo.
  - La primera versión filtraba los dos lados con «sobre la SMA200» y dejaba a los cortos casi sin entradas (D7_S 0/14).
  - Se corrigió antes de cualquier retorno y quedó con test.
- `VIX_ALTO`: VIX(t−1) > SMA100(t−1).
- `COMPRESION_ATR`: ATR5/ATR20 < 0,8.

Antecedente que baja el prior de los contextos: `F-FILTROS-CONTEXTO-SIN-FILTRO` (NO_REPETIR, 0/35 en intradía). Entran igual porque
el pedido es probar combinaciones, y el nulo que repite la búsqueda entera paga su multiplicidad.

## Auditoría sin retornos (DESC de A5, 14 futuros D1 con roll ajustado)

- **Universo:** 550 pares mecanismo × instrumento y 2.200 celdas con contexto. **1.706 pasan la tasa**: SIN_FILTRO 531, TEND_SMA200 492,
  VIX_ALTO 478, COMPRESION_ATR 205.
- **Por familia (celdas que pasan / total):**
  - MetaSimu 1.199/1.548;
  - MetaSimu-ETF 219/280;
  - Carril 2 207/228;
  - SQX 73/136;
  - Tesoros 8/8.
- **Muertas sin filtro (19).** Todas son raras por diseño, por umbrales absolutos en instrumentos de poca volatilidad:
  - NR_BO_LS en 11 instrumentos;
  - MR_B (−3 % en un día) en ES, YM, ZB y 6E;
  - PRICE_DIP (−5 % en 3 días) en ES, NQ, YM y ZB;
  - FADE_ATR_L en NG.
- **COMPRESION_ATR** deja vivas sólo 205 de 550 celdas. Casi todos los mecanismos de reversión y de ruptura disparan tras velas
  grandes, que es lo contrario de compresión. Es coherente, no un error.
- **N efectivo (proxy sin retornos).** Se calcula por correlación de entradas por mes DESC, con 144 meses:
  - ≈ 44 sobre 1.706 celdas;
  - ≈ 47 sobre las 531 SIN_FILTRO;
  - ≈ 8 al agregar por mecanismo, porque los de calendario (TOM, TT, MON_EFF) disparan los mismos días en todos los instrumentos.
  - Es un piso del N de hipótesis: los retornos entre instrumentos están menos correlacionados que los disparos.

## Errores encontrados y corregidos en este paso

1. `paridad` devolvía claves `a`/`b` que chocaban con los argumentos del registro de pares (falló al correr; corregido).
2. `TEND_SMA200` no direccional (arriba). Corregido con test.
3. Universo de las SQX públicas: aplicarlas a los 14 instrumentos ampliaba el universo más allá de lo que declara su fuente. Ahora cada
   una vive en su lista de `ESTRATEGIAS`, como Carril 2: 34 pares mecanismo × instrumento en vez de 7 × 14 = 98.
4. Duplicados exactos (DOUBLE7, TURN_TUE_L) que habrían contado dos veces la misma hipótesis.
