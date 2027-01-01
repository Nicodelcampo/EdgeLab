# Pedido de datos: VIX minuto a minuto, de la nube al agente local (2026-12-27)

Estado: RESPONDIDO (VIX de Dukascopy desde octubre de 2022) y medido en `docs/research/vix_minuto_20261228/`. Antes de esa fecha no hay fuente gratuita: se cubrió con VIXY cada 5 minutos en `docs/research/vix_2020_2022_20261229/` y ya no hace falta.
Rama: `claude/vibrant-clarke-s9z6e2`.

**Para qué:** ver si el miedo confirma o desmiente el movimiento del índice dentro del día. En la nube sólo hay un dato de VIX por día, y Dukascopy no responde desde ahí.

## Reglas
1. **Los datos van a un dataset privado de Kaggle, nunca al repo**, que es público. Al repo sube sólo la respuesta.
2. **Nada desde el 2026-10-01.** Cortar el archivo ahí antes de subirlo.
3. No comprar datos. Si algo cuesta plata, anotarlo y preguntarle a Nico.
4. No mirar resultados de estrategias con estos datos. No borrar ni reemplazar archivos.

## 1. Primero, lo que ya puede estar en la PC
Buscar `VX`, `VXM`, `^VIX`, `VIX` y `VOLIDX` en `E:\EdgeLab\data`, `E:\DatosNT8`, la base de NinjaTrader y MetaTrader (sólo lectura). Anotar primera fecha, última fecha y si es futuro, índice o CFD.

## 2. Bajar, en este orden, hasta que uno sirva
| Orden | Fuente | Qué | Cómo |
|---|---|---|---|
| 1 | NinjaTrader | futuro del VIX (`VX` o `VXM`), un minuto, todos los vencimientos que deje | Historical Data, contrato por contrato |
| 2 | Dukascopy (JForex) | CFD de volatilidad: `VOL.IDX/USD`, un minuto, lado comprador y vendedor | Historical Data Manager, desde la primera fecha que ofrezca |
| 3 | NinjaTrader o Dukascopy | fondos de VIX (`VXX`, `UVXY`), un minuto, en horario de acciones | igual que arriba |

Si Dukascopy no tiene ese símbolo con ese nombre, anotar cuál aparece al buscar «VOL» o «VIX». **No armar un VIX a partir de otra cosa.**

## 3. Formato
- Un archivo por instrumento o vencimiento: `VX_AAAAMM_M1.parquet`, `VOLIDX_M1.parquet`.
- Columnas: `ts` (UTC, comienzo del minuto), `open`, `high`, `low`, `close`, `volume`. En Dukascopy, además `ask_close`.
- Sin unir vencimientos ni ajustar precios. No rellenar minutos vacíos.
- Decir en la respuesta si la hora original venía en UTC, en Chicago o en Nueva York, y cómo se convirtió. Control: el volumen o el movimiento tiene que saltar a las 09:30 de Nueva York, en verano y en invierno.

Subir como `nicolasbuttaro/edgelab-vix-m1-20261227`, **privado**, con un `MANIFIESTO.json` (archivo, filas, primera y última fecha, sha256).

## Alcanza con
Desde 2018. Si se puede desde 2012, mejor. Menos de dos años no sirve: avisar antes de seguir.

## Respuesta
Crear `docs/transferencias/RESPUESTA_DATOS_2026-12-27_vix_minuto.md` en la rama que use el agente local y pasarle el nombre de la rama a Nico. Que diga qué se encontró, de dónde salió, las fechas y qué no se pudo.
