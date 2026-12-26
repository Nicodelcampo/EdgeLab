# Contra ayer con volumen extremo, en índices que no la eligieron

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Escrito antes de medir.** Prueba principal: DAX, FTSE y Nikkei juntos (promedio por día). CAC y Hang Seng son apoyo, aparte.
Regla sin tocar: ayer |cierre − apertura| > 0,3 rangos medios de 20 días, volumen de ayer > 1,6 veces la media de sus 20 días anteriores, volatilidad propia en el 30 % más alto del último año. Hoy al revés, un minuto después de la apertura local hasta el cierre local.
Se sostiene si gana neto, le gana al mismo golpe sin volumen extremo y no depende de diez días.

---

## Resultado: no se confirma
En los tres índices principales gana poco y depende de unos días. Al sumar CAC y Hang Seng queda en cero.

| Grupo | Días | Neto por día | t | Antes / desde 2020 | Sin 10 mejores |
|---|---:|---:|---:|---:|---:|
| **DAX, FTSE y Nikkei** | 59 | **+0,072** | 0,8 | +0,145 / +0,002 | −0,137 |
| Mismo golpe, sin volumen extremo | 618 | −0,002 | −0,1 | +0,008 / −0,019 | −0,036 |
| DAX | 43 | −0,090 | −0,7 | +0,078 / −0,250 | −0,414 |
| FTSE | 32 | +0,170 | 1,2 | +0,389 / −0,001 | −0,245 |
| Nikkei | 14 | +0,221 | 0,8 | +0,575 / +0,080 | — |
| CAC y Hang Seng (apoyo) | 58 | −0,045 | −0,4 | −0,015 / −0,071 | −0,313 |
| Los cinco | 88 | +0,005 | 0,1 | −0,011 / +0,020 | −0,154 |

- **Desde 2020, donde en EE. UU. más pagaba (+0,388), afuera da cero.**
- A favor: 38 de 45 vecinas ganan en los tres principales. Pero ganan con 1,3 y 1,8 veces el volumen, pierden con 1,5, y con 2 veces quedan 22 días: no hay una escala ordenada.
- Traducir la regla a apertura y cierre de contado no la rompe: en los ETF de EE. UU. da +0,171 (t 2,8, sin costo) contra +0,008 sin volumen extremo. Son casi los mismos días que la eligieron, así que no suma evidencia.
- Límite: con 59 días el error es de ±0,09. No prueba que en EE. UU. sea falsa; prueba que no hay respaldo de afuera.
- Desde 2004 sólo con Yahoo, DAX, Nikkei, CAC y Hang Seng dan +0,062 (t 0,9) contra +0,041 sin volumen extremo, sin costo: casi no hay diferencia.

**Decisión:** queda en seguimiento, sin REP ni dinero. No buscar otro umbral.

**Datos.** Costos supuestos salvo Nikkei (canónico, 22 puntos). El reloj de HistData se controló contra Yahoo (`reloj.txt`). **El archivo del DAX de HistData trae el Euro Stoxx 50 entre el 15/6/2020 y el 1/12/2023** (457 días de DESC; difiere del Euro Stoxx 50 en 0,07 % de mediana): esos días se reemplazaron por Yahoo. Con los datos malos daba +0,081; la conclusión es la misma.

Se miraron 5 mercados, 45 vecinas y 9 cortes. Rehacer: `reloj.py <carpeta>` y `medir.py <carpeta>`.
