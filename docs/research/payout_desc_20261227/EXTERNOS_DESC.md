# Cuándo conviene descartar una entrada de Nasdaq

Estado: EXPLORACION · Tandas 24–28 · Sólo DESC. No se abrió REP, HOLDOUT ni terminal.

**Decisión.** Mantener la señal de petróleo como filtro en estudio. Descartar por ahora la combinación de cuatro filtros y la incorporación del Nasdaq como segunda pata de ES. El contraste con transacciones del Russell tampoco respalda convertir el cruce de vacíos en una entrada.

## Señales externas sobre MNQ

Sobre las 60 velas cerradas de 09:30 a 10:29 NY, medir en cada mercado la suma del volumen por el cuerpo firmado dividido por el rango de cada minuto. Una vela de rango cero aporta cero. Operar un MNQ en la dirección de la presión estimada del S&P 500 a las 10:32. Salir a las 12:32 o al tocar el stop nominal de USD 240 incluido costo base. Se usan precios de NQ y fricción de MNQ.

Por separado, cada mercado puede cancelar la entrada si su rango horario relativo a la apertura excede su mediana de las 40 observaciones DESC anteriores y su presión contradice al S&P 500. Para petróleo se invierte la relación por la hipótesis de presión de costos. La mediana no equivale a las últimas 40 ruedas consecutivas. La cobertura varía por sensor. Los costos, entradas y salidas son simulados.

| Filtro | Entradas retenidas | Omitidas | Neto por omitida USD | Neto por retenida USD | Cambio total USD |
|---|---:|---:|---:|---:|---:|
| Bono estadounidense a 10 años (ZN) | 556 | 211 | +4,62 | +2,58 | −974 |
| Euro (6E) | 631 | 158 | +3,21 | +3,05 | −507 |
| Cobre (HG) | 637 | 146 | +1,50 | +3,48 | −219 |
| Petróleo (CL) | 579 | 211 | −21,51 | +11,99 | +4.540 |

En la muestra común de CL de 2020 a septiembre de 2026, la media inicial de 790 entradas era +3,04. El filtro dejó USD 15,95 brutos y 11,99 netos, frente a 2,40 del control de igual lado y mes. Con fricción adversa quedaron 10,99 y sin los cinco mejores días 5,71. La proyección por calendario es 12,59 operaciones mensuales y 176 en REP. El exceso sobre el control da p unilateral ajustada de 0,0465, mientras que el incremento de caja da 0,1868. Se corrigieron diez contrastes con Holm y cambios de signo por mes. Los estudios previos de petróleo influyeron en la hipótesis. No es una confirmación independiente.

**Fragilidad.** Antes de 2020 perdió USD 6,03 por entrada. Desde 2023 ganó 11,54, pero sólo 0,28 sin los cinco mejores días. En 2023 perdió. El umbral fijo del 1 % de la tanda anterior dio 14,71 desde 2020, diagnóstico posterior. Ninguna de las dos versiones llega al bruto orientativo de unos USD 34 que pide el modelo de cuenta para la familia energía como complemento, con desvío aproximado USD 171 y 12 días al mes.

## ¿Se pueden aprovechar pérdidas recurrentes?

Los cuatro contextos perdían en ambas mitades del período anterior a 2020. Vetar cualquiera de ellos en días con los cuatro datos dejó 291 operaciones, USD 11,61 por entrada y USD 904 adicionales frente a la base, con p ajustada de 1 para el incremento. Tres de los cuatro contextos cambiaron de signo. Descartar por rango alto sin dirección dejó 94 entradas y perdió 4,16 por operación. La evidencia favorece estudiar el mecanismo específico del petróleo antes de combinar más vetos.

## ¿Agrega algo a ES?

Coinciden 490 de las 579 operaciones con la estrategia de ES de la tanda 23, 407 en igual dirección. Correlación diaria 0,64 incluyendo días sin posiciones y 0,74 en los días comunes. En las 89 entradas exclusivas del Nasdaq se perdieron USD 5,49 de media. Con prioridad para ES, el conjunto deja USD 8,37 por entrada frente a 10,56 de ES sola.

Simulación Lucid Flex 50K al 40 % de consistencia según el motor del repo. Una posición por rueda y un micro, USD 500 de presupuesto, dos semillas de 4.000 caminos en bloques de cinco sesiones. Conservando el 50 % de la media neta positiva de cada pata, MNQ con filtro logró un retiro en 0,11 % de los caminos a 90 ruedas y 8,26 % a 252. Caja media de −98 y −70 USD respectivamente. A 252 ruedas ES sola dio −92 y ES con MNQ en días libres −98. Con la conservación histórica de energía del 20,45 %, MNQ filtrado dio −108 a 252. Son escenarios de simulación y no probabilidades futuras.

## Vacíos de volumen y presión del índice vecino

Primer ingreso por sesión, instrumento y tipo de zona al perfil de las primeras dos horas. Se compara una zona con volumen relativo entre cero y 0,5 con una entre 0,75 y 1,25. La presión de los 15 minutos cerrados hasta el ingreso proviene del otro índice de cada par ES/NQ o YM/RTY. Se mide si el primer cierre que abandona la zona en diez minutos continúa en dirección de entrada. Cada día pesa igual dentro de cada grupo.

En 4.288 eventos de 758 ruedas desde 2020, el cruce del vacío fue 40,1 % con apoyo y 38,2 % sin él. La mejora relativa al cambio en zonas normales fue de 3,66 puntos porcentuales, con intervalo bootstrap mensual del 95 % de −3,57 a +11,17. Con volumen al precio típico, la diferencia relativa se invierte a −2,19 puntos.

El Dow pareció la excepción. Cuando el Russell acompañaba, cruzó el 46,2 % frente al 34,3 %. La diferencia de 11,87 puntos cae a 2,82 con precio típico. Sobre 119 eventos de 76 sesiones con datos alineados, la dirección de presión M1 y el volumen firmado de transacciones de RTY coincidieron sólo el 56,3 %. De los 49 eventos de vacío con volumen firmado, cruzaron 14 de 30 con apoyo y 10 de 19 sin él. La muestra es pequeña y compartida. No se verificó el perfil por precio con ticks, sólo el sensor de dirección.

## Reproducción y límites

Planes IDEAS_24, IDEAS_27 e IDEAS_28. Con M1_DIR en el histórico M1 y FLUJO_DIR en los agregados de flujo, ejecutar sensores24.py, vacios26.py, aporte27.py y flujo28.py en esta carpeta. Se reutilizan PANEL17, OPS23, PERFIL8 y el catálogo de contratos aprobados. PERFIL26.parquet es intermedio regenerable. Las operaciones y eventos quedan en OPS24, VISITAS26 y FLUJO28. Los registros de CL son intrasesión del continuo sin identificación del contrato individual. Al no disponer de datos completos de ejecución, no asignar dinero real.

La siguiente comparación útil es medir si CL aporta información a señales que ya existen en otros horarios y que no coinciden con ES, antes de entrenar más filtros. Para vacíos, priorizar el flujo firmado y volumen negociado por precio en la misma ventana.
