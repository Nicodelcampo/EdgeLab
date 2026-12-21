# Con la pata IBS retroceso, las cuentas LucidFlex de 50K y 25K rinden más por dólar de evaluación que la de 150K (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_RETROCESO_CUENTAS_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_retroceso_cuentas_20261219.py`, `tools/cartera_lucid.py`.

**Veredicto: RECOMIENDA_50K_UNOx3_B0: por la regla declarada, 50K con 3 micros por pata da 11,637 USD de cobro esperado por dólar de evaluación con la media del libro (1.108 USD por cuenta), y sigue positiva con la media escéptica. Descontando lo que la cuenta paga sin ventaja, el valor de la ventaja es 581,0 USD (6,11 por dólar), contra 3,23 en la mejor de 150K.**

Lectura en dos preguntas: ¿gana? Sí por dólar: las cuentas chicas ganan más por dólar de evaluación. 25K INV_VOL B400 vale 5,02 por dólar de ventaja neta; 150K, entre 2,37 y 3,23. La de 150K tiene más probabilidad de cobrar por intento (0,294 contra 0,17), pero cuesta más del doble. ¿De dónde? De dos cosas: de la ventaja contraída y de la forma de la cuenta. Con media cero el simulador también da cobro positivo (526,587 USD en 50K UNOx3): la pérdida está acotada a la evaluación y la ganancia no, así que la volatilidad sola vale algo. Lo que aporta la ventaja es la diferencia (valor_ventaja). El plan 50K UNOx3 es el que más depende de esa convexidad: si el simulador omite alguna regla de Lucid (consistencia, topes de retiro), es el primero que se cae.

## Por cuenta y plan, media del libro (0,51); valor de la ventaja = cobro esperado − cobro con media cero
| Cuenta | Plan | Costo | P(cobrar) | Cobro esperado | Con media cero | Valor de la ventaja | Por dólar | Valor escéptico |
|---|---|---|---|---|---|---|---|---|
| 50K | UNOx3 B0 | 95,2 | 0,17 | 1.108 | 526,587 | 581,0 | 6,11 | 316,0 |
| 25K | INV_VOL B400 | 45,5 | 0,142 | 388,327 | 159,703 | 229,0 | 5,02 | 129,0 |
| 25K | INV_VOL B200 | 45,5 | 0,138 | 366,586 | 156,17 | 210,0 | 4,62 | 130,0 |
| 50K | UNOx2 B0 | 95,2 | 0,142 | 667,085 | 256,645 | 410,0 | 4,31 | 212,0 |
| 50K | INV_VOL B400 | 95,2 | 0,151 | 544,977 | 164,044 | 381,0 | 4,0 | 236,0 |
| 150K | INV_VOL B400 | 214,25 | 0,254 | 840,349 | 147,762 | 693,0 | 3,23 | 349,0 |
| 150K | UNOx1 B0 | 214,25 | 0,294 | 641,039 | 36,259 | 605,0 | 2,82 | 313,0 |

## Qué se aprendió
- Para sumar dinero conviene más de una cuenta chica que una de 150K: el valor de la ventaja por dólar es 4–6 en 25K y 50K contra 2,4–3,2 en 150K.
- La elección robusta (menos dependiente de la convexidad) es INV_VOL B400 en 25K o 50K: valor por dólar 5,0 y 4,0, y con media cero cobra la mitad que 50K UNOx3.
- En 25K los planes de 2 y 3 micros por pata no entran (tope de 20 micros).

## Límites
- El simulador da cobro positivo con media cero: hay que verificar que reproduce todas las reglas de Lucid (consistencia, retiros, reinicios) antes de confiar en los planes más volátiles.
- Días DESC y REP desde 2020, sin HOLDOUT.
- Media contraída con el libro de la pata RET para toda la cartera.

## Sin medir
- Fidelidad del simulador a las reglas vigentes de Lucid.
- Varias cuentas en paralelo (correlación entre ellas).

Frecuencia: La de la cartera de 8 estrategias más ≈ 4,4 operaciones RET por mes.
Diagnóstico de grilla: simulación de cuenta con planes fijos; una regla de recomendación declarada antes.
Episodios: No aplica: simulación de cuenta.
K68: excluye — como las campañas de la pata.
