# Franklin según la estructura de plazo de la volatilidad de QQQ: diferencia grande pero no distinguible de cero (resultado, 2026-12-21)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`FRANKLIN_QQQ_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.

**Veredicto: NO_PASA_DESC: con la estructura invertida Franklin rinde 0,219 R más por operación, pero p 0,285 y p contra el placebo de fechas 0,239; el criterio pedía ≤ 0,05 en los dos.**

Lectura en dos preguntas: ¿gana? Sólo en apariencia: neto 0,229 R con estructura invertida (n 164) y −0,017 R con la normal (n 260). ¿De dónde? No se puede atribuir a la estructura de plazo: rotar los regímenes dentro del año da diferencias iguales o mayores con p 0,239.

## DESC 2022–2025, en R por operación
| Estructura | Ops | Días | Bruto | Costo | Neto | Neto adverso |
|---|---|---|---|---|---|---|
| normal | 260 | 169 | 0,044 | 0,061 | −0,017 | −0,041 |
| invertida | 164 | 105 | 0,263 | 0,034 | 0,229 | 0,216 |

## Qué se aprendió
- El intervalo de 95 % de la diferencia va de −0,17 a 0,64 R: la muestra no alcanza para ver un efecto de este tamaño (el pre-registro estimaba un mínimo detectable de unas 0,37 desviaciones).
- Con la estructura normal el neto es levemente negativo: no hay motivo para operar más esos días, tampoco prueba suficiente para vetarlos.

## Límites
- Familia ya expuesta: es exploración, no confirmación.
- La cuarta entrada depende del precio de decisión de las 09:59, no de un llenado certificado.
- El código de la corrida quedó sin commitear en el worktree astra-incremental; su sha256 está en `diagnostico_desc.json`.

## Sin medir
- El mismo contraste en datos posteriores al forward de Franklin.

Frecuencia: 15,14 señales por mes entre los dos estados (soporte del pre-registro).
Diagnóstico de grilla: una comparación fija, sin grilla: cero perillas elegidas.
K68: excluye — sesión de empalme y siguiente afuera.
