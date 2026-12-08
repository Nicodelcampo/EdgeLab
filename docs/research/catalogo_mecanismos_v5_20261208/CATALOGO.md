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

Total D1 en v5 (revisión 1): **50 mecanismos** (10 + 28 + 5 + 6 + 1). La revisión 2 (abajo) suma 5 y 2 activos. Lo excluido queda con su
motivo; nada se descartó por resultado.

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

## Auditoría sin retornos, revisión 1 (DESC de A5, 14 futuros D1 con roll ajustado; superada por la revisión 2)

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

## Revisión 2 (2026-12-08): errores y ampliación con fundamento (vigente)

Pedido de Nico: «revisión de errores y una mejora: aumentar cantidad de hipótesis válidas y viables […] cubrir el universo completo de
activos, de temporalidades/escalas, y de fundamentos». El mapa completo, con lo pendiente y lo excluido, está en `MAPA_HIPOTESIS.md`.

### Errores encontrados y corregidos (antes de leer un solo retorno)

1. **Orden dentro de la barra.** El v5 corría `simular` sin M1, y así el motor supone lo peor: stop en la barra de entrada si su rango
   lo toca, y stop antes que objetivo. Carril 2 original resuelve ese orden con el M1 real.
   - Sin M1, la reversión a la media (que entra tras una caída y suele tocar más abajo el mismo día) quedaba sesgada en contra.
   - **Corrección:** `datos_fut.barras_futuro(..., con_m1=True)` devuelve los índices M1 del mismo M1 ajustado. `cargar(con_m1=True)` los
     entrega para la corrida.
2. **La compuerta de tasa por instrumento descartaba mecanismos vivos de baja rotación.** TSMOM de 12 meses y momentum de corte
   transversal cambian de posición ≈ 1 vez por año, así que caían por «muertos» aunque están casi siempre posicionados.
   - Su unidad económica es la cartera.
   - **Corrección:** nuevas **celdas de cartera** (cada mecanismo × contexto sobre todos sus instrumentos, 1 R de riesgo por celda),
     con su propia compuerta: ≥ 30 entradas en DESC, tasa de la unión ≤ 80 % y fricción ≤ 0,08 R.
   - También rescata MR_B y PRICE_DIP, raros por instrumento pero con 73 y 42 entradas como cartera.
3. **Fin de semana.** `simular(viernes=...)` cierra todo el viernes si se pasa `True`. La corrida usa `viernes=False` (tenencias de
   varios días); queda declarado en el pre-registro.
4. **Frecuencia sobrestimada.** La tasa cuenta barras con señal, no entradas efectivas: el motor ignora señales con posición abierta.
   La línea «Frecuencia:» del pre-registro pasa a ser una cota superior. Las operaciones reales las da la corrida.

### Ampliación (todas con fundamento declarado y test)

- **Nuevos mecanismos (5):**
  - PRE_FOMC_D1 (Lucca y Moench 2015);
  - PRE_FERIADO (Ariel 1990);
  - OPEX_SEMANA (Stivers y Sun 2013);
  - XSMOM_12_1 (Asness, Moskowitz y Pedersen 2013);
  - TSMOM252_LS (Moskowitz, Ooi y Pedersen 2012; el MetaSimu sólo tenía 21/63/126 sesiones).
  - Los de eventos usan el calendario de EE. UU. conocido de antemano y sólo índices de EE. UU.
- **Nuevo contexto:** VIX_INVERTIDO (VIX(t−1) > VIX3M(t−1)): estrés, donde la provisión de liquidez cobra más.
- **Nuevos activos:** 6J (USDJPY invertido) y NKD (Nikkei), con M1 de Dukascopy como proxy y la fricción canónica del futuro.
- **Nueva compuerta de viabilidad:** fricción por operación en R ≤ 0,08 (mediana sobre las entradas, sólo costos y stop de la regla).
  - En D1 no restringe: mediana ≈ 0,01 R.
  - Queda en código para H4/H1 e intradía, donde sí manda.

### Universo auditado (revisión 2)

- **55 mecanismos** (10 Carril 2 + 28 MetaSimu + 5 MetaSimu-ETF + 6 SQX + 6 propios).
- **16 activos** y **5 contextos**.
- **Por instrumento:** 669 pares mecanismo × instrumento y 3.345 celdas. **2.210 pasan tasa y fricción**: SIN_FILTRO 625, TEND_SMA200
  578, VIX_ALTO 556, COMPRESION_ATR 251, VIX_INVERTIDO 200.
- **Carteras:** 275 celdas (55 × 5); **254 pasan**. Las 21 que no pasan son combinaciones raras de COMPRESION_ATR o VIX_INVERTIDO con
  mecanismos de pocas entradas.
