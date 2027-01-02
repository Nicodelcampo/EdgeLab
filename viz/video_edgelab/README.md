# Video de presentación de EdgeLab (1:58)

Proyecto editable de la animación: guion, voz, música, efectos e imagen salen de este directorio. Los videos terminados no se versionan (115 MB y 15 MB): se regeneran acá, en `salida/`.

## Rehacer el video
Hace falta `ffmpeg`, `fluidsynth` con el banco `/usr/share/sounds/sf2/FluidR3_GM.sf2` (paquete `fluid-soundfont-gm`), Node con Playwright y Chromium, y un entorno de Python aparte (no el `.venv` del repo) con `requirements.txt`.

    PY=/ruta/al/entorno/bin/python ./hacer.sh todo      # o «sonido» / «render»

## Dónde se cambia cada cosa
| Quiero cambiar | Archivo |
|---|---|
| Lo que dice la voz y los subtítulos | `guion.py` (el diccionario `D` es la pronunciación rioplatense) |
| Qué toma de voz se usa | `seleccion.json` (tomas en `voz3/`) |
| Cuándo pasa cada cosa | `timeline.py`: una sola línea de tiempo para imagen, música y efectos |
| Dibujo | `escenas1.js` a `escenas4.js`; personaje y ayudas en `lib.js`; orden en `main.js` |
| Música / efectos / mezcla | `musica.py` / `efectos.py` / `mezcla.py` |

Para ver cuadros sueltos: `node hoja.js hoja.jpg "E.apenas+.5" "E.doce+.1"`.

## Cambiar una frase
1. Editar `guion.py` y borrar las tomas viejas de esa línea en `voz3/`.
2. En otro entorno, `pip install chatterbox-tts==0.1.7`, y `python bajar.py`.
3. `python tomas.py <resto> 0 4 <id>`: genera 4 tomas (`resto` = 0 o 1, paridad de la posición de la línea en `guion.py`).
4. `python elige.py` las puntúa (naturalidad, micro-cortes y texto oído). Elegir en `seleccion.json` y correr `hacer.sh todo`.

No acelerar la voz ni apilar compresores: eso fue lo que arruinó la primera versión («ventilador»). Medido: v1 ≈ 3,2 de naturalidad y ≈ 2 micro-cortes por segundo; v2 = 3,66 y 0,07; personas reales, 3,7 de mediana.

## De dónde salen las cifras (revisar antes de reutilizar el video)
- 538.668.476 pruebas y 997 campañas: registro de pruebas, diciembre de 2026.
- «Diez»: nivel PROBABLE de `docs/cartera/EDGES_PROBABLES.md` (11 filas; CM4 está contenida en CRIPTO_COMBO). Es un nivel operativo: **promovidas siguen siendo 0**.
- «12 de 16 meses»: Base 3P, HOLDOUT A5, `docs/research/holdout_a6_div_ort_20261213/RESULTADO.md` §2 (75 % de 16 meses). Es optimista: las tres patas se eligieron por haber andado bien en esos mismos datos sellados.
- 162 «NO REPETIR» y 72 guardas: `docs/research/FACTORES.jsonl` y el documento de guardas.

## Licencias
Tipografías Archivo y Martian Mono (OFL, en `fonts/`). Voz sintética hecha con Chatterbox (MIT); el timbre se diseñó con VoxCPM2 (Apache-2.0) y no copia a ninguna persona. Música y efectos originales; instrumentos de FluidR3 GM.
