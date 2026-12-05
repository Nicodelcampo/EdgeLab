# EOD_MOM_M1: resultado de la exploración en DESC (2026-12-05)

Estado: RESULTADO — EF2 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md), 12 pruebas contadas en `TRIAL_REGISTRY_GLOBAL.jsonl`. REP y
HOLDOUT A5 no se leen: no hay nominadas. Datos en [DESC.json](DESC.json); runner `tools/eod_momentum_m1.py desc`.

## Veredicto: **REFUTADA (a)** neto, con potencia
- Las 12 pruebas dan R neto negativo: **−0,018 a −0,062 R/op**, t entre −1,9 y −8,5, con n entre 583 y 2.433.
- 0 nominadas.
- Los años positivos van de 0/18 a 5/18.
- La potencia previa era 0,99 para +0,025 R/op. Esto no es falta de N.

| Índice | Regla | n | R/op | t | Exceso sobre la exposición | t del exceso | Años > 0 |
|---|---|---:|---:|---:|---:|---:|---:|
| NQ | R1 | 2.433 | −0,043 | −6,5 | +0,005 | 0,8 | 4/18 |
| NQ | RP | 2.412 | −0,042 | −6,3 | +0,006 | 0,9 | 4/18 |
| NQ | AMBAS | 1.235 | −0,035 | −3,8 | +0,013 | 1,5 | 4/18 |
| ES | R1 | 2.417 | −0,062 | −8,5 | +0,004 | 0,5 | 2/18 |
| ES | RP | 2.355 | −0,061 | −8,0 | +0,005 | 0,6 | 4/18 |
| ES | AMBAS | 1.181 | −0,056 | −5,2 | +0,011 | 1,0 | 3/18 |
| YM | R1 | 2.431 | −0,043 | −6,0 | +0,002 | 0,3 | 1/18 |
| YM | RP | 2.384 | −0,030 | −4,1 | +0,015 | 2,1 | 5/18 |
| YM | AMBAS | 1.183 | −0,027 | −2,5 | +0,019 | 1,7 | 3/18 |
| RTY | R1 | 1.106 | −0,034 | −3,9 | −0,007 | −0,8 | 2/9 |
| RTY | RP | 1.096 | −0,018 | −2,0 | +0,010 | 1,1 | 3/9 |
| RTY | AMBAS | 583 | −0,026 | −2,2 | +0,002 | 0,2 | 0/9 |

Diagnóstico de grilla: sin grilla. Son 3 reglas por índice y AMBAS es el subconjunto de acuerdo de R1 y RP (≈ 50 % de los días). Los
largos son ≈ 52–55 % de las operaciones. La sd por operación (0,29–0,37 R) coincide con el supuesto del plan (0,3).

Episodios: en [DESC.json](DESC.json) (`por_anio`). Ningún índice tiene mayoría de años positivos.

## Lectura (mecanismo)
- **El mecanismo existe, pero es chico.** La señal le gana a la exposición de la misma franja por +0,002 a +0,019 R/op. Los excesos son
  positivos en 11 de 12, consistentes con Gao y otros. El mejor es RP y AMBAS en YM, con t ≈ 2.
- **La fricción lo tapa.** El comparador de exposición queda en ≈ −0,04 a −0,06 R/op: es el costo de entrar y salir en media hora
  contra un riesgo de 0,5 ATR. La continuación al cierre mueve ≈ 0,01 R y el viaje cuesta ≈ 0,05 R.
- **Por qué la medición vieja no lo vio, y por qué esta tampoco lo rescata:** antes faltaba N; ahora sobra, y el resultado es neto
  negativo con potencia.

## Para el builder
No entra como bloque de entrada propio. Sí sirve **como regla de manejo de posiciones que ya están abiertas**, sin costo de viaje
adicional:
- no cerrar a las 15:30 una posición intradía que va a favor del día;
- cerrar antes a las que van en contra.

Esa variante de salida (mantener hasta las 16:00 si r1 coincide con el lado) es una hipótesis nueva. Se prueba sólo sobre reglas que ya
operan (Franklin, T) en una tabla no mirada.

Aporte al referente: con 15 veces más N que la medición vieja, el momentum del cierre queda refutado neto: el mecanismo mueve ≈ 0,01 R y
la fricción cuesta ≈ 0,05 R. No se transfiere como entrada al builder; queda como posible palanca de salida para reglas abiertas.

## Adenda (2026-12-05): palanca de salida y revisión de re-mediciones (sin corrida)
**Palanca de salida «a favor del día hasta las 16:00».** No se corre, por K27:
- **Franklin ya sale a las 16:00.** Su salida es CIERRE_RTH_s1, cierre de la vela de las 15:55. Lo único nuevo sería cerrar a las 15:30 las
  posiciones que van contra el día.
- **El efecto esperado es muy chico.** Esas posiciones son una minoría, y la continuación de 15:30 a 16:00 vale ≈ 0,01 R. El efecto queda
  en ≈ +0,005 R por operación de la regla.
- **La potencia no alcanza.** Con 2.000 operaciones (Franklin NQ+ES, DESC) da 0,18; harían falta ≈ 22.000. Con +0,01 R/op, 0,44.
- **T no se porta** (lógica del producto con licencia).

Queda como ajuste de diseño de costo nulo, no como edge.

**Revisión de `REMEDICIONES_CANDIDATAS.md` contra lo hecho.** La re-medición de fondo («de 14 meses a M1 largo») ya se hizo para todo lo
medible en barras: `VEREDICTO_M1_20261117.md` (17/18-nov), `oro_a5_20261201`, `gen_sesion2` (1-dic) y esta. Las 40 familias de mayor
prioridad de la lista son zonas, footprint, ticks o señales de CFD y no se pueden re-medir en M1 sin ticks largos. Lo que quedó con
señal bruta y es transferible al builder como bloque o filtro:
- Franklin (bloque, ya en el catálogo intradía);
- víspera de feriado (+0,045 R neto, p 0,08, pista);
- la reversión LuxImb con zonas al 25 % (bruta real en 17 años, neta refutada por fricción): sólo como filtro de contexto o con stop amplio.

SOM es exposición (`nq_largos_apertura_a5_20261205`). R, Z y T son del producto con licencia y no se transfieren.