- **Conjunto de elección de la corrida: 2.464 celdas.**
- **N efectivo (proxy de entradas por mes):** ≈ 40 celdas y ≈ 8 mecanismos. Sube poco frente a la revisión 1: las celdas nuevas
  correlacionan con las viejas en el tiempo; en retornos se espera más diversidad (activos y fundamentos nuevos).
- Los duplicados declarados siguen idénticos (11/11) y no aparecen pares nuevos.
- **Tests:** 16 (`tests/research/test_mecanismos_v5.py`).


## Revisión 3 (2026-12-08): pasada contra el historial de errores K (vigente)

Pedido de Nico: «revisando el historial de errores y recaudos de EdgeLab pulir lo que pueda quedar flojo, y maximizar el valor esperado
de este artefacto». Se cruzó el catálogo con `LEER_ANTES_DE_CADA_CORRIDA.md` §6–§10 (K40–K69) y con la enmienda A5.

| K / recaudo | Qué estaba flojo | Corrección | Dónde |
|---|---|---|---|
| Fidelidad (nuevo) | Una regla de posición que tocaba el stop de catástrofe quedaba plana hasta el próximo cambio de signo, y en TSMOM de 12 meses eso significa meses fuera | Señal continua: re-entra si la posición sigue. Las entradas que se cuentan son las transiciones | `posicion_a_sig`, `entradas`; test `test_posicion_continua_reentra_tras_el_stop` |
| K61 | VIX de EE. UU. como contexto de oro, bonos, monedas y Nikkei | VIX_ALTO y VIX_INVERTIDO sólo en índices de EE. UU. | `contexto_aplica`; test K61 |
| K42 (resolución) | Con 20 placebos el p mínimo (0,048) no alcanzaba el umbral de BH de una prueba sola (0,033) | 200 placebos en P1 y P2 | `PREREGISTRO.md`, enmienda 2 |
| K58 | Hora de los proxies Dukascopy no verificada | Correlación minuto a minuto contra ES en invierno y en verano: 6J y NKD con desfase 0 | `verificar_hora_proxies` → `HORA_PROXIES_K58.json` |
| K54 | Un insumo externo ausente se volvía «fuera de contexto» sin aviso | Cobertura publicada por instrumento (VIX ≈ 97,5 % de DESC; VIX3M desde 2006-07) | `AUDITORIA_V5.json::cobertura_externos_desc` |
| K38 | Anomalías publicadas medidas dentro de la muestra de sus autores | Descriptivo pre/post publicación con los años declarados de antemano | `PREREGISTRO.md` |
| K67 | Sin banda de confianza esperada | C3 (0,25x) aun si pasa en DESC, hasta REP y forward | `PREREGISTRO.md` |
| §10 Frecuencia | Faltaban «por qué no más» y la variante más frecuente | La canasta fija (P3) y K = 20 descriptivo, comparados por R/mes | `PREREGISTRO.md` |

**Revisado sin cambios necesarios:**
- **K64 / A5 §2:** los indicadores se calculan de corrido porque son target-free; los desenlaces no cruzan bordes, con salida forzada al
  fin de bloque y embargo por `a5_bloque`.
- **K68:** roll ajustado por razón.
- **K59 / K34:** costo canónico fijo en puntos dividido por el precio real de cada barra (6J: 1/USDJPY).
- **K53:** tasa, carteras y entradas por mecanismo.
- **K55 / K56:** N efectivo y diagnóstico.
- **K32 / K51:** contada antes de correr; el módulo llamará `exigir_contada`.
- **K40:** motor D1 calibrado, con M1.
- **K66:** futuros en R, sin caja.

**RTY:**
- El M1 actualizado en Kaggle (2026-12-02) coincide con la copia local y ya está en el universo, desde 2017-07.
- Los ticks subidos van al dataset sellado (TERMINAL): no se leen acá, y sirven para vigilar y dar tamaño a lo que confirme.
- El Russell 2000 de Dukascopy empieza en 2019-03: no extiende la historia.

**Universo vigente:**
- 55 mecanismos, 16 activos y 5 contextos (los de VIX, sólo en índices de EE. UU.).
- Celdas por instrumento: 2.485, de las que **pasan 2.138**.
- Carteras: 267, de las que **pasan 248**.
- **Conjunto de elección: 2.386.**
- N efectivo ≈ 46 celdas y ≈ 8 mecanismos.
- COMPRESION_ATR pasa en 492 celdas (antes 251): con señal continua, un mecanismo de tendencia puede entrar cuando aparece la compresión.
- Tests: 18.
