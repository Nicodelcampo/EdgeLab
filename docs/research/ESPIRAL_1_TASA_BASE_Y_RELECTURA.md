# Espiral 1: el libro de evidencia con la tasa base medida, y la re-lectura combinada de pistas débiles

Estado: RESULTADO (sensibilidad del libro de evidencia; no modifica `LIBRO_EVIDENCIA.json` ni `EDGES_PROBABLES.md`; no gasta pruebas)
Fecha: 2026-12-19
Insumos: `docs/research/INVENTARIO_APERTURAS.md` (tasa de confirmación por mecanismo), `docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json` y `tools/vias_rentabilidad.py` (posterior sobre grilla, que ya admite priors de mezcla). Scripts locales: `runs/tasa_base/`.

Frecuencia: no aplica (revisión del libro de evidencia de 20 candidatas).

Lectura en dos preguntas:
- Pregunta 1 (¿qué candidatas son probablemente reales con la tasa base medida?): las tres del Núcleo 3P. CRIPTO_COMBO, TEMPORADA_INTL4 e IBS_US2 quedan arriba con P(Sharpe > 0,3) de 0,93, 0,78 y 0,64. Les siguen PRIMAS_CANASTA, CM4, CARRIL2, MOTOR_V2 y OFI, entre 0,39 y 0,50. El resto queda por debajo de 0,3.
- Pregunta 2 (¿depende del supuesto?): el orden se mantiene con el componente real N(0,5; 0,3), N(0,7; 0,3) y N(1,0; 0,4). Lo que cambia mucho respecto del libro vigente son las candidatas sin muestra limpia o con prior optimista (NQ_TR 0,66 → 0,07) y las de mecanismos de baja tasa (ruptura, volatilidad).

## Prior

El libro vigente usa una normal única por candidata, N(mu0, tau), declarada a mano. La variante reemplaza todos los priors por una mezcla con la tasa base medida:
- **Componente real:** N(0,7; 0,3), con probabilidad igual a la tasa de confirmación de su mecanismo en el inventario (reversión 0,16, carry 0,16, calendario 0,15, tendencia 0,13, microestructura 0,12, volatilidad 0,10, ruptura 0,08, general 0,10).
- **Componente nulo:** N(0; 0,1).

La tasa de confirmación es una cota alta de la tasa de ventajas verdaderas, porque cuenta confirmaciones parciales. Pero la potencia < 1 la subestima. Los dos sesgos van en direcciones opuestas; se usa tal cual.

Con un prior de mezcla, P(> 0) pierde sentido (el componente nulo aporta ≈ 0,5 por simetría). La medida es **P(Sharpe > 0,3)**, que aproxima «la ventaja es real».

| Candidata | Mecanismo | Tasa | Media vigente | P(>0) vigente | Nivel vigente | Media con tasa base | P(>0,3) con tasa base | Rango P(>0,3) según el componente real |
|---|---|---|---|---|---|---|---|---|
| CRIPTO_COMBO | micro | 0.12 | 0.95 | 1.00 | PROBABLE | 0.96 | **0.93** | 0.86–0.98 |
| TEMPORADA_INTL4 | calendario | 0.15 | 0.59 | 0.99 | PROBABLE | 0.61 | **0.78** | 0.72–0.74 |
| IBS_US2 | reversion | 0.16 | 0.56 | 0.97 | PROBABLE | 0.55 | **0.64** | 0.54–0.68 |
| PRIMAS_CANASTA | carry | 0.16 | 0.49 | 0.98 | PROBABLE | 0.41 | **0.50** | 0.42–0.49 |
| CM4 | micro | 0.12 | 0.54 | 0.91 | PROBABLE | 0.40 | **0.44** | 0.34–0.53 |
| CARRIL2 | reversion | 0.16 | 0.47 | 0.98 | PROBABLE | 0.31 | **0.42** | 0.41–0.31 |
| MOTOR_V2 | general | 0.10 | 0.42 | 0.91 | PROBABLE | 0.36 | **0.41** | 0.33–0.45 |
| OFI | micro | 0.12 | 0.49 | 0.91 | PROBABLE | 0.34 | **0.39** | 0.32–0.41 |
| IBS_NQ | reversion | 0.16 | 0.26 | 0.79 | POSIBLE | 0.23 | **0.28** | 0.24–0.25 |
| PRE_FOMC | calendario | 0.15 | 0.30 | 0.90 | PROBABLE | 0.18 | **0.22** | 0.23–0.14 |
| SOM_FRANKLIN | ruptura | 0.08 | 0.27 | 0.83 | POSIBLE | 0.13 | **0.15** | 0.12–0.15 |
| TESOROS_FIN_MES_LARGO | calendario | 0.15 | 0.25 | 0.80 | POSIBLE | 0.10 | **0.14** | 0.11–0.15 |
| CRIPTO_V3 | tendencia | 0.13 | 0.13 | 0.62 | PISTA | 0.10 | **0.13** | 0.11–0.12 |
| MACRO_RP | carry | 0.16 | 0.30 | 0.89 | PROBABLE | 0.09 | **0.11** | 0.11–0.07 |
| FXF3 | calendario | 0.15 | 0.00 | 0.50 | PISTA | 0.06 | **0.08** | 0.08–0.06 |
| C2VZ_GLOBEX | volatilidad | 0.10 | 0.18 | 0.78 | POSIBLE | 0.07 | **0.08** | 0.08–0.05 |
| MVC1 | tendencia | 0.13 | 0.24 | 0.88 | PROBABLE | 0.07 | **0.07** | 0.08–0.04 |
| NQ_TR | ruptura | 0.08 | 0.66 | 0.77 | POSIBLE | 0.06 | **0.07** | 0.06–0.08 |
| RQ5 | ruptura | 0.08 | 0.15 | 0.69 | POSIBLE | 0.06 | **0.06** | 0.06–0.04 |
| BONOS_GD30_AL30 | general | 0.10 | -0.16 | 0.36 | PISTA | 0.02 | **0.04** | 0.04–0.03 |

