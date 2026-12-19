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

## Siguiente paso

1. Nico decide si el libro oficial pasa a priors de mezcla por tasa base (cambia tamaños en `EDGES_PROBABLES.md`).
2. Punto 6 de la espiral: re-auditar las PISTA_VIVA que eligieron entre muchas variantes sin corte calibrado.
3. La búsqueda de familias nuevas sigue en mecanismos compartidos con tasa alta (reversión, carry, calendario) y en clases de activo amplias (cripto, ETFs/CFD), según el inventario.
