# Remedir las pistas de sesión y swing con el rango medio corregido
Estado: EXPLORACION, sólo días DESC.

Escrito antes de medir (2026-12-25). No se busca nada nuevo: se vuelve a medir cada regla publicada, igual, con el código viejo (`7445aed13`) y con el corregido.

## Qué se corrige
La media de 20 sesiones (rango o varianza) empieza de nuevo donde la sesión previa no es contigua: `edgelab.sdk.senales.media_previa`, mínimo 10 sesiones. En las copias propias de cada carpeta se reemplaza la misma línea acá, sin tocar el original.

## Lista cerrada (la regla principal de cada pista)
| Pista | Regla que se remide |
|---|---|
| IBS retroceso | IBS < 0,10, límite 0,25 U bajo la apertura, «atraviesa», 15:55. U es un desvío de 120 sesiones: los tramos duran entre 18 y 129, así que se mide con mínimo 10 (principal) y con el mínimo original de 60 |
| S2I IBS + pre-FOMC | canasta fija y con límite, parte DESC con calendario corregido |
| Prima Nasdaq | 18:05 a 16:35, sin stop y con stop 1,5; vecina con VXN |
| Skew 25 y PCR 30 de SPY | 18:30 a 16:35, stop 1,5 |
| Minutas y testimonio de la Fed | 09:30 a 13:55 stop 1,0 y 18:30 a 16:35 stop 1,5 |
| ID08 e ID10 | ID08 a 4 días; ID10 sólo si hay VVIX, VIX3M y VIX6M locales |
| IBS Japón | la publicada |
| Temporada Europa en horas de EE. UU. | DAX lun-mar-vie; DAX+CAC mar-vie; DAX+RTY lun-mar |
| Noche tras la Fed | 18:30 a 08:20, stop 1 |
| Oro sigue la madrugada | umbral 0,30, stop 0,75, salida 16:30 |
| IBS con día violento | IBS < 0,3 con VIX ≥ 1,1 veces su media de 10; con y sin rango amplio |
| Poscierre | 18:30 a 09:25 |
| Gap del domingo | no está vivo: se anota y no se mide |
| IBS_US2, TEMPORADA_INTL4, CRIPTO_COMBO | sólo leer su código |

## Cómo se clasifica (fijado antes)
Se compara viejo contra corregido, los dos medidos acá con los mismos datos.
- **Aguanta:** neto por operación corregido ≥ 80 % del viejo, positivo en años pares e impares y t ≥ 1,5.
- **Se cae:** neto corregido ≤ 0, o menos de la mitad del viejo, o t < 1.
- **Se achica:** todo lo demás.
«Aguanta» quiere decir que la corrección no la cambia; no que la ventaja esté probada.

## Qué se informa
Operaciones, bruto, neto, t por día, Sharpe mensual, años pares e impares, desde 2019, sin los 10 mejores días, placebo de calendario, la mitad del neto, y neto a precio y costo de hoy con y sin 2025-26. Entrada nocturna: además con el spread medido a esa hora donde lo hay.

## Datos
Los percentiles de 250 sí cruzan tramos. Las series diarias de opciones se filtran a días DESC al cargarlas, así que el percentil se arma sólo con esos días: el número publicado puede no salir exacto.
