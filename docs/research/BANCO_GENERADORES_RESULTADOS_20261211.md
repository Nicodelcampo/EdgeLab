# Banco de señales plantadas: Mini-Builder, SQX y metamodelo sin fricción — resultados (2026-12-11)

Estado: PROVISIONAL — calibración del PROCESO. No evalúa estrategias ni va al contador global (igual que el PR 210).
Pre-registro: `docs/research/BANCO_GENERADORES_PREREGISTRO_20261211.md` (protocolos, regla de decisión y anexos fijados antes de correr).
North Star: sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Sólo DESC de A5; ningún dataset sellado.
Corridas en Kaggle (cuenta nicolasbuttaro), nada en la máquina de Nico.

## Mini-Builder y SQX
PENDIENTE: la corrida `nicolasbuttaro/edgelab-banco-generadores-20261211` sigue en Kaggle; esta sección se completa con su salida.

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