## Lectura

1. **El Núcleo 3P resiste la tasa base:** es lo único con P(> 0,3) ≥ 0,6.
2. **Bajan mucho:**
   - NQ_TR (0,66 de media → 0,06): no tiene muestra limpia y su prior suponía 55 % de ser real.
   - MACRO_RP y MVC1: su único holdout es débil.
   - PRE_FOMC, C2VZ_GLOBEX, RQ5, SOM_FRANKLIN: mecanismos de tasa baja con evidencia limpia chica.

   Con la tasa base, el libro vigente sobreestima justo las patas intradía y las de poca evidencia limpia.
3. **CARRIL2** baja de media 0,47 a 0,31. Su holdout (1,06) es fuerte, pero la transferencia a índices extranjeros desde 2009 (0,24) arrastra hacia abajo en cuanto el prior deja de ser generoso.

## Re-lectura combinada de pistas débiles (punto 4 de la espiral)

Grupos con mecanismo compartido y lecturas débiles por separado:
- **IBS intradía o de cierre en índices de EE. UU.:** IBS_NQ, IBS en la sesión siguiente (REP t 0,99), retroceso de la lente IBS (REP p 0,055).
- **Ruptura y apertura en NQ/ES:** SOM_FRANKLIN, RQ5, NQ_TR.

Combinarlos no produce una candidata confirmable:
- con la tasa base, cada pieza tiene P(real) entre 0,06 y 0,28;
- y sus lecturas limpias están gastadas o contaminadas: el HOLDOUT A5 de Carril 2 contiene los días de IBS, y el de T/Franklin/SOM ya se leyó.

Una combinación sería una familia nueva sin REP ni HOLDOUT limpios; solo se puede confirmar en forward. Ya están en forward con e-proceso, así que no hay una lectura nueva que hacer.

**Conclusión de la espiral 1:** aplicar lo nuevo a lo viejo no generó candidatas nuevas, pero cambia el tamaño recomendable de varias patas. Es una propuesta de revisión del libro, que decide Nico: el libro vigente no se toca.


## Corrección (2026-12-19, a pedido de Nico): la caída era en buena parte un error del cálculo

Nico sospechó que una sola pasada no podía bajar tanto la confianza. Tenía razón. Había tres sesgos en el cálculo de arriba:
1. **Métricas distintas:** el libro vigente se comparó por P(> 0) y la variante por P(> 0,3). Parte de la «caída» era cambiar de vara.
2. **Doble castigo:** la tasa de ≈ 10 % es sobre todas las campañas, incluidas las que murieron en DESC. Las candidatas del libro ya pasaron DESC, y esa evidencia de selección no entra en la verosimilitud. Con la tasa incondicional se las castiga dos veces. La tasa correcta es la condicional: entre las campañas que leyeron REP u HOLDOUT, cuántas confirmaron. Por mecanismo: reversión 0,38, tendencia 0,30, microestructura 0,29, carry 0,26, calendario 0,25, volatilidad 0,22, ruptura 0,22, general 0,24 (n entre 31 y 103).
3. Las lecturas SIN_POTENCIA cuentan como no confirmadas aunque no decidieron. Eso hace que la tasa condicional siga siendo conservadora.

Misma vara para las tres versiones, P(Sharpe > 0,3):

