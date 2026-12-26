# Pedido de datos: de la nube al agente local (2026-12-26)

Estado: PEDIDO ABIERTO.
Rama: `claude/vibrant-clarke-s9z6e2`.

**Para qué:** buscar ideas intradía con información que hoy falta en la nube: quién compra y quién vende de forma agresiva, minuto a minuto. En la nube sólo están ES y NQ, desde julio y agosto de 2025. Son unos 110 días que se pueden usar para explorar.

## Reglas
1. **Los datos van a un dataset privado de Kaggle, nunca al repo**, que es público. Al repo sube sólo la respuesta, con nombres, fechas y sumas.
2. **Nada desde el 2026-10-01.** El script saltea sin abrir los bloques que tocan esa fecha.
3. No comprar datos ni lanzar descargas grandes. Si algo cuesta plata o tarda mucho, anotarlo y preguntarle a Nico.
4. No mirar resultados de estrategias con estos datos. Sólo prepararlos.
5. No borrar ni reemplazar archivos existentes. Si falta espacio, avisar.

## 1. Inventario (primero, y responder aunque no se siga)
- Qué ticks hay por mercado: contrato, primera y última fecha, y si traen compra o venta agresiva.
- **¿Hay algo anterior a julio de 2025?** Es lo más valioso del pedido: buscar en `E:\EdgeLab\data`, `E:\EdgeLab-mym\data`, `E:\DatosNT8` y la base de NinjaTrader.
- ¿El proveedor de NinjaTrader deja bajar ticks viejos? Probar con **un solo contrato y una semana** (por ejemplo, ES de marzo de 2024) y anotar si vino con compra y venta.

## 2. Flujo por minuto (prioridad 1)
Correrlo desde la raíz del repo, con esta rama:

```
python -m tools.flujo_por_minuto <carpeta de salida> <ticks1.parquet> <ticks2.parquet> ...
```

- **Mercados, en este orden:** YM, RTY, GC, 6E, 6J, 6B, ZB; después CL, SI, ZN y cualquier otro que tenga ticks. ES y NQ sólo si hay fechas anteriores a julio de 2025.
- Un archivo por contrato. Si un contrato está en dos carpetas, usar la más completa; el script frena si se repite.
- No hacen falta los micros (MES, MNQ, MYM) si está el contrato grande.
- Si el script se queja por una columna o por el orden, **no forzarlo**: copiar el mensaje en la respuesta.

Subir la carpeta entera, con `MANIFIESTO.json`, como `nicolasbuttaro/edgelab-flujo-60s-20261226`, **privado**.

## 3. Yen de un minuto (prioridad 2)
`6J_M1_nonadj_utc.parquet`, con el mismo proceso y formato que `edgelab-nt8-m1-v2-20261222`, en el mismo dataset. Falta en la nube.

## 4. Opciones dentro del día (sólo contestar)
¿Hay algún archivo con opciones de SPX, SPY o QQQ a lo largo del día, y no una sola foto por día? Si lo hay: ruta, fechas y columnas. No subirlo todavía.

## Qué NO hace falta
- **COT:** la nube lo puede bajar directo de la CFTC. Además, dentro del día ya se midió y no paga (`F-COT-CLASES-SESION-NO`).
- Ticks crudos, libro de órdenes (L2) y las series M1 que ya están en Kaggle.

## Respuesta
Crear `docs/transferencias/RESPUESTA_DATOS_2026-12-26_local_a_nube.md` en la rama que use el agente local, y avisarle a Nico el nombre de la rama. Que diga:
- la tabla del inventario;
- el nombre del dataset de Kaggle y el contenido de `MANIFIESTO.json`;
- qué no se pudo hacer y por qué.
