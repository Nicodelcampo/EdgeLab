# Banco de señales plantadas de tenencia overnight y multi-día en futuros fuera de índices: plan (2026-12-12)

Estado: PRE-REGISTRO DE CALIBRACIÓN (escrito y publicado antes de bajar datos y de correr).
North Star: sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Etapa: calibración del PROCESO (no es una etapa EF del embudo: no evalúa ninguna regla). Conteo en el registro global: **0 pruebas**,
igual que el banco del PR 210 y el mapa de potencia del PR 211, porque el rendimiento real de los mercados se usa sólo como ruido con el
signo de cada sesión sorteado y lo único que se mide es si cada protocolo encuentra una señal que plantamos nosotros.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §A5 (sólo DESC, nada desde la sesión 2026-10-01), K68 (roll del M1 de NT8), K66
(unidades: retornos en puntos sobre la vol del horizonte), costos sólo de `edgelab/costos.py`.
Antecedentes: banco intradía del PR 210 (`edgelab/discovery/banco_plantado.py`: la cadena confirma 0,10 R con potencia 0,16; sin la
puerta MDE80, 0,38); PR 211 (`PUERTAS_RAPIDAS.md`: puerta de costo en desvíos del horizonte, potencia antes de la REP; mapa de potencia
con N_eff Tasas 1,07, FX 1,42, Metales 1,90, Energía 1,96); lote 3 del PR 211 (en ZN y ZB el día completo cuesta 0,12–0,13 desvíos).
Pedido: Nico, 2026-12-12 («Aprovecha con lo que se pueda en paralelo»), con la nota del coordinador: los candidatos vivos mantienen
posición de un día para otro o varios días (pre-FOMC, Connors, COT de materias primas, fin de mes de Tesoros); extender el banco a esas
tenencias, en futuros fuera de índices, y medir detección y falsos de la cadena y de E0.

## Pregunta
Para reglas que mantienen la posición overnight o varios días en ZN, ZB, 6E, 6B, GC, SI, HG, CL y NG, con 10,8 años de meses DESC:
1. ¿Qué potencia tiene la cadena vigente (búsqueda en DESC, puertas de costo y potencia, réplica con BH q 0,10) para una ventaja neta
   conocida, y cuántos falsos da por familia?
2. ¿Qué potencia tiene E0, una sola hipótesis prespecificada contra placebo, usando todos los meses DESC, y cuánto la baja
   especificar mal un parámetro (entrada, salida o tenencia corridos un paso)?
3. ¿Desde qué efecto neto por operación cada protocolo puede confirmar algo, por familia y por clase de activo?

Justificación económica: las cuatro candidatas vivas de tenencia (pre-FOMC, Connors, COT, fin de mes de Tesoros) están en forward o esperan
decidir si vale gastar REP. Si la cadena no tiene potencia para ellas, gastar REP es tirarla; si E0 la tiene, el camino correcto para una
idea con mecanismo es prespecificarla y no buscarla.
Cómo podría refutarse: si con el efecto que reporta la literatura para cada mecanismo (≥ 0,20 desvíos por operación) la cadena detecta
con potencia ≥ 0,5 y E0 no la supera, la recomendación «prespecificar en vez de buscar» queda refutada para tenencias; si E0 da más de
5 % de falsos en el mundo nulo, el placebo está mal construido y no se usa.

