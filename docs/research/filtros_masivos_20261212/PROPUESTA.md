# Filtros masivos sobre todas las estrategias vivas y casi-vivas (propuesta, 2026-12-12)

Estado: PROPUESTA v3 (no es pre-registro: no cuenta pruebas ni se corre). Pedido de Nico 2026-12-12: «mayor cantidad de filtros
posibles en la mayor cantidad de estrategias posibles», incluidas las que no entraron al podio. Es búsqueda amplia: va como
campaña **fuera de la búsqueda ciega congelada** (`fuera_de_ciega: true`, motivo: pedido explícito de Nico) y con el control de
multiplicidad más duro del embudo.

## 1. Estrategias (universo, se congela en el pre-registro)
- A. Libro de evidencia (`vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`): todas las candidatas PROBABLE y POSIBLE.
- B. Cartera débil (`cartera_debil_20261212`, CELDAS y PAPEL): IBS índices, IBS_U20_YM, etc.
- C. Casi-vivas: FACTORES con estado PISTA_VIVA o resultado SIN_POTENCIA (p. ej. RB-DE40, ruptura 3 h USDJPY, C2VZ_GLOBEX,
  dirección de R en NQ, Global_VolComp, MVC1, primas por familia).
- Requisito de entrada: serie de operaciones reproducible por script en DESC (fecha, hora de entrada, R neto con costos de
  `edgelab/costos.py`). La que no la tenga queda listada como «sin serie» y no entra.

## 2. Filtros (cada uno con su complemento; todos causales, conocidos al momento de entrar)
- F1. Catálogo de condiciones (`catalogo_condiciones_20261212`, 28: FOMC, CPI, NFP, opex, fin/inicio de mes, día de semana,
  régimen de vol, NR7, expansión, máximos/mínimos de 10, rachas, apertura NY…).
- F2. Horarios: hora de entrada por bloques de 1 h (sólo intradía) y sesiones Asia/Europa/NY.
- F3. Extraídos de estrategias de EdgeLab: IBS, tendencia (SMA 50/200), VIX nivel y pendiente de la curva VIX/VIX3M,
  compresión de vol (C2_VZ), ATR relativo, gap de apertura, overnight vs intradía.
- F4. Literatura/SSRN: pre-feriado, turn-of-month, deriva pre-FOMC, efecto lunes, ventana de cobertura de dealers (opex),
  carry/contango, momentum de 12 meses en el subyacente.
- Ninguno se ajusta: umbrales fijos de su fuente o percentil de la historia previa.

## 3. Medición y control de falsos positivos
- Sólo DESC (A5). REP una vez por par nominado; HOLDOUT y TERMINAL no se tocan.
- Mínimo de operaciones: la estrategia filtrada conserva ≥ 100 operaciones en DESC y opera ≥ 40 % de los meses; si no, la
  celda no se mide (regla de Nico: no probar con pocas operaciones).
- Métrica: R neto por operación y R neto por mes (un filtro que mejora por operación pero baja el R mensual no sirve).
- Nulo de cada celda: 300 filtros placebo con la misma cobertura (mismas fracciones de días, sorteados por bloques de mes).
- Nominación: BH q 0,10 sobre todas las celdas de la estrategia, y además el filtro tiene que mejorar en ≥ 2/3 de los años.
- Señal transversal: un filtro que ayuda en muchas estrategias distintas pesa más (contraste de signo sobre estrategias,
  agrupado por clase para no contar dos veces la misma exposición).
- Confirmación: REP con LORD++; potencia (K27) antes de cualquier apertura posterior.
- Número de celdas (v2, `tools/filtros_masivos_universo.py`): 35 estrategias × 82 filtros × 2 lados = 3.596 celdas aplicables
  (`CONTEO.json`). El número efectivo es menor (filtros correlacionados, por ejemplo `cal_fin_mes` y `turn_of_month_4`) y se publica
  con `diagnostico_grilla`; se registra en el contador global el número bruto, antes de correr.

## 3b. En el motor del generador ronda 2 (PR 211, 219, 221)
Cada par estrategia × filtro se trata como una «idea» del generador:
- **Criba del asignador** (`edgelab/generador_prior/presupuesto.py`) antes de correr, sin mirar datos:
  - κ (costo): el filtro no cambia el costo por operación; sí baja el bruto exigido por mes. COSTO_ALTO se hereda de la madre.
  - β (potencia): con las operaciones que quedan tras el filtro (cobertura del catálogo, ya medida sin retornos) y el `MAPA_POTENCIA.json`.
    Un par con β < 0,5 no se descarta: va a `VALOR_ESPERADO` (MDE-A1) y su ruta es la cartera débil, no la confirmación.
  - π (prior): tasa base por fuente del filtro (`tasa_base_fuentes_20261211`): literatura y observación con mecanismo arriba,
    horario puro abajo; deflactado como en el asignador.
