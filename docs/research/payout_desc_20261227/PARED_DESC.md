# Volumen, pared y regreso al POC
Estado: EXPLORACION. Sólo DESC. Plan inicial 759a0b49 y diagnósticos posteriores en IDEAS_9.md.

**La señal más interesante aparece cuando el precio entra en una zona de volumen bajo y tiene una zona densa inmediatamente delante, camino al nivel más negociado de una mañana direccional.** En el período reciente el avance se concentra en reentradas. Aún depende de la reconstrucción del perfil y de pocos días. No se abrió validación ni se estimó rentabilidad.

## El recorrido de la investigación

1. En la tanda 8 la pista era volver hacia el POC sin aceleración del volumen. Al comparar con tres fechas diferentes y dar igual peso a cada día, la diferencia de cruce de vacío frente a zona normal pasó a −0,2 puntos. Se perdió la señal general.
2. Al separar por la densidad de la zona inmediatamente siguiente, el cambio fue de +0,5 puntos sin pared y +11,6 puntos con pared. En este último caso cruzó el 40,0 % frente al 28,4 % del control. El rechazo fue todavía más frecuente, 55,0 %. Los resultados corresponden a 322 eventos en 118 fechas.
3. A diez minutos el avance medio fue +0,200 anchos en el vacío con pared frente a −0,153 en el control con pared. La diferencia de +0,353 tuvo un intervalo mensual aproximado de +0,056 a +0,650. Las dos mitades de fechas alternas dieron +0,300 y +0,410. Son controles internos de una muestra ya explorada.
4. Al comparar dentro de vacíos, en todos los contextos, una pared frontal se asoció con +0,303 anchos adicionales a diez minutos frente a no tenerla. Una pared detrás dio −0,088. La diferencia de pared frontal bajó a +0,139 usando sólo la primera observación emparejada por fecha y mercado.

## Qué puede explicar el efecto

**Tiempo en el nivel.** En los 322 eventos destacados el tiempo relativo de la mañana fue 0,27 menor que en los controles. Al limitar la diferencia de tiempo a 0,10 por par quedan 58 eventos de 26 fechas, +14,2 puntos de paso y +0,642 anchos adicionales, con intervalo de −0,229 a +1,513. Al exigir igual distancia al POC en la comparación inicial, quedan 92 eventos, +5,4 puntos y +0,063 anchos. El desequilibrio de las muestras importa.

**Reconstrucción.** Repartir todo el volumen de la vela en el precio típico, conservando la dirección hacia el POC original, deja +4,6 puntos de paso y −0,044 anchos adicionales. Reemplazar volumen por tiempo para definir vacío y pared deja +3,5 puntos y +0,023 anchos. Una conclusión firme requiere el perfil por precio de transacciones reales. Una pared histórica indica negociación pasada, no órdenes pendientes.

**Agresión.** Hay 13.089 entradas con saldo firmado de tres minutos y volumen y cierres coincidentes en YM, RTY y GC. Tras los controles, en vacíos quedan 114 entradas alineadas de 30 fechas. Frente a agresión contraria, el avance adicional fue +0,138 anchos, intervalo −0,543 a +0,818. En zonas normales fue +0,152. No hay evidencia de que la agresión favorezca especialmente al vacío. No se extrapola a NQ ni ES.

## Qué pasa si se cambia únicamente el volumen de la mañana

Diagnóstico elegido después de ver la pista. Se conservaron los precios, las horas y la aceleración de volumen al entrar. Se desplazaron circularmente los vectores de 120 minutos de volumen entre fechas del mismo mercado y año. En cada repetición se volvieron a calcular el POC, los vacíos y las paredes. Se compararon todos los eventos de cada contexto, sin emparejar. El resultado es avance medio por fecha a diez minutos en anchos de zona.

| Regreso hacia el POC con pared | Real | Media de 499 sustituciones | Percentiles 2,5 y 97,5 |
|---|---:|---:|---:|
| Sin aceleración | +0,184 | −0,108 | −0,232 a +0,014 |
| Con aceleración | +0,326 | +0,027 | −0,137 a +0,188 |

Ninguna sustitución alcanzó el avance real. Evaluación exploratoria seleccionada tras múltiples cortes. Reasignar volumen cambia las fechas que califican y rompe la relación con volatilidad, noticias y actividad específicas de ese día. No equivale a demostrar causalidad ni a una prueba fuera de muestra.