## Datos
Notebook privado de Kaggle `nicolasbuttaro/edgelab-banco-tenencia-20261212` sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`, sin internet,
script generado por `tools/kaggle_banco_tenencia_20261212.py` (rechaza las palabras que el puente bloquea). Filtra por tramos DESC de A5 en
pyarrow antes de pandas y verifica cada sesión con `assert`. Exporta, por sesión DESC y mercado, cinco precios: apertura de la sesión,
09:30, 14:00 y 16:00 de Nueva York (cierre de la última vela a esa hora o antes) y cierre de la sesión. K68: el roll se detecta y se ajusta
(aditivo, retornos en puntos exactos) dentro de cada tramo DESC contiguo; nunca se mantiene una posición entre dos tramos.

## Ruido
Cuatro tramos por sesión: cierre previo → 09:30, 09:30 → 14:00, 14:00 → 16:00, 16:00 → cierre. Cada tramo en puntos, dividido por su vol
causal (desvío de los 60 tramos anteriores del mismo tipo). Cada réplica multiplica todos los tramos de una sesión, en todos los
mercados, por un mismo signo ±1 sorteado: quedan la vol, sus racimos y la correlación entre mercados; se borran la media y el signo de la
autocorrelación. Dos mundos: **neto_cero** (cada operación rinde 0 de media: el peor caso para falsos) y **realista** (cada operación
paga el costo canónico de `costos.py`, escenario base, en desvíos del retorno de su tenencia; ZN, ZB, SI, HG, CL y NG usan spread
estimado, declarado acá: `costos.estimados_permitidos("docs/research/banco_tenencia_20261212/PLAN.md")`).

## Familias (cada una es una grilla de celdas; mercado × parámetros × dirección)
| familia | mecanismo que imita | evento | parámetros de la grilla | celdas |
|---|---|---|---|---|
| F1 pre-evento | pre-FOMC: prima antes de un anuncio | 8 fechas por año, sorteadas una vez (semilla fija) | entrada {14:00, 16:00, cierre} del día anterior × salida {09:30, 14:00, cierre} del día del evento × dirección | 162 |
| F2 reversión | Connors: reversión de sobreventa | retorno de L días (z) bajo −u, o sobre +u | L {1, 2, 3} × u {1,0; 1,5; 2,0} × tenencia {1, 2, 3, 5} días × dirección | 648 |
| F3 señal semanal | COT: posicionamiento extremo | serie semanal AR(1) (φ 0,9) por mercado, independiente del precio, publicada el viernes | cuantil {0,1; 0,2; 0,3} × tenencia {5, 10} días × lado {alto, bajo, ambos} × entrada {cierre del viernes, 09:30 del lunes} | 324 |
| F4 fin de mes | Tesoros a fin de mes | k-ésimo día hábil antes del fin de mes | entrada k {1, 2, 3, 5} × salida j {0, 1, 2, 3} días del mes siguiente × dirección | 288 |

Señal plantada: una celda al azar con ≥ 40 operaciones en la DESC completa (o, en la variante **clase**, la misma regla en todos los
mercados de una clase: Tasas ZN ZB, FX 6E 6B, Metales GC SI HG, Energía CL NG) recibe +d desvíos netos por operación. La señal se planta
en el camino de precios (deriva repartida en los tramos de la tenencia en proporción a su varianza), así que las celdas vecinas ven parte
de ella, como en el mercado. En F2 la deriva cambia el estado futuro; se acepta (es causal). Efectos d: 0,05; 0,10; 0,20; 0,30.

## Protocolos
Partición: los meses DESC se reparten 7:2 en pseudo-DESC / pseudo-REP (la REP real es 2/7 de la DESC, así que la potencia de la cadena
sale algo conservadora). Estadístico de una celda: t de la suma mensual de sus operaciones (los meses son los conglomerados; cubre el
solapamiento de tenencias). Una operación cuenta en el mes en que entra.
- **cadena_r2** (vigente tras la ronda 2): en pseudo-DESC, puerta de costo (bruto estimado ≥ 2 × costo), congela las K = 5 celdas de
  mayor t positiva con n ≥ 20; puerta de potencia antes de la REP (operaciones REP esperadas dan potencia ≥ 0,5 a la mitad del efecto
  DESC, mínimo 0,10 desvíos, al α de BH del puesto); en pseudo-REP, t de una cola y BH q 0,10 entre las congeladas. GANA = pasa BH.
- **cadena_sin_puertas**: igual, sin las dos puertas.
- **e0_exacto**: la celda (o canasta de clase) plantada, prespecificada; todos los meses DESC; prueba contra placebo: 200 corrimientos
  circulares del calendario de eventos (F1, F4) o de la serie que dispara la regla (F2, F3); p de una cola ≤ 0,05.
- **e0_corrido**: lo mismo con un parámetro corrido un paso (entrada, salida o tenencia; sorteado), para medir el costo de especificar
  bien el mecanismo y mal la implementación.

Medidas por familia, mundo, variante y efecto: potencia (la plantada, o una celda cuya tenencia comparte ≥ 50 % de los días con la
plantada, pasa), P(algún falso por familia) en los nulos, falsos entre los que pasan en los mundos con señal, y costo medio en desvíos
por mercado y tenencia (control: el día completo de ZN y ZB debería dar 0,12–0,13).
Réplicas: 200 por nulo y familia; 100 por efecto, familia y variante (error estándar ≈ 0,05 en una potencia de 0,5).

## Lo que no se hace
No se mira la REP real, ni HOLDOUT, EMBARGO o TERMINAL; no se lee ningún rendimiento sin signo sorteado; no se elige ni ajusta ninguna
regla; los resultados no promueven nada. Corre en Kaggle (datos) y en la nube de Duet (banco); nada en la máquina del autopilot.
