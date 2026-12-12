# COT_LIQUIDEZ, resultado en DESC (2026-12-11)

Pre-registro: `PREREGISTRO.md` (commit 60739cc56, contado en `TRIAL_REGISTRY_GLOBAL.jsonl` en 0d4701f7c: 2 pruebas).
Corrida: Kaggle `nicolasbuttaro/edgelab-cot-liquidez-20261211` versión 2 (la versión 1 fue un guardado sin correr con texto de relleno,
hecho porque la cuenta tenía las 5 sesiones ocupadas). Script generado por `tools/kaggle_cot_liquidez_20261211.py` en 60739cc56,
md5 e91396ce1523a56956d24d1884b8f8da; el código que muestra Kaggle coincide con el script. Internet encendido sólo para bajar los
informes de la CFTC, como dice el pre-registro. Sólo meses DESC; unos 541 informes semanales por mercado. Números crudos en `RESULTADO.json`.

Regla (la del pre-registro): posición semanal = −signo(Δ posición neta no comercial / interés abierto), entrando en la primera sesión DESC
que cae al menos 6 días después de la fecha del informe. Costo base y adverso de `edgelab/costos.py`.

## Pregunta 1, ¿gana? (LECTURA-A1)

| Canasta | Meses | Neto por mes (desvíos) | t | p bootstrap | BH q 0,10 | Costo adverso | MDE80 | Sharpe anual (IC 90 %) | Lectura |
|---|---|---|---|---|---|---|---|---|---|
| V1 materias primas (GC SI HG CL NG) | 130 | +0,097 | 0,48 | 0,315 | no | +0,060 | 0,50 | 0,15 (−0,34 a 0,61) | NO_CONCLUYENTE |
| V2 financieros (ES NQ YM RTY EMD 6E 6B ZN ZB) | 144 | +0,062 | 0,39 | 0,340 | no | −0,019 | 0,40 | 0,11 (−0,38 a 0,58) | NO_CONCLUYENTE |

Ninguna pasa BH. Ninguna es NO_GANA: el extremo superior del IC del Sharpe queda en 0,6, lejos del 0,30 que haría falta para descartar
por falta de utilidad. La estimación es un quinto del efecto mínimo detectable, así que la corrida no tiene potencia para decidir en
ninguna dirección. Por mercado no hay patrón: en V1 GC +0,25, SI −0,22, HG +0,15, CL +0,22, NG +0,12; en V2 va de ZB −0,87 a RTY +0,75,
con el signo cambiando dentro de la misma clase (ZN +0,69 y ZB −0,87).

## Pregunta 2, ¿de dónde? (no mata)

| Canasta | Momento corrido 4 / 8 semanas | Dirección al azar (300 sorteos) | Largo siempre, misma fracción | Reversión pura del precio | Acuerdo con la reversión |
|---|---|---|---|---|---|
| V1 | −0,17 / −0,14 | media −0,11, p 0,13 | −0,02 | −0,07 | 71 % |
| V2 | −0,02 / −0,20 | media −0,14, p 0,06 | +0,11 | −0,10 | 55 % |

- V1 no le gana a la dirección al azar con p ≤ 0,10: fuente EXPOSICION. El placebo de momento son dos corrimientos sin distribución,
  así que no da p; lo dejo como descriptivo.
- V2 le gana a la dirección al azar (p 0,06) pero el placebo de momento no tiene p: fuente LADO. Además, estar largo siempre con la
  misma fracción de días rinde más (+0,11 contra +0,06): lo simple rinde igual o más.
- En V1 la señal coincide con la reversión de precio de la semana el 71 % de las veces, y la reversión pura pierde (−0,07). Lo poco que
  hay no es reversión de precio disfrazada.

Frecuencia: V1 3,26 rebalanceos/mes (2,1 cambios por mercado), +0,097 desvíos/mes, t mensual 0,48, 54 % de meses positivos, 130 meses; V2 3,25 rebalanceos/mes, +0,062 desvíos/mes, t mensual 0,39, 54 % de meses positivos, 144 meses. Unidad: desvíos del retorno diario, no R.

Lectura en dos preguntas: V1 = NO_CONCLUYENTE + EXPOSICION + prior económico (Kang, Rouwenhorst y Tang 2020, medido en materias primas) → FORWARD_LO_MAS_SIMPLE; V2 = NO_CONCLUYENTE + LADO, sin prior propio (extensión a financieros declarada en el pre-registro) → DESCARTAR.

Salida de `edgelab.research.lectura_dos_preguntas.decidir` con p de dirección (1+k)/(n+1) reconstruida de la fracción reportada y sin
p de momento.

## Decisión

- **V1 va a forward con e-process desde 2027-01**, como dice el «qué sigue» del pre-registro, con la regla congelada. «Lo más simple»
  acá es la regla misma del paper: no hay una exposición más simple que rinda lo mismo (largo siempre da −0,02). Prioridad baja: con
  +0,10 desvíos por mes y 5 mercados, el e-process va a tardar años en decir algo. No se vuelve a medir en DESC.
- **V2 se descarta.** No vuelve salvo con un prior publicado para financieros.
- Pruebas contadas: 2 (más las 2 preguntas de LECTURA-A1 por familia, k = 2).

## Qué aprende el generador

1. **Datos de posicionamiento publicados con rezago pierden casi todo.** El paper mide la semana siguiente al cambio de posición; acá,
   para no mirar el futuro, se entra 6 días después de la fecha del informe y el efecto ya no está. Una señal de datos semanales con
   rezago de publicación necesita un prior que diga que el efecto dura más que el rezago; si no, el generador debería descartarla antes
   de gastar una prueba.
2. **5 mercados semanales no alcanzan.** MDE80 de 0,50 desvíos por mes con 130 meses: cualquier efecto plausible queda debajo. Para
   señales semanales el generador debería exigir canastas de 10 o más mercados poco correlacionados, o no correr.
3. El signo cambia entre mercados de la misma clase (ZN y ZB): una señal sin consistencia dentro de la clase no es candidata a filtro.