- **Lote múltiple** (`tools/kaggle_lote_multiple.py`): un kernel por clase de datos (índices US M1 NT8, Europa/FX Dukascopy, ETF/CME D1,
  cripto), que carga DESC una vez y evalúa todas las celdas de esa clase. Salida `lote_eventos.json` por celda.
- **Lectura**: LECTURA-A1 por celda (Pregunta 1 ¿gana?; Pregunta 2 ¿de dónde? con el placebo de igual cobertura y la concentración de
  Nullius: neto en el 5 % mejor y en los 5 mejores días), estadístico elegido por la curtosis en DESC (media o recortada).
- **Dos salidas**: las celdas que pasan BH + años + placebo van a REP como confirmación (LORD++); el resto con valor esperado positivo
  entra a `cartera_debil_uso.armar_cartera` (regla bayesiana del banco plantado), que decide por valor esperado neto y π.
- **Doctrina de régimen (PR 235)**: un filtro de condición es un régimen declarado antes de mirar, y cuenta como prueba.

## 4. Dónde corre
Kaggle (CPU) o esta PC, nunca la máquina del autopilot. Un kernel por clase de mercado, datos de los datasets DESC existentes.

## 5. Pasos (estado)
- [x] Universo (`UNIVERSO.json`, 35) y matriz (`FILTROS.json` 82, `MATRIZ.csv`; 3.238 celdas aplicables en v3).
- [x] Paso 1, serie por estrategia: 24 con script de operaciones, 2 a verificar (Global_VolComp, mini-builder), 9 FUERA_V1
      (carteras mensuales y cripto de cartera: sin operaciones con hora de entrada; filtrarlas cambia la estrategia).
- [x] Motor `edgelab/research/filtros_masivos.py` + 10 tests (`tests/research/test_filtros_masivos.py`).
- [x] Filtros: 72 construidos, 8 requieren dato externo, 2 no definibles bajo A5.
- [ ] Adaptador por estrategia: su script devuelve la tabla estándar (mercado, sesión, hora de entrada, R neto) sólo DESC.
- [ ] Criba del asignador y pre-registro; después, lote múltiple en Kaggle.

### Pasos v1
1. Script que arma el universo de estrategias con serie DESC (lista congelada + «sin serie»).
2. Script que arma la matriz de filtros por sesión (reusa `catalogo_condiciones.py` + F2–F4).
3. Pre-registro con las líneas obligatorias (Pregunta 1/2, Frecuencia, Diagnóstico, Lectura previa, K68) y registro global.
4. Corrida en DESC → BH + placebos → lista nominada → REP.

## Justificación económica
Muchas estrategias rinden poco porque operan en días o en horas donde su mecanismo no actúa; un filtro con mecanismo
(evento, régimen, flujo) puede concentrar la ventaja y bajar costos.

## Cómo podría refutarse
Si los filtros nominados no superan a sus placebos de igual cobertura, o si los que pasan DESC no mejoran en REP, el
filtrado no agrega nada y la mejora era selección.

## 6. Revisión de sesgos de los filtros (v3, 2026-12-12)

| Riesgo | Dónde aparecía | Control en el motor |
|---|---|---|
| Mirar el futuro por momento | condiciones de apertura NY (gap, abre fuera de rango, noche estrecha) aplicadas a entradas antes de las 09:31 (C2VZ a las 18:00, Asia, Europa) | `disponible()`: la operación queda sin definir; si son > 20 %, la celda es NO_CAUSAL |
| Leer el HOLDOUT para calcular un filtro | SMA200, momentum 12 m, drawdown 252 d: las ventanas cruzan meses HOLDOUT intercalados de A5 | no se construyen (NO_DEFINIBLE_A5); tendencia con SMA20 y momentum de 20 sesiones contiguas |
| Feriados inferidos de huecos | en A5 faltan meses enteros: un hueco no es un feriado | feriados de NYSE por regla (incl. Viernes Santo y Juneteenth desde 2022), test |
| Filas fuera de DESC | cualquier tabla de operaciones | `validar_operaciones` aborta con una sola fila REP/HOLDOUT/EMBARGO/TERMINAL (entrada o salida) |
| Filtro tautológico o vacío | hora fija de entrada (PRE_FOMC 14:00, IBS 15:55), calendario sobre Pre-FOMC, IBS sobre IBS | cobertura entre 5 % y 95 % de las operaciones, si no DEGENERADO; calendario excluido de PRE_FOMC |
| Pocas operaciones | filtros raros (luna nueva, elecciones, FOMC) | cada lado medido ≥ 100 operaciones y ≥ 40 % de los meses |
| Nulo mal calibrado | placebo que cambia la cobertura o rompe la autocorrelación | rotación circular de meses: misma cobertura y estructura; test de falsos bajo el nulo y de detección de un filtro plantado |
| Condición del mercado equivocado | catálogo calculado sólo para mercados CME | las condiciones de mercado se calculan sobre el mercado de cada operación (`resumen_sesiones` sirve para cualquier M1); sin dato → sin definir |
| Mejora por operación que baja el R mensual | filtros que recortan mucho | se publican media por operación y R por mes, contra la madre |
