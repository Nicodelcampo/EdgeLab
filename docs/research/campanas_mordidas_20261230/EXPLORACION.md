# Campanas muy buenas con una mordida: reconocerlas y ver si sirven (2026-12-30)

Estado: el reconocedor FUNCIONA y queda en `edgelab/sdk/campanas.py`; la mordida como señal, CERRADA. Sólo DESC, diez mercados, ticks. Aprendió con julio, agosto y noviembre de 2025 y se probó en cuatro meses de 2026.
Frecuencia: 844 mordidas en 83 días y diez mercados, cerca de una por mercado y día; no hay regla para operar.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** No: ir hacia la mordida da −0,071 anchos de campana por operación (t −3,0) y entrar cuando el precio la toca, −0,103 (t −7,2). **Pregunta 2, ¿de dónde sale?** De ningún lado: el precio vuelve a la mordida lo mismo que al punto espejo, y lo mismo que en una campana sin mordida.

Se miraron 3 preguntas por 4 ventanas (60, 120, 240 y 480 minutos), más índices y resto. Al reconocedor se le probaron unas 30 formas, sólo con los meses de aprendizaje.

## Cómo reconoce
Tapa un pedazo de la campana y calcula cuánto volumen debería haber ahí según el resto. Si hay mucho menos, hay mordida. Aprende de las campanas buenas, que son el **1 % mejor** de 140.707.

| Le sacamos 60 % del volumen a un pedazo de una campana sana que no vio | La encuentra | Falsas alarmas |
|---|---|---|
| **Fórmula aprendida** | **83 %** | 1,7 % |
| Línea recta entre los bordes | 67 % | 1,2 % |
| Red neuronal | 50 % | 0,6 % |
| Campana perfecta de libro | 20 % | 0,9 % |

Pasa la vara de encontrar 70 % y les gana a los otros tres; las falsas alarmas quedaron algo arriba del 1 % buscado. La red pierde porque hay sólo 1.407 campanas buenas para aprender. Con 80 % sacado encuentra todas; con 40 %, 10 %.

El primer examen no pasó (2 %): «buena» era el 10 % mejor y esas ya venían con huecos. La versión final exige además que falte la mitad del volumen, porque sin eso marcaba ruido en campanas comunes. Es más estricta: 0,7 % de falsas alarmas, 65 % de las de 80 % y 10 % de las de 60 %.

## ¿Sirve?
| | Con mordida | Comparación |
|---|---|---|
| El precio llega a la mordida en 60 min | 49 % | 49 % llega al punto espejo |
| Llega en 240 min | 69 % | 67 % al espejo; 76 % en campanas sin mordida |
| La cruza entera al tocarla | 38 % | 34 % sin mordida (t −0,1 por día) |

Nada llega a la vara de t 2,5 contra los dos controles. Dos errores propios corregidos en el camino: el cruce contaba el mínimo del mismo minuto del toque, que puede ser anterior; y el control tenía campanas de hasta la mitad de tamaño, lo que hacía parecer que la mordida frenaba el precio (t 3,1). Con tamaños parecidos queda en 0,9. En índices solos queda t 2,5, sin el mismo signo en el resto.

Junto con `vacios_volumen_20261228` y `lux_campanas_20261226`, es la tercera vez que un hueco del perfil no dice adónde va el precio.

Sigue: que Nico vea los dibujos y diga si ésa es la mordida que ve. Si opera otra cosa (dónde entra, dónde sale), eso se escribe y se mide.
