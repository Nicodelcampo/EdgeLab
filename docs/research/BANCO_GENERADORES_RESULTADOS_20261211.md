# Banco de señales plantadas: Mini-Builder, SQX y metamodelo sin fricción — resultados (2026-12-11)

Estado: PROVISIONAL — calibración del PROCESO. No evalúa estrategias ni va al contador global (igual que el PR 210).
Pre-registro: `docs/research/BANCO_GENERADORES_PREREGISTRO_20261211.md` (protocolos, regla de decisión y anexos fijados antes de correr).
North Star: sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Sólo DESC de A5; ningún dataset sellado.
Corridas en Kaggle (cuenta nicolasbuttaro), nada en la máquina de Nico.

## Mini-Builder y SQX

**Resultado: ninguno de los dos merece presupuesto de pruebas como detector.** Aplicada la regla pre-registrada al promedio de las
4 familias, el motor de Mini-Builder y el contrato de SQX quedan por debajo de la potencia de la cadena estándar (0,16 a 0,10 R neto/op).
El motor además pasa el tope de falsos. Por la regla fijada antes, el presupuesto de pruebas va a hipótesis prespecificadas y canastas de
primas, donde el PR 210 midió más potencia por prueba.

Promedio de 4 familias. Potencia en el mundo realista; P(algún falso) y descubrimientos falsos medios en el nulo neto_cero (peor caso);
FDR de lo confirmado con π = 0,05 según `prior_zoo.csv`.

| Proceso | Potencia 0,10 R | Potencia 0,25 R | P(algún falso) | Falsos medios | FDR π=0,05 | Cumple |
|---|---|---|---|---|---|---|
| cadena estándar (PR 210) | 0,16 | 0,21 | 0,010 | 0,02 | 0,55 | referencia |
| nulo de la búsqueda p95 (PR 210) | 0,35 | 0,83 | 0,040 | 0,04 | 0,68 | sí |
| Mini-Builder, motor (decide) | 0,09 | 0,17 | 0,052 | 1,55 | 0,92 | no |
| SQX, contrato (decide) | 0,10 | 0,14 | 0,005 | 0,01 | 0,50 | no |
| Mini-Builder, pantalla F1 (diagnóstico) | 0,67 | 0,73 | 0,862 | 13,82 | 0,96 | no |
| Mini-Builder, Top-30 (diagnóstico) | 0,42 | 0,60 | 1,000 | 30,00 | 0,98 | no |

PENDIENTE (03:05 UTC): en `externas_estructurales_a5` faltan las filas del nulo neto_cero de F1, Top-30 y motor (el log de la corrida
entera las cortó); sus promedios de falsos usan 3 familias hasta que termine `edgelab-gen-externas-estructurales-a5`. No cambia la
decisión: los dos procesos que deciden ya fallan por potencia.

Tablas completas: `banco_generadores_20261211/resumen_banco_generadores.csv` (por familia, junto con los protocolos del PR 210) y
`resumen_promedio_generadores.csv`. Las filas salen del log de la corrida entera (`edgelab-banco-generadores-20261211`, commit
`756fb0d1`) y de las corridas repartidas (commit `303caa2a`); donde se solapan, las filas son idénticas, como se esperaba de las semillas fijas.

### Qué dicen los números
- **Motor de Mini-Builder:** encuentra la señal plantada en 9 de cada 100 mundos a 0,10 R, la mitad que la cadena estándar, y en el nulo
  aprueba algo falso en el 5 % de los mundos. Sólo en `orb_v3_mecanica` llega a 0,22, y ahí su FDR en realista es 0,42.
- **Contrato de SQX:** es el filtro más limpio de todos (P(algún falso) 0,005 y la menor FDR con π = 0,05), pero detecta poco: 0,10 a
  0,10 R y 0,14 a 0,25 R. Las exigencias de R ≥ 0,10, ≥ 200 operaciones y estabilidad por bloques descartan casi todo efecto chico.
  Sirve como puerta final sobre algo ya detectado, no para encontrar.
- **Pantalla F1 y Top-30:** detectan mucho porque aprueban casi todo. F1 deja 13,8 falsos de media por mundo nulo; el Top-30 entrega
  siempre 30 celdas. Explican por qué el motor necesita su nulo: sin él, la búsqueda de Mini-Builder es pura sobre-selección.