| Candidata | Libro vigente | Tasa incondicional (error) | **Tasa condicional** |
|---|---|---|---|
| CRIPTO_COMBO | 0.97 | 0.93 | **0.97** |
| TEMPORADA_INTL4 | 0.89 | 0.78 | **0.86** |
| IBS_US2 | 0.80 | 0.64 | **0.84** |
| CM4 | 0.73 | 0.44 | **0.70** |
| CARRIL2 | 0.77 | 0.42 | **0.68** |
| MOTOR_V2 | 0.65 | 0.41 | **0.66** |
| OFI | 0.70 | 0.39 | **0.65** |
| PRIMAS_CANASTA | 0.78 | 0.50 | **0.64** |
| IBS_NQ | 0.45 | 0.28 | **0.54** |
| SOM_FRANKLIN | 0.45 | 0.15 | **0.35** |
| PRE_FOMC | 0.50 | 0.22 | **0.34** |
| CRIPTO_V3 | 0.35 | 0.13 | **0.29** |
| TESOROS_FIN_MES_LARGO | 0.43 | 0.14 | **0.23** |
| NQ_TR | 0.55 | 0.07 | **0.20** |
| MACRO_RP | 0.50 | 0.11 | **0.19** |
| MVC1 | 0.39 | 0.07 | **0.18** |
| RQ5 | 0.30 | 0.06 | **0.17** |
| C2VZ_GLOBEX | 0.31 | 0.08 | **0.17** |
| FXF3 | 0.14 | 0.08 | **0.14** |
| BONOS_GD30_AL30 | 0.15 | 0.04 | **0.11** |

**Lectura corregida:**
- Las 8 primeras (CRIPTO_COMBO, TEMPORADA_INTL4, IBS_US2, CM4, CARRIL2, MOTOR_V2, OFI, PRIMAS_CANASTA) quedan como en el libro vigente (±0,14); IBS_US2 e IBS_NQ suben.
- Las caídas reales son pocas y tienen causa: NQ_TR 0,55 → 0,20 (sin muestra limpia, prior con 55 % de ser real), MACRO_RP 0,50 → 0,19, MVC1 0,39 → 0,18, TESOROS_FIN_MES 0,43 → 0,23, PRE_FOMC 0,50 → 0,34.
- La sección de lectura de arriba queda reemplazada por esta.
- Propuesta para Nico: si el libro pasa a priors de mezcla, que sea con la **tasa condicional**.

## Re-auditoría de pistas vivas elegidas entre muchas variantes (punto 6)

Se cruzaron las PISTA_VIVA de `FACTORES.jsonl` con el número de pruebas de su campaña (`TRIAL_REGISTRY_GLOBAL.jsonl`) y el t o p que reportan, contra el corte de la mejor entre k: independiente, y con k efectivo √k. Script: `runs/tasa_base/` (local).
- 16 pistas con k ≥ 5 y un t legible. 5 sobreviven, 4 son dudosas y 7 no superan.
- La lectura completa de las señaladas muestra que **ya declaran su multiplicidad y ya están derivadas a forward**: F-CONNORS-INDICES-SQX y F-TURTLES-ORO-VIERNES («no sobrevive BH sobre 136»), F-FRANKLIN-NY-LONDRES-VWAP («no nominada por BH sobre 18»), F-NOCHE-MOVIDA-Z-Y-PREAPERTURA-ES («no pasa BH sobre 4»), F-T-REVISADO-EN-R (grilla completa 81/81 y PBO).
- La extracción automática toma la cifra equivocada en varios casos (por ejemplo, el t de −1,88 de F-T-REVISADO no es el de la regla). **No se reclasifica nada.**

**Lo que falta es estructura, no corrección:** los factores no guardan el tamaño del menú, el t de la elegida ni el corte con que se la eligió. Hay que leerlos del texto. Propuesta: que `python -m edgelab cerrar` pida en `LECTURA.json` un bloque `busqueda` (k del menú, t de la elegida, corte calibrado con `politica_motor.calibrar` o BH), para que la próxima re-auditoría sea mecánica.

## Siguiente paso

1. Nico decide si el libro oficial pasa a priors de mezcla con la tasa **condicional** (cambia poco el Núcleo 3P y baja NQ_TR, MACRO_RP, MVC1, TESOROS_FIN_MES y PRE_FOMC).
2. Agregar el bloque `busqueda` a `LECTURA.json` en `edgelab cerrar`.
3. La búsqueda de familias nuevas sigue en mecanismos compartidos con tasa alta (reversión, carry, calendario) y en clases de activo amplias (cripto, ETFs/CFD), según el inventario.
