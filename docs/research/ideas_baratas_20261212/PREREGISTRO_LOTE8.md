# Lote 8: estrategias operables sobre lo que ya funciona — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 7 pruebas nuevas (3 de las 10 estrategias ya estaban contadas). Familia nueva `LOTE8_ESTRATEGIAS`. Etapa EF2
(DESC); REP sólo después de reportar DESC, y nunca para las tres variantes de IBS en EE. UU. (su REP es del lote 7).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/ideas-baratas-relectura-20261212` (PR 224). Corre la ronda 2 (PR 211) en Kaggle como lote 8.
Pedido: Nico, 2026-12-12 03:40 — «Ahora en vez de seguir con el motor probá estrategias seleccionando la mejor materia prima» y
«Basate en lo que ya funciona bien». Las decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11). La tanda
4 queda en pausa (PAUSA_T4.md).
Definición congelada: `edgelab/generador_prior/lote8_estrategias.py` (VERSION `lote8_estrategias_20261212`), committeado con este
pre-registro; la lista, las cuentas y la potencia en `LOTE8.json`. Declarado sin haber visto ningún resultado de estas diez en DESC.

## Justificación económica
Lo que ya funciona en EdgeLab es poco y concreto: la familia IBS en ES/YM/RTY/EMD (P(real) 0,963, +0,095 R/op, ≈ 6 operaciones por
mes entre los cuatro; cartera débil del PR 221), la temporada de resultados en RTY (P 0,533) y, en papel, el pre-FOMC fuera de
índices y el gotobi del yen. La mejor materia prima es la que alimenta esas reglas: mercados hermanos con datos nuevos (índices de
Europa y Asia en M1 de Dukascopy, bajados en el PR 214), condiciones del catálogo v1 que la literatura liga a la reversión (Nagel 2012:
la reversión de corto plazo paga más con volatilidad alta; Connors y Alvarez: IBS y reversión rinden más sobre la media de 200) y
horarios alternativos de la misma entrada. Puntaje = π × neto esperado en R × operaciones por mes × (1 − ρ con la madre); entran las
10 mejores con neto > 0 (IBS en CFD entra siempre: decide si la familia es operable en una cuenta de prop con swap).

## Las diez estrategias (fijadas en `lote8_estrategias.py`)
Sin stop de precio en ninguna, igual que sus madres; R = ATR(20) diario del propio mercado. Costo: el canónico de cada futuro, o el
declarado en el módulo para los índices de Dukascopy.
1. IBS_US__SALIDA_APERTURA (nueva): ES, YM, RTY, EMD. Compra 15:55 NY si IBS de 09:30–15:55 < 0,10; vende a las 09:45 NY del día
   siguiente, siempre. Sólo la noche y la apertura.
2. IBS_US__VOL_ALTA (nueva): la misma entrada y la salida de la madre (15:55 NY del primer día con IBS > 0,5), sólo si el cierre está
   en vol_alta del catálogo v1 (rango de 5 días / rango de 60 en su tercil alto).
3. IBS_US__TENDENCIA (nueva): la misma regla sólo si el cierre de contado previo está sobre su media de 200 sesiones.
4. PRE_FOMC_FUERA__BRUTO (ya contada): ZN, ZB, 6E, 6B, SI, HG, CL, NG; 24 h antes del comunicado → 5 min antes, dirección congelada.
   Separa bruto y neto por futuro para pasar la puerta de 2 × costo.
5. IBS__HSI (nueva): MHI. IBS de 09:30–15:55 hora de Hong Kong < 0,10 → compra 15:55; vende 15:55 del primer día con IBS > 0,5.
6. IBS__DAX (ya contada en T1 como IBS__DAX): FDXM. IBS de 09:00–17:25 CET < 0,10 → compra 17:25; misma salida.
7. IBS__CAC40 (nueva): FCE o FRA40. IBS de 09:00–17:25 CET < 0,10 → compra 17:25; misma salida.
8. IBS__ASX200 (nueva): SPI 200. IBS de 10:00–15:55 hora de Sídney < 0,10 → compra 15:55; misma salida.
9. TEMPORADA_RESULTADOS__EMD (nueva): semanas cuyo lunes cae entre el día 10 y el 45 corridos tras el cierre de trimestre; compra a la
   apertura CME del lunes y vende el viernes 16:00 NY. Exceso sobre la deriva semanal media.
10. IBS_US__CFD_SWAP (ya contada): las operaciones DESC de la familia, re-costeadas con spread de CFD y financiación nocturna de tasa
    de referencia + 2,5 % anual / 360 por noche (estimación declarada, no tarifa leída de un bróker).

Fuera, con el número que las saca: los cruces del yen del gotobi (bruto en USDJPY ≈ 1,1 pb y costo de los cruces 1,2–2,0 pb: neto
negativo aun siendo real), el gotobi al revés (ya medido como J02 de SQX: t −0,07), U1-CRUZADO llevado a ES (U1 sólo funcionó desde
2025; el DESC anterior no informa y sigue en forward) y Turnaround Tuesday en el DAX (TT-NQ fue LADO y TT-YM no replicó).

## Datos y frontera
- Sólo días DESC de `edgelab.holdout.a5_bloque`, filtrados dentro de Kaggle antes de leer, con un assert que corta si entra una fila
  de otro bloque. Nunca HOLDOUT, EMBARGO ni el bloque final; nada con meses reservados se baja a la nube de Duet.
- Futuros de EE. UU.: `edgelab-nt8-m1-futuros` (cuenta principal). DAX: `edgelab-dukascopy-deuidxeur` (cuenta principal). CAC: la
  salida del cuaderno `edgelab-m1-indice-fra` (cuenta principal). HSI y ASX: las salidas de `edgelab-m1-indice-hkg` y
  `edgelab-m1-indice-aus`, que están en la segunda cuenta; corren en esa misma cuenta, sin compartir datos entre cuentas. Si una salida
  no está disponible, esa estrategia se reporta «sin datos» y no se reemplaza.
- K68: excluye — las semanas y tenencias con empalme de contrato no se operan en los futuros de NT8, igual que en las madres; los
  índices de Dukascopy son contado sin empalme.

## Cómo podría refutarse
- Por estrategia: neto medio por operación ≤ 0 en DESC con su propio costo. Las variantes 1–3 además deben superar a la madre en neto
  por mes (1) o a su complemento (2 y 3); si 2 y 3 ganan las dos, el filtro no aporta y ninguna se usa.
- IBS fuera de EE. UU. se decide como canasta (HSI, DAX, CAC, ASX con igual riesgo, error por día): si su neto en DESC no es mayor que
  cero, Carril 2 no transfiere a estos mercados con costo real y en M1, y se cierra.
- Temporada en EMD se decide con RTY como familia de dos: si EMD tiene neto ≤ 0, la temporada queda en RTY sola con su peso actual.
- Pre-FOMC: cada futuro cuyo bruto en DESC no llega a 2 × su costo sale de la canasta antes de gastar REP.
- CFD con swap: si el neto por operación queda ≤ 0, IBS sólo se opera en futuros.

Antecedentes: `python tools/antecedentes.py` con «IBS fuera de EE UU DAX CAC Hang Seng», «IBS filtro volatilidad tendencia media
200», «IBS salida apertura noche», «temporada resultados EMD», «pre FOMC bruto por futuro» y «swap CFD IBS». Resultado:
F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO-B (PISTA_VIVA: Carril 2 transfiere a 8 índices extranjeros 1990–2026, Sharpe 0,64, pero decae
después de 2009 a 0,31), F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES (NO_REPETIR: FX y materias primas; acá sólo índices de acciones),
F-MINI-BUILDER-BLOQUES-NATIVOS-IBS-CALIBRA (PALANCA_DE_DISENO: IBS de sesión supera al placebo en 4/5 índices de EE. UU.),
F-FILTROS-CONTEXTO-SIN-FILTRO (NO_REPETIR: VIX, VVIX, GEX y COT como filtro de reglas intradía de NQ), F-FILTRO-PICOS-NO-AGREGA
(NO_REPETIR), F-PRE-FOMC-LIMPIO-20Y y F-PRE-FOMC-HOLDOUT-A6 (PISTA_VIVA), F-CARRIL2-EMD-VIRGEN (EN_SEGUIMIENTO) y
F-SWAP-CFD-COME-CARRIL2.
Cambio respecto a falla previa: el estudio de Carril 2 afuera fue con cierres diarios de Yahoo y sin costo de ejecución; acá la entrada
es 5 minutos antes del cierre en M1, con el costo del futuro micro de cada mercado, y por eso su π se baja a 0,24 y su bruto a la
mitad. Los filtros prohibidos por F-FILTROS-CONTEXTO-SIN-FILTRO eran VIX, VVIX, GEX y COT sobre reglas intradía; acá el régimen es el
ATR del propio mercado sobre una regla multi-día de reversión, con el complemento declarado antes. Nada de FX ni materias primas lleva
IBS (F-CARRIL2-NO-TRANSFIERE-FUERA-DE-ACCIONES).
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, neto, sd=1, competidoras=1, publicado=None, mde_max=None)` por estrategia
nueva (en `LOTE8.json`): β 0,11–0,14 para cada índice extranjero suelto (≈ 150 operaciones en DESC; la canasta de cuatro junta ≈ 600),
0,52 vol_alta, 0,59 tendencia, 0,31 salida a la apertura, 0,22 temporada en EMD. Ninguna confirmable sola → SOLO_VALOR_ESPERADO
(MDE-A1): la decisión es la cartera débil y el forward.
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC, filtro dentro de Kaggle), §3 (fricción propia de cada mercado), §4
(valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes), §11 (dos preguntas).
Diagnóstico de mecanismo: no hay perillas; cada estrategia cambia una sola cosa respecto de su madre (mercado, filtro o hora de
salida). Se lee con `edgelab.research.diagnostico_grilla`: operaciones por mes de cada una, número efectivo de pruebas con la ρ
declarada con la madre y si el resultado depende de uno o dos meses. Las variantes 1–3 usan el mismo DESC con el que se eligió IBS:
su lectura es calibración, no descubrimiento, y se decide en el forward.
Frecuencia: 1,5 operaciones por mes por índice extranjero (≈ 6 en la canasta), 2–6 en las variantes de EE. UU., 1,6 en la temporada y
0,7 en el pre-FOMC. No más porque cada una hereda la frecuencia de su madre; se compara en R neto por mes y consistencia mensual contra
IBS en ES/YM/RTY/EMD sin filtrar, que es la variante más frecuente.
Pregunta 1: ¿gana? neto por operación y por mes de cada estrategia en DESC contra cero (y contra la madre o el complemento en 1–3);
familia LOTE8_ESTRATEGIAS de 7 con BH q 0,10 descriptiva; los meses no usados para elegir son el forward.
Pregunta 2: ¿de dónde? placebo de dirección (signo invertido), placebo de momento (la misma ventana en días sin señal, mismo lado) y
exposición equivalente (los mismos días de tenencia sorteados). Reportado por estrategia; no mata.
