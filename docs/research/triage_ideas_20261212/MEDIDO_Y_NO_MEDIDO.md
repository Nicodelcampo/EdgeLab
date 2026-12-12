# Triage de ideas — medido y no medido (2026-12-12)

Estado: VIGENTE — registro vivo de qué técnica de triage está medida en EdgeLab y cuál no.

## MEDIDO
- Puntaje de 11 señales textuales con pesos unitarios (FACTORES, 185 ideas): AUC 0,636, no le gana al tipo económico/regla (0,638);
  fuera de tiempo 0,54. NO_PREDICE. `RESULTADO.md`.
- Señal «mecanismo económico» sola: 0,67 vs 0,32 de seguir viva (30 ideas). Ya es el prior del asignador (TASA_TIPO).
- Antecedente positivo (la idea anterior más parecida siguió viva): 10 de 11 siguieron. Pocas ideas: no se usa como regla.
- Filtro «banda baja»: evita 40/115 NO_REPETIR, pierde 17/70 EN_SEGUIMIENTO. No se usa.
- Potencia previa con lápiz contra el banco plantado: AUC 0,94 dentro de cada efecto, pendiente 0,98 (cadena vigente); 0,85 / 0,94 sin
  la puerta MDE. VINCULANTE.

## NO MEDIDO (se usa como corrección declarada o queda pendiente)
- Achique por publicación (−58 %) y fuera de muestra (−26 %, McLean-Pontiff 2016): declarado, no medido en datos de EdgeLab. Se aplica
  sólo si la candidata lo pide (`publicado=True/False`); con `None` no achica.
- Decaimiento por año de publicación (Falck-Rej-Thesmar 2021, ~5 pp por año): casi ninguna idea del libro trae el año; no medible hoy.
- Haircut del Sharpe por multiplicidad (Harvey-Liu-Zhu 2016, t > 3; deflated Sharpe y MinBTL, Bailey-López de Prado 2014): el libro no
  guarda el Sharpe en muestra ni las variantes probadas por idea; pendiente de que el generador los registre.
- Que el puntaje de señales prediga «ventaja real» (no «seguir viva»): con 0 promovidos no hay rótulo.
- Calibración de `potencia_previa` con REP real (2/7 de DESC) en vez de pseudo-REP (2/9): el banco es conservador en tamaño.