- **Nulo de la búsqueda p95 (PR 210):** es el único proceso medido en este banco que cumple la regla (0,35 y 0,040). Ya era la puerta
  de confirmación del PR 210; este resultado no la cambia.

### MEDIDO / NO MEDIDO
- MEDIDO: la estadística de selección y de confirmación de cada proceso (pantalla F1, Top-30, motor con 39 nulos en bloques de 5,
  contrato `sqx_calidad.REQ` con todo lo calculable) sobre las mismas 4 tablas, mundos y semillas del PR 210. Sólo DESC de A5.
- NO MEDIDO: el compositor de bloques de Mini-Builder sobre precios, el genético real de StrategyQuant X (programa de Windows con licencia,
  no corre en Kaggle), la fábrica v3, la correlación con cartera y la REP real (2/7).
- Las dos emulaciones favorecen a los procesos (desvíos 2 y 3 del pre-registro): el motor elige sus nulos sin el efecto plantado y el
  genético real busca en más combinaciones que las celdas del banco. La potencia medida es una cota superior: el proceso real detecta
  igual o menos. Por eso el resultado negativo es firme; un resultado positivo habría necesitado confirmación.

### Cómo podría cambiar
Si con la REP real o con precios reales el motor o el contrato detectan ≥ 0,5 a 0,10 R con falso ≤ 0,05, la recomendación cambia
(pre-registro, «Cómo podría refutarse»).

### Bitácora de corridas
Estado al 2026-12-12 01:15 UTC: la corrida entera (commit `756fb0d1`, script en `banco_generadores_20261211/kaggle/corrida_entera.py`)
corre desde las 22:14 UTC con las 4 familias en paralelo, un proceso cada una. Kaggle no muestra el log hasta que termina.
Para acelerar las familias ORB se preparó una versión repartida en 4 procesos por familia (`kaggle/repartida_*.py`, commit
`303caa2a`, opción `--tramos`, mismas semillas, filas idénticas). No se pudo lanzar: la cuenta principal tiene sus 5 sesiones
de CPU ocupadas y las dos cuentas extra no tienen internet en sus notebooks, así que no pueden clonar el repo.

**Avance 2026-12-12 02:10 UTC, orb_v2_multiclase terminada** (Kaggle `edgelab-gen-orb-v2-multiclase` v1, commit `303caa2a`, repartida
en 4 procesos, 27 min; tabla en `banco_generadores_20261211/resumen_orb_v2_multiclase.csv`, transcripta del log). A 0,10 R, poder y
P(algún falso) en neto_cero, contra la cadena estándar del PR 210 en esta familia (0,17 y 0,015):
- `mini_builder_f1`: poder 0,76 pero P(algún falso) 0,925 (10,2 descubrimientos falsos de media por mundo nulo).
- `mini_builder_top30`: poder 0,26 con P(algún falso) 1,00 (siempre entrega 30 celdas).
- `mini_builder_motor`: poder 0,03, P(algún falso) 0,065.
- `sqx_contrato`: poder 0,09, P(algún falso) 0,005.
Ninguno cumple la regla en esta familia. La regla se aplica al promedio de las 4 familias cuando estén todas.

**Avance 2026-12-12 02:50 UTC, orb_v3_mecanica terminada** (Kaggle `edgelab-gen-orb-v3-mecanica`, commit `303caa2a`, repartida
en 4 procesos, 70 min; tabla en `banco_generadores_20261211/resumen_orb_v3_mecanica.csv`, transcripta del log). A 0,10 R, poder y
P(algún falso) en neto_cero, contra la cadena estándar del PR 210 en esta familia (0,28 y 0,015):
- `mini_builder_f1`: poder 0,79 pero P(algún falso) 0,995 (23,6 descubrimientos falsos de media por mundo nulo).
- `mini_builder_top30`: poder 0,77 con P(algún falso) 1,00.
- `mini_builder_motor`: poder 0,22, P(algún falso) 0,075; FDR 0,42 en realista a 0,10 R.
- `sqx_contrato`: poder 0,16, P(algún falso) 0,005.
Tampoco cumple ninguno. El motor se acerca en poder pero pasa el tope de falsos (0,075 > 0,05) y su FDR es alto.

