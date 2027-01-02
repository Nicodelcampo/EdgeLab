# Vacíos de volumen en el perfil armado con velas de un minuto (escrito antes de medir)

Pedido de Nico, 2026-12-28: seguir lo que dejó Codex en `codex/payout-desc-90` (tandas 8, 9 y 10). Sólo DESC. REP, HOLDOUT y último holdout no se leen.

**Lo que ya se sabe.** El vacío solo no acelera el precio. La pista de Codex: vacío con zona densa justo adelante, camino al precio más negociado (POC), y mejor en el segundo intento si el primero llegó a la mitad. Quedaron 13 casos recientes, sin costos ni ejecución.

**Por qué puede existir.** Donde se negoció poco nadie tiene posición ni órdenes que defender; donde se negoció mucho hay quien quiere salir en su precio. Si es eso, tiene que verse también con otros perfiles y en otros mercados. Si sólo aparece en el perfil de 9:30 a 11:29, es casualidad.

## Qué se mide
- **Mercados:** 15 futuros (índices, metales, energía, bonos y divisas).
- **Cinco perfiles, 16 zonas iguales:** mañana de 9:30 a 11:29 (el de Codex, usado hasta 15:44); noche de 18:00 a 9:29, usado de 9:30 a 15:44; ayer de 9:30 a 15:59, usado hoy desde las 18:00; últimos 120 minutos, rehecho cada hora; últimos 240, rehecho cada dos horas.
- **Señal:** cierre de un minuto dentro de una zona, viniendo de la vecina. En la misma zona y sentido se espera al menos 10 minutos. Entrada en la apertura siguiente. Vacío: menos de 0,5 del promedio. Denso: 1,5 o más. Son los umbrales de Codex y no se mueven.

| Regla | Condición |
|---|---|
| PARED | vacío, zona siguiente densa, hacia el POC, tramo del perfil direccional |
| PARED_SIEMPRE | igual, sin exigir tramo direccional |
| SIN_PARED | vacío hacia el POC, zona siguiente no densa |
| ESCAPE | vacío alejándose del POC, con la zona de atrás densa |
| SEGUNDO | vacío hacia el POC, segundo intento o posterior, el primero cruzó o llegó a la mitad |
| SEGUNDO_CORTO | igual, pero el primero no llegó a la mitad (contraste) |

- **Cinco salidas:** a 10, 30, 60 y 120 minutos, y con niveles: objetivo en el centro del POC (o a tres zonas si se aleja), stop al salir por el otro lado de la zona de atrás, máximo 120 minutos.
- Son 6 × 5 × 5 = **150 variantes**, todas contadas. Si alguna pierde de forma clara, su contraria se informa como mirada y no como hallazgo.

## Contra qué
1. **Tiempo:** el mismo perfil con una unidad por vela en vez de volumen.
2. **Volumen de otro día:** los mismos precios con el volumen minuto a minuto de la sesión anterior.
3. **Zona normal:** la misma regla cuando la zona tiene entre 0,5 y 1,5 del promedio.

## Qué hace falta para que sea pista
Bruto mayor que el costo; gana a los tres controles; positiva en años pares, en impares y desde 2020; en más de la mitad de los mercados; y supera lo que da el azar al mirar 150 (se cambia el signo de días enteros al azar y se guarda el mejor). Con 4 operaciones por mes o más en total. Si nada cumple, la línea se cierra.

**Primero** se repite la medida de Codex (seis mercados, mañana, 10 minutos) para comprobar que el código ve lo mismo.

## Segunda tanda: la misma idea en grande (escrita después de ver la primera y antes de medir ésta)
La primera dio 150 de 150 variantes en pérdida: una zona mide 0,02 a 0,04 del rango diario, lo mismo que cuesta operar. El efecto, medido en zonas, existe en el perfil de la mañana (+0,27). Si se mantiene en proporción, con zonas de 0,15 a 0,30 del rango diario pagaría el costo. Además, cuanto más ancha la zona, menos importa cómo se reparte el volumen de cada vela.

- **Dos perfiles:** las 5 y las 20 sesiones previas completas. Mismas seis reglas, umbrales, controles y vara.
- **Cambios por la escala, fijados ahora:** 60 minutos de espera en la misma zona y sentido, y el primer intento se juzga a 60 minutos. Salidas a 30, 120 y 240 minutos, al cierre de las 15:55, y con niveles hasta el cierre.
- Son 6 × 2 × 5 = **60 variantes más, 210 en total**. Si ninguna cumple, la línea se cierra: no se prueban otros anchos ni umbrales.
