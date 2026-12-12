# Chance de confirmar la familia IBS con la regla del PR 225: cuál cifra vale (2026-12-12)

Vale la de la cartera (PR 221), corregida a la baja por la puerta de bloques: **23 %** de confirmar la familia IBS con 24 meses de
forward y BH q 0,08, siempre que rija MDE-A1 (PR 211). Con la regla anterior (`cadena_2026`, la que hoy tiene `confirmar` en este
PR) la chance es **0 %**, porque la puerta de MDE80 declara SIN_POTENCIA antes de mirar el p. Mi 0,64 → 0,76 de
`REEVALUACION_CANDIDATOS.md` estaba mal: suponía una REP limpia que el lote 7 ya leyó y usaba el t mensual de DESC sin achicar.

## Corrida

`potencia_ibs_mundos.py` (salida `potencia_ibs_mundos.json`): 4.000 mundos por escenario, semillas 20261215 a 20261218. Cada mundo
genera sesiones con operaciones y aplica la cuenta de `analizar_tabla.confirmar`: inversión de signo por sesión (2.000
permutaciones), 5 bloques cronológicos, BH con k = 1 a q 0,08, ≥ 30 sesiones, ≥ 4/5 bloques positivos, media > 0, y aparte la puerta
de MDE80 contra el efecto de desarrollo. Mismo efecto y misma varianza que la cartera: familia IBS DESC+REP n 958, media +0,1246 R/op,
error agrupado por día 0,0498; posterior de la mezcla con π 0,3776 y fricción 0,022 → P(real) 0,9625, media si es real 0,0994.
Supuestos propios: 1,5 operaciones por sesión con correlación 0,5 dentro de la sesión y colas t con 4 grados; la varianza por
operación (1,38 R) se fija para reproducir el error agrupado de la cartera.

| Escenario | Ops | p ≤ 0,08 | Pasa p + bloques + media (MDE-A1) | CONFIRMADA con puerta MDE80 (cadena_2026) | MDE80 mediana |
|---|---|---|---|---|---|
| A. Cartera: sólo forward 24 m, μ de la posterior | 145 | 0,264 | **0,226** | 0,000 | 0,32 R |
| B. Sólo forward 24 m, μ = media de muestra +0,1246 | 145 | 0,331 | 0,288 | 0,000 | 0,32 R |
| C. Mi supuesto: REP limpia + forward, μ = DESC lote 6 +0,140 | 355 | 0,603 | 0,541 | 0,000 | 0,21 R |
| D. REP limpia + forward, μ de la posterior | 355 | 0,410 | 0,360 | 0,000 | 0,21 R |

## Por qué difieren

1. **La REP ya está leída.** El lote 7 leyó la REP de las cuatro celdas IBS (la cartera trabaja con DESC+REP, n 958 contra 732 de
   DESC). Para la familia sólo queda el forward: 145 operaciones en 24 meses. Mi cuenta sumaba unos 37 meses de REP limpia.
2. **El efecto.** Usé el t mensual de DESC del lote 6 (3,07) sin achicar. Con la REP incluida la familia baja a t 2,50 por operación,
   y la posterior de la mezcla la achica a +0,099 R/op. Pasar de C a D (sólo el efecto) baja 0,54 → 0,36; pasar de D a A (sólo la
   muestra) baja 0,36 → 0,23.
3. **La aproximación.** La cuenta de la cartera (z sobre la media) coincide con la fracción de p ≤ 0,08 (0,264 contra 0,264). La
   puerta de 4/5 bloques le quita unos 4 puntos. Mi aproximación con t mensual no reproducía ni la prueba por sesión ni los bloques.

## Lo que esto cambia

- **Integración del 225 con el 211:** al resolver el choque en `confirmar` hay que quedarse con MDE-A1 (el MDE80 se publica y no veta).
  Si quedara la puerta de `cadena_2026`, ninguna confirmación por forward de un efecto de 0,1 R podría salir CONFIRMADA en 24 meses:
  el MDE80 de 145 operaciones es 0,32 R.
- **IBS:** la cartera vive del freno en vivo, no de confirmar; la confirmación por forward es una apuesta de 23 %. Los contratos
  sueltos quedan en lo que da la cartera (15 % a 26 % para p ≤ 0,08), unos puntos menos con la puerta de bloques.
- **El resto de la tabla de `REEVALUACION_CANDIDATOS.md`** usa la misma aproximación con t mensual y sobreestima: sirve para ordenar,
  no como chance de confirmar.
