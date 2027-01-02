# Cómo se comparten las mejoras de los agentes

Estado: VIGENTE

En esta rama, `python -m edgelab contexto` muestra el estado de trabajo y las reservas usadas. El SDK y los comandos ejecutan la versión integrada. El [control de datos](SANIDAD_DATOS.md) está en el lector NT8 y la construcción de sesiones. El acceso directo a parquet lo elude.

## Arranque y cierre

Los archivos de inicio de Claude, Codex y Gemini llaman a `tools/enfoque.py` en clientes compatibles. También lo indican AGENTS.md, CLAUDE.md y GEMINI.md. En el CLI, inicio, contexto, buscar, donde, datos, exige y explorar contrastan las dos ramas de [relevo.json](../config/relevo.json) con GitHub. Se reutiliza el resultado hasta 15 minutos por copia de trabajo. No hay un servicio corriendo de fondo. Sin conexión se advierte que no pudo verificarse. El cierre fuerza una nueva comparación y verifica que el contexto refleje el último factor.

La última revisión **evaluada** se guarda separada del índice de documentos de `tools/evidencia.py`. Actualizar ese índice no da por incorporado el código. Cada cliente necesita usar esta rama o una que incorpore estos cambios. Los comandos no actualizan instalaciones ajenas.

## Cuando se mueve una rama

1. El agente que recibe el aviso ejecuta `python tools/relevo.py --detalle`. Esto muestra las rutas modificadas entre revisiones, sin cambiar la rama de trabajo. Si hay otra rama activa, registrarla en config/relevo.json tras revisar su primera versión.
2. Revisar diferencias de lectores, reservas, costos, SDK, automatizaciones y tests antes de medir. Usar la base común de Git al integrar. Preservar la paginación de Kaggle, cálculos de frecuencia A5, historial, controles y agregados locales. Si la revisión cambia un resultado, registrar qué se recalculó. No ejecutar código remoto sin revisión ni importar datos reservados.
3. En el mismo cambio guardar el SHA revisado y registrar excepciones. Si hay factores, ejecutar `python tools/relevo.py --factores SHA_REVISADO`. Admite sólo las revisiones registradas, conserva los IDs locales y frena ante versiones incompatibles. Los enlaces originales por ID quedan en [fuentes_factores.csv](evidencia/fuentes_factores.csv). Revisar el registro externo de aperturas antes de proponer validaciones.
4. Ejecutar las pruebas aplicables, anotar el avance con `python -m edgelab anotar`, regenerar con `python tools/cierre.py` y comprobar la evidencia. Publicar el conjunto integrado una vez verificado. El aviso por sí solo no fusiona ramas.

## Revisión del 1 de enero de 2027

Claude ef3f4791 y Antigravity 00a9e52f. Incorporados controles de reloj, sesiones y empalmes, inventario y contexto, señales y fichas, detección de reglas ya leídas, estimación de frecuencia, estrés de cuentas, costos FX, catálogo de Kaggle, ayuda de Colab, control de cierres DESC y pruebas. Se añadieron 141 factores publicados con sus referencias y se conservaron los 941 locales. Se registró como consumida la ventana de M2_WMR_DAILY_PREFIX según el libro externo y el historial de commits, sin abrir sus resultados de reserva.

Se mantiene la implementación local de índices, catálogo por contenido y grafo de integridad. No se trasladan los sellos de otra rama, su despliegue Debian ni los scripts que abren reservas. Los mandatos locales de los agentes siguen procediendo de config/instrucciones_agentes.md y config/enfoque.md.

En el cierre de la tanda 46 se detectó [59176383 de Antigravity](https://github.com/Nicodelcampo/EdgeLab/commit/59176383). Integrados los dos descartes DESC en el registro con fuentes. Ninguna de 67 variantes prop ortogonales ni de 30 binarias de 08 a 17 Londres sin WMR superó su control global. El segundo estudio usa EV al 80% y no cubre el fixing de Tokio. No hubo cambios de SDK. Se conservaron los scripts de Colab en la rama de origen.

En la tanda 49 se integró [d770408a de Antigravity](https://github.com/Nicodelcampo/EdgeLab/commit/d770408a): herramienta de indagación previa, pruebas, hechos de mercado con [fuentes fijadas](evidencia/hechos_remotos.md), doce entradas del registro y [mapa de familias](cartera/MAPA_FAMILIAS_Y_CUPOS_RIESGO_20270101.md). Se trasladaron las advertencias de lecturas previas de S2I y Scherman desde el contexto de la rama externa. Los resultados reservados no se abrieron ni se copiaron como archivos.

## Revisión del 2 de enero de 2027, tanda 60

Claude 0dcd1650. Se incorporó mediante relevo el resultado negativo de Kalshi en índices y petróleo con enlace a la evidencia original. Su lector y sus pruebas de Kalshi quedan en la rama de origen por ser independientes de este estudio cripto. Se conserva la advertencia de la auditoría de financiación de las tandas 53 y 54. Sin nuevas aperturas.
