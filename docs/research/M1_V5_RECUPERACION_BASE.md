# M1 V5: línea base de recuperación del buscador en el banco DR

Estado: VIVO (2026-12-18). Mundos sintéticos solamente: A4 con aleatorización de dominio sobre el calendario DESC real de ES 2019–2025. El signo por minuto borra cualquier ventaja real, así que el mundo sin plantar es nulo. No se usaron REP, HOLDOUT ni resultados reales.
Frecuencia: diaria (958 sesiones por mundo; búsqueda en la primera mitad, réplica en la segunda).
Lectura en dos preguntas: Pregunta 1 (¿el buscador actual encuentra ventajas plantadas?): casi nunca; recupera 7 de 100 en el escenario fuerte. Pregunta 2 (¿se equivoca en mundos nulos?): casi nunca; 1 nominación y 0 confirmaciones en 100.

## Diseño

- `edgelab/discovery/recuperacion_dr.py`. Cada mundo es `banco_dr.mundo`: 1/3 calmos y 2/3 amplios.
- Se planta la presión de inventario de `banco_m1`: la noche hasta las 08:45 define un choque y el día lo devuelve, con inicio aleatorio y decaimiento.
- Buscador sin cambios: las 10 reglas de `banco_m1.reglas()`, `panel` con costo ES, `elegir` (máximo z con nulo de signos y p ≤ 0,05) y réplica de la misma regla en la otra mitad.
- Semilla 20261218; 100 mundos por escenario.
- Comprobación previa: con intensidad 0,55, NDR u0,3 rinde +0,20 R por operación (172 operaciones en el mundo); sin plantar, +0,04.

## Resultado (`runs/kreg4local/recuperacion_dr.json`, ignorado por git; regenerar con `python -m edgelab.discovery.recuperacion_dr <datos> <salida> 100 20261218`)

| Escenario | Nomina | Confirma | Recupera el mecanismo |
|---|---|---|---|
| nulo | 1 | 0 | – |
| débil (0,16) | 0 | 0 | 0 |
| medio (0,30) | 7 | 1 | 1 |
| fuerte (0,55) | 17 | 7 | 7 |

- Por tipo de mundo, en el escenario fuerte: calmo 3/34, amplio 4/66.
- Operaciones de la familia correcta en la búsqueda: mediana de 110 en mundos calmos y de 91 en amplios.
- Todas las nominaciones en mundos plantados apuntan a la regla correcta (NDR u0,3).

## Lectura

El buscador es muy conservador. No inventa, pero pierde más del 80 % de las ventajas fuertes con unas 90 a 110 operaciones por mitad. Ésta es la vara a mejorar, y cada variante se compara en los mismos mundos (emparejada) contra estos números, sin subir la tasa de falsos del nulo.

Candidatos a probar, en orden:
1. Normalizar por volatilidad previa (las unidades R ya lo hacen en parte).
2. Usar todo el período con validación por bloques en vez de mitad y mitad.
3. Agrupar ES y NQ (efecto jerárquico).
4. Hacer el nulo familiar menos estricto, con BH ponderado.
