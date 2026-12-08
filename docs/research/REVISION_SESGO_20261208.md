# Revisión de sesgo — conclusiones de Antigravity y del agente en la nube (2026-12-08)

Estado: VIGENTE — revisión pedida por Nico el 2026-12-08: «noto demasiada diferencia entre las conclusiones de Antigravity (muy
optimistas) y las tuyas (muy pesimistas); repasá todo tu trabajo». Sin corridas nuevas sobre holdout: sólo relectura de los artefactos
y dos medidas de diagnóstico sobre datos de desarrollo ya mirados (mesetas en R por día; correlación gap ATR contra T).

## Conclusión

Los dos lados tenían sesgo, pero no del mismo tamaño ni de la misma clase.

- **Antigravity** sobrestimó por **errores de método** que siguen en pie: series mal etiquetadas, réplica dentro de la muestra del
  vendedor, «CONFIRMADO_OOS» sin prueba, puntos en vez de R, filtros elegidos después de ver y un e-proceso calculado dentro de la
  muestra. Esos errores cambian el signo o la validez de la evidencia; no son matices.
- **El agente en la nube** subestimó por **lectura**: interpretó un artefacto de Sharpe como daño, afirmó sin medir que el gap ATR
  era T, exageró la fragilidad de U1-CRUZADO con N 32, omitió un resultado favorable del e-proceso (baja la caída) y aplicó el
  criterio de validación donde correspondía el nivel operativo de `docs/cartera/EDGES_PROBABLES.md`. Ninguno de esos errores
  convierte algo en edge, pero varios cerraban puertas que la evidencia deja abiertas.

Lo que no cambia con la revisión: **0 edges promovidos**; ningún resultado de esta etapa habilita tamaño real nuevo.

## Antigravity: lo que sigue en pie (optimismo sin respaldo)

| Afirmación | Problema | Fuente |
|---|---|---|
| Pares «FRANKLIN_SUB» con meseta y confirmación | Las series `FS_*` son módulos de FundedSync, no Franklin; su REP cae dentro de la muestra que vio el vendedor (2020–26) | `F-MESETAS-PARES-FRANKLIN-SUB` |
| «CONFIRMADO_OOS» | Etiqueta sin prueba estadística detrás | ídem |
| Resultados en puntos | En R cambian de orden y tamaño (K35–K39) | `MEDIR_EN_R_20261102.md` |
| Filtros de régimen que mejoran | Ayudan en 2 de 4 casos y empeoran en 2: elegidos después de ver | ídem |
| E-process como gestor | Calculado dentro de la muestra | ídem |
| FS_O vigente | Muerto desde 2025-10 | ídem |
| ZGAP macro A5 | HOLDOUT A5 ≈ 0 (−0,001 R/op), pre-registro inexistente | `holdout_a5_zgap_m15_20261208/FUERA_DE_CADENA.md` |

## Agente en la nube: lo que se corrige (pesimismo sin respaldo)

| Conclusión original | Corregida | Dirección | Dónde |
|---|---|---|---|
| Las canastas descorrelacionadas «rinden peor» que la mejor celda y la descorrelación «amplifica el sobreajuste» | Con media negativa, menos varianza da un Sharpe más negativo aunque se pierda menos. En R por día: B0 −0,027, B2 −0,023, B3 −0,022. Diversificar no crea ventaja pero tampoco daña | menos pesimista | `ortogonalidad_mesetas_20261208/RESULTADO.md` |
| El gap ATR del marketplace «es T con otra entrada» | Medido: correlación diaria 0,27 con T (0,38 en días comunes, 67 % misma dirección). Emparentado, no idéntico; puede ser una pata adicional de T+R con pre-registro | menos pesimista | `exploracion_marketplace_sqx_20261207/AUDITORIA_PROFUNDIDAD.md` |
| El traslado «borra» U1-CRUZADO, que es «frágil»; bajar la decisión 7 a papel | 32 operaciones, −0,018 contra +0,089: ≈ 1,2 errores estándar. Compatible con fragilidad o con ruido. La decisión 7 (1 MNQ fijo hasta que decida el e-proceso) se mantiene | menos pesimista | `u1_cruzado_traslado_20261208/RESULTADO.md`, `DECISIONES_20261208.md` |
| El gestor E-process de Antigravity empeora Ret/MDD en 6 de 10 | También baja el MDD en 8 de 10 (R_ES 31,5→21,2; FR_NQ 15,6→7,5; SOMSF_ES 27,5→16,0). Es un control de caída, útil en una prop; medido dentro de la muestra | más equilibrada | `F-MESETAS-PARES-FRANKLIN-SUB` |
| «No hay nada que valga la pena re-correr» | Bajo el nivel operativo, Z RTY (promedio de grilla) es candidata POSIBLE a papel y tamaño mínimo, no a validación: su prueba formal no tiene potencia (≈ 3 ops/mes) pero eso no la refuta | menos pesimista | abajo |

## Qué se hace distinto

1. **Leer en la unidad que importa para la decisión.** Para una cartera o una prop, R por día y caída; el Sharpe sólo se compara
   entre series con media del mismo signo.
2. **Afirmar identidad o fragilidad sólo midiéndola**, con su error estándar escrito al lado. «≈ 1,2 SE» no es evidencia de nada.
3. **Distinguir validación de operación.** El embudo decide qué se promueve; `EDGES_PROBABLES.md` decide qué se opera chico con
   probabilidad posterior. Responder «nada sirve» con el criterio del embudo cuando la pregunta es operativa es el mismo error que
   Nico marcó el 29-nov («demasiado estricto»).
4. **Reportar los dos lados de una herramienta** (retorno y caída), no sólo el que confirma la lectura previa.

## Propuestas que quedan para decidir (no ejecutadas)

- **Z RTY como POSIBLE** en `config/cartera/edges_probables.json`: papel y forward con tamaño mínimo. Bloqueo: RTY no está en el
  dataset sellado; agregar RTY/EMD al sellado es el paso previo.
- **Gap ATR como pata de T+R**: pre-registrar una sola especificación y leerla en REP de A5, con la advertencia de que la muestra
  2020–26 está mirada por el vendedor de T.
- **E-process como control de caída** en cuentas prop: medirlo fuera de muestra (forward) sobre las canastas vigentes, no sobre las
  series de Antigravity.
