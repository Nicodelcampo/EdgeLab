# ¿El VIX a favor sigue separando a N y T entre 2020 y 2022? (2026-12-29)

Estado: PLAN, escrito y subido antes de medir. Sólo DESC.

**De dónde sale:** desde octubre de 2022, N gana si el VIX va a favor desde las 09:30 y pierde si va en contra; T va para el mismo lado ([estudio](../vix_minuto_20261228/EXPLORACION.md)). Faltaban años que no hubieran elegido la regla.
**Dato nuevo:** no hay VIX por minuto antes de octubre de 2022. Se usa el fondo VIXY (futuros cortos del VIX) cada 5 minutos, de Twelve Data, del 10 de febrero de 2020 al 5 de octubre de 2022. Queda fuera del repo.
**Control del reemplazo, antes de mirar resultados:** el signo de VIXY entre apertura y cierre tiene que coincidir con el del VIX diario de CBOE en 80 % de los días o más. Si no, no se mide.

**La regla, sin tocar:** VIX a favor = VIXY se movió en contra del lado de la operación entre las 09:30 y la última vela cerrada antes de entrar. Entradas desde las 09:36.
**Dos pruebas:** N y T. Diferencia de neto entre a favor y en contra; p de una cola repartiendo la etiqueta al azar dentro del año.
**Pasa** si p ≤ 0,025 (dos pruebas) y además p ≤ 0,05 repartiendo dentro del mismo tercio de precio a favor. ORB_NQ se informa sin decidir.
**Potencia si la diferencia es la de antes:** N 81 % (35 % si es la mitad), T 43 %. Un «no» en T no lo descarta.
