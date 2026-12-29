# Frecuencia y resultado mensual para cuentas prop
Estado: EXPLORACION. Sólo DESC. Seis reglas fijadas en bd830219. Ninguna se nomina.

## Corrección de las tandas anteriores

En config/necesidades.json y docs/CONTEXTO_SESION_CODEX.md la exigencia es al menos 4 operaciones al mes, 100 proyectadas en REP o potencia de 0,50, bruto requerido de hasta 0,60 desvíos, contratos micro CME y posiciones cerradas antes de 16:40 NY. La directiva FRECUENCIA_PROP_20261119 pide comparar R por mes, t mensual y meses positivos. Los mínimos propios de las tandas anteriores no sustituían esos requisitos.

| Complemento desde 2020 | Operaciones DESC | Por mes | REP esperadas |
|---|---:|---:|---:|
| Oro original | 84 | 1,83 | 25,6 |
| Russell original | 103 | 2,24 | 31,3 |
| Ambos originales | 187 | 4,07 | 56,9 |
| Russell VIX alto | 35 | 0,76 | 10,7 |
| Ambos VIX alto | 64 | 1,39 | 19,5 |
| Oro original y Russell VIX alto | 119 | 2,59 | 36,2 |

Calendario común de enero 2020 a septiembre 2026, 46 meses DESC y 14 REP. Se cuentan operaciones, incluso dos en una fecha si son contratos distintos. La proyección multiplica la tasa por meses del calendario, sin consultar datos de REP. No se acreditó potencia alternativa. La dupla original pasa sólo el piso mensual de estos dos requisitos. Retirar la propuesta de promover variantes de baja frecuencia. Conservar los factores como antecedentes.

## Iteración nueva

Antes de los resultados se contaron oportunidades completas de HUECOS_OPS. La contrapartida de órdenes al abrir EE. UU. puede revertir el movimiento nocturno. Se eliminó el requisito de magnitud extrema. Si la apertura de 09:30 a 10:00 contradice 03:00 a 09:30, se clasifica como reversión. Si lo acompaña, continuidad. Se opera a favor de 09:30 a 10:00, sin operar cambio cero, entrada 10:02 y cierre 14:21 NY o stop cercano a USD 240 incluido costo antes de posibles huecos. Un micro. El control usa el mismo sentido de la apertura en las otras fechas. Sin consultar nuevas fuentes externas. Se excluyen ventanas de empalme. El calendario incluye meses sin señal, incluso anteriores a la primera operación del año inicial. Las seis cumplen los mínimos de conteo y costo en el período completo y en el recorte reciente para frecuencia. El costo relativo se calcula una vez por contrato desde 2015 o inicio posterior con la fórmula de movimiento_costo y costo de micro, sobre las oportunidades disponibles.

| Mercado y condición | n | Ops/mes | Bruto USD | Neto USD | R/mes | t mensual | Meses positivos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Oro reversión | 943 | 7,25 | 3,49 | −3,43 | −0,104 | −0,92 | 44,6 % |
| Oro continuidad | 946 | 7,28 | −0,10 | −7,02 | −0,213 | −1,98 | 38,5 % |
| Russell reversión | 500 | 8,33 | 5,45 | 2,57 | 0,089 | 0,79 | 61,7 % |
| Russell continuidad | 466 | 7,77 | 2,09 | −0,79 | −0,026 | −0,16 | 51,7 % |
| Dow reversión | 1.045 | 7,26 | −0,54 | −4,28 | −0,130 | −1,92 | 40,3 % |
| Dow continuidad | 1.185 | 8,23 | −0,16 | −3,91 | −0,134 | −1,80 | 43,1 % |

Oro desde 2008, Russell desde 2018 y Dow desde 2006. Russell reversión dejó USD 1,57 con costo adverso. Su bruto quedó por debajo de dos veces la fricción. p mensual 0,212, p placebo 0,197 y q 0,975. No simular cuentas ni gastar validación. El universo reutilizado exige disponibilidad de precios posteriores y puede omitir stops en huecos. Las señales comparten antecedentes ya explorados. El volumen de oportunidades no acredita una ventaja.

## Cambios y revisión del repo

1. Se agregó a encaje la proyección por meses completos A5. Permite comprobar los requisitos antes de calcular ganancias. El CLI mantiene la opción declarativa existente, rechaza valores negativos o no finitos y detecta argumentos contradictorios. regla_fija verifica frecuencia sin redondearla primero.
2. Pendiente prioritario. El SDK infiere meses de filas presentes. Una tabla sin meses inactivos puede exagerar frecuencia. Incorporar el inicio y fin obligatorios de cada campaña al flujo de medición y enlazar el conteo previo con una huella de señales. Esta tanda calcula el calendario aparte y verifica los conteos con pruebas.
3. Aclarar la alternativa de potencia. encaje.evaluar admite potencia declarada, pero verificar_medido exige 100 esperadas salvo excepción. Antes de flexibilizar esa guarda, pedir potencia recalculada con un efecto defendible y documentado. Aquí se exigieron 100.
4. Hacer visible config/necesidades.json en la guía generada de exploración y usar un calendario común en la matriz de estrategias. Separar operaciones, días activos y meses sin cobertura. Registrar órdenes faltantes antes de evaluar cualquier efecto de volatilidad.

## Reproducción desde el repo

```bash
python -m edgelab encaje --cuenta intradia_prop --conteo-desc 394 --periodo-a5 2020-01 2026-09 --bruto-sd 0.066
cd docs/research/payout_desc_20261227
export M1_DIR=/tmp/m1
python frecuencia6.py
python -c "from frecuencia6 import medir; medir()"
```

CONTEO6.csv y MARCAS6.csv.gz contienen el recuento previo. OPERACIONES6.csv.gz guarda eventos y controles y RESULTADOS6.csv las seis comparaciones. El pedido de datos está en docs/transferencias/PEDIDO_VOLATILIDAD_2026-12-28.md.