Cuentas de Kaggle: tras verificar el teléfono, `nicobuttaro` ya resuelve nombres y clona el repo (prueba de red v2, 02:43 UTC);
`nicolasbutta` sigue sin red. La familia de reversión corre repartida en `nicobuttaro/edgelab-banco-gen-reversion` v2.

Al terminar: `tools/banco_generadores_leer_log.py` reconstruye las tablas del log y `tools/banco_generadores_comparar.py --resumen`
aplica la regla pre-registrada contra el resumen del PR 210.

## Metamodelo sin `fric_r` (pedido de RONDA2.md, decisión 7)
Misma medición del PR 210: `banco_plantado.candidatas` sin cambios (semilla 20261212), 2.000 mundos realistas por familia (80.000
candidatas congeladas) y, sólo para probar, 1.000 mundos neto_cero por familia (40.000). Validación dejando afuera una familia entera.
Control: el modelo completo reproduce exactamente `metamodelo_validacion.csv` del PR 210 (AUC 0,914 / 0,924 / 0,943 / 0,895).
Corrida: Kaggle `nicolasbuttaro/edgelab-metamodelo-sin-friccion-20261211` v1, commit `6ecbe17b`. Datos en
`docs/research/banco_generadores_20261211/metamodelo_sin_friccion_*.csv` (transcriptos del log de Kaggle, redondeo a 3 decimales:
el proxy de este contenedor no deja bajar los archivos de salida). sha256 de los coeficientes: `dca0d025…3ce0`.

| familia afuera | realista: t | completo | sin fric_r | ganancia sin fric_r | neto_cero: t | completo | sin fric_r | ganancia |
|---|---|---|---|---|---|---|---|---|
| externas_estructurales_a5 | 0,858 | 0,914 | 0,903 | +0,045 | 0,826 | 0,787 | 0,810 | −0,016 |
| orb_v2_multiclase | 0,863 | 0,924 | 0,909 | +0,046 | 0,867 | 0,816 | 0,824 | −0,043 |
| orb_v3_mecanica | 0,902 | 0,943 | 0,938 | +0,036 | 0,876 | 0,869 | 0,867 | −0,009 |
| reversion_extremos_mc | 0,861 | 0,895 | 0,887 | +0,026 | 0,800 | 0,795 | 0,801 | +0,001 |
| **media** | 0,871 | 0,919 | 0,909 | **+0,038** | 0,842 | 0,817 | 0,825 | **−0,017** |

Falsos al congelar 1 por mundo (mundos con señal): realista t 0,377 → sin fric_r 0,335 de congeladas falsas; neto_cero t 0,566 →
sin fric_r 0,608. Con 3 por mundo: realista 0,426 → 0,386; neto_cero 0,586 → 0,608.

**Veredicto según la regla pre-registrada: NO se adopta; sigue ordenar por t.** Sin `fric_r` la ganancia en el mundo realista se
mantiene (+0,038 ≥ 0,02), pero en el mundo neto_cero es negativa en 3 de 4 familias (media −0,017) y congela más falsas que t. Lectura:
sacar la fricción no alcanza, porque el resto de los rasgos (media por operación, sesiones, celdas elegibles) también aprende cómo
luce el nulo del mundo realista (cada celda nula pierde su fricción). Fuera de ese mundo el orden aprendido empeora a t. El mercado
real no es ninguno de los dos mundos, y el orden por t es el único que no depende de cuál sea. Esto cierra la condición de RONDA2
(decisión 7) en contra; cambiaría si un metamodelo entrenado en una mezcla de mundos gana ≥ 0,02 en ambos.

**Anexo 2 (exploratorio): entrenado con los dos mundos.** Notebook `edgelab-metamodelo-mezcla-20261211`, commit `17eae1c2`, mismas
candidatas. Sin `fric_r`, ganancia sobre t por familia: realista +0,040 / +0,040 / +0,024 / +0,018 (media +0,031); neto_cero
0,000 / −0,028 / +0,008 / +0,001 (media −0,005). La regla pedía ≥ 0,02 en cada mundo: **tampoco pasa**. Mezclar mundos sólo
reparte la ventaja: gana en el mundo que domina el entrenamiento y empata o pierde en el otro. Conclusión firme para RONDA2: el
metamodelo no mejora a t de forma robusta al mundo nulo; se ordena por t. (Los coeficientes que imprime el anexo 2 son los del
entrenamiento sólo realista; la validación sí usa la mezcla.)