## Primera entrada y repeticiones

Al juntar ambos estados y usar todos los eventos hubo 754 entradas en 155 fechas. La primera por fecha y mercado dio +0,086 anchos. Para evitar contar diez veces un movimiento, se exigió luego que transcurrieran diez minutos completos antes de aceptar otra entrada en el mismo mercado. Son nuevos eventos de la configuración, no necesariamente en la misma zona.

| Muestra sin solapar | Entradas | Fechas | Avance medio por fecha | Sin cinco mejores fechas |
|---|---:|---:|---:|---:|
| Primera, toda la muestra | 167 | 155 | +0,086 | −0,033 |
| Reentradas, toda la muestra | 334 | 121 | +0,312 | +0,155 |
| Primera, desde 2020 | 72 | 67 | −0,133 | −0,332 |
| Reentradas, desde 2020 | 136 | 47 | +0,396 | +0,027 |
| Ambas, desde 2020 | 208 | 67 | +0,162 | −0,013 |

Los días que vuelven a dar señales pueden tener condiciones distintas. No se puede anticipar en la primera entrada que habrá una segunda. El primer evento por mercado desde 2020 proyecta 1,57 oportunidades por mes y 21,9 en REP. Aun juntando todos los eventos separados, 208 sobre 46 meses dan 4,52 por mes y 63,3 proyectadas en REP. Las reentradas solas dan 2,96 por mes. No se demostró potencia alternativa. No corresponde lanzar una estrategia independiente con estos conteos.

## Método y límites

Se parte de PERFIL8, seis futuros e intervalos de 1/16 del rango de 09:30 a 11:29 NY. Se reparte uniformemente el volumen de cada vela por ticks de mínimo a máximo. Vacío por debajo de la mitad de la media, normal entre 0,5 y menos de 1,5, pared desde 1,5. POC es la zona de volumen máximo. Mañana direccional si el desplazamiento alcanza la mitad del rango. Aceleración si el volumen medio de los últimos tres minutos supera al de los quince anteriores. Se excluye la entrada al POC mismo.

Paso significa que el primer cierre fuera de la zona durante diez minutos sale por el extremo opuesto al de entrada. El avance es el cambio desde el cierre de entrada, firmado según la dirección y dividido por el ancho. No incluye comisiones, spread ni retraso. Los cierres M1 no capturan pasos completos intrabarra.

Cada evento elegible toma tres vecinos de fechas distintas entre los 40 más próximos del mismo mercado, lado, época, contexto y mitad de fechas. Distancia euclídea máxima 2 con escalas 0,10 de profundidad, 0,45 de logaritmo de uno más rango relativo, 90 minutos, cinco zonas, 0,40 de tiempo relativo y 0,75 de avance previo. Los controles se pueden reutilizar. Se promedian las diferencias primero por fecha y se agrupan por mes de la entrada. Los intervalos son descriptivos y no corrigen por controles repetidos, múltiples búsquedas o selección de hipótesis. La segunda mitad de fechas también era conocida en la tanda anterior. REP, HOLDOUT y terminal siguen reservados.

## Próximo contraste

Reconstruir con ticks individuales las mismas 16 zonas sin tocar los parámetros, comprobar falsos vacíos y distinguir entre volver al mismo nivel y entrar en otro corredor. Antes de medir dinero, contrastar las reentradas contra eventos normales de igual número de visita y estado de la primera salida. Mantener todos los días sin señal en el conteo.

## Reproducción

Desde la carpeta de investigación con PERFIL8.parquet, datos M1 y agregados de 60 segundos disponibles. Los archivos locales de eventos se regeneran y no se publican en GitHub.

```bash
export M1_DIR=/tmp/m1 FLUJO_DIR=/tmp/out/out
python perfil8.py
python pared9.py
python comparar9.py
python seguir9.py
python sustitucion9.py
python alcance9.py
python -m pytest -q test*.py
```

CONTRASTES9.csv contiene las comparaciones iniciales, CONTROL9.csv las sensibilidades, SUSTITUCION9.csv los sorteos, ALCANCE9.csv la concentración por fecha y SEPARADOS9.csv los eventos sin solapamiento.
