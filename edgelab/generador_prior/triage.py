"""Triage barato de ideas antes de gastar una prueba (2026-12-12). Ver docs/research/triage_ideas_20261212/TRIAGE.md.

Señales que se calculan con lo que la idea DECLARA antes de correr (texto del factor, instrumentos, frecuencia, costo, efecto de la
fuente), nunca con sus desenlaces. Cada una viene de la literatura o de las lecciones del repo, con su signo fijado en el pre-registro
`docs/research/triage_ideas_20261212/PREREGISTRO.md`:

  mecanismo      + hipótesis con mecanismo económico (calendario, flujos, subastas, vencimientos): TASA_BASE_V2, Hsu-Kalesnik-Viswanathan
                   («intuitive»), Arnott-Harvey-Markowitz (2019, razón económica ex ante).
  prima          + prima por cargar un riesgo o dar liquidez (carry, roll, seguro): las primas por riesgo persisten fuera de muestra más
                   que las ineficiencias (Jensen-Kelly-Pedersen 2023; McLean-Pontiff 2016 caen menos donde arbitrar cuesta).
  literatura     + la idea cita una fuente publicada: el efecto publicado suele replicar en signo (Jensen-Kelly-Pedersen) aunque se achica.
  amplitud       + declara varias clases o una canasta («pervasive», Hsu et al.; N efectivo del mapa de potencia).
  regla          − regla técnica (medias, rupturas, patrones, niveles): TASA_BASE_V2 (0,15 contra 0,40).
  condicional    − filtro, contexto, régimen o interacción: los efectos de interacción replican menos (Altmejd et al. 2019) y los filtros
                   de contexto del repo eran fricción (SIN_FILTRO 0/35, atlas de contexto 2026-11-04).
  busqueda       − sale de una grilla, barrido o búsqueda (Harvey-Liu-Zhu 2016; Bailey-López de Prado 2014; Mini-Builder REFUTADO).
  intradia       − intradía de alta frecuencia en índices: el costo por operación se come el bruto (Novy-Marx-Velikov 2016; FACTORES
                   C2VZ, ORB).
  complejo       − muchas perillas y condiciones (Falck-Rej-Thesmar 2021: la cantidad de operaciones del signal predice el decaimiento).
  antecedente    ± la idea anterior más parecida del libro (Jaccard de `autopilot.contexto.novedad`) terminó EN_SEGUIMIENTO (+) o
                   NO_REPETIR (−): el chequeo de antecedentes del PR 205 como número.

`puntaje` suma las señales con pesos unitarios declarados de antemano (sin ajuste a los desenlaces: Dawes 1979, los pesos unitarios
con signo correcto predicen casi como los ajustados y no sobreajustan). `banda` lo corta en bajo / medio / alto.

Además, dos correcciones numéricas que van ANTES de las puertas de costo y de potencia de `presupuesto.py`:
  `efecto_esperado`    el efecto publicado se achica: −26 % fuera de muestra antes de publicarse y −58 % después (McLean-Pontiff 2016).
  `potencia_analitica` potencia de una media de n eventos (aproximación normal) para ideas que no están en el mapa de potencia; su
                       calibración contra el banco plantado se mide en `tools/triage_banco.py`.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CALIBRACION = ROOT / "config/generador_prior/triage_calibracion.json"

# Regex de TASA_BASE_V2 (tools/tasa_base_v2.py), importadas para no copiarlas.
def _eco_reg():
    import importlib.util
    spec = importlib.util.spec_from_file_location("tasa_base_v2", ROOT / "tools/tasa_base_v2.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.ECO, m.REG


ECO, REG = _eco_reg()
COND = re.compile(r"filtro|contexto|r[eé]gimen|s[oó]lo (cuando|con|si|en)|condicionad|\bveto\b|\bcuando\b|tercil|percentil|"
                  r"\bsin\b.*\bni\b|\bsalvo\b|excepto", re.I)
BUSQ = re.compile(r"grilla|barrido|\bceldas?\b|variantes?|builder|\bsqx\b|b[uú]squeda|\btop[- ]?\d|miner[ií]a|optimiz|mejor(es)? (celda|variante|de la)|"
                  r"selecci[oó]n|elegid[ao]s? (en|por)|embudo", re.I)
INTRA = re.compile(r"intrad|\bM1\b|\bM2\b|\bM5\b|\bM15\b|\btick|scalp|\bhft\b|minutos?\b|\b\d+\s?min\b|\bORB\b|primer[oa]s? \d+|"
                   r"\b\d{1,2}:\d{2}\b|rango inicial|\bvwap\b", re.I)
PRIMA = re.compile(r"\bprimas?\b|carry|\bseguro|liquidez|\briesgo\b|\bbasis\b|\broll\b|cobertura|hedg|premium|insurance", re.I)
LIT = re.compile(r"paper|publicad|literatura|acad[eé]mic|anomal[ií]a|\bet al\b|\b(19|20)\d{2}\)|\(\s?(19|20)\d{2}|journal|\bJF\b|\bRFS\b|\bJFE\b",
                 re.I)
AMPL = re.compile(r"canasta|multiclase|multi-clase|global|todas las clases|varias clases|cross-asset|entre clases|\b\d{1,2} (futuros|mercados|activos)\b",
                  re.I)
INSTR = re.compile(r"\b(ES|NQ|YM|RTY|EMD|MNQ|MES|GC|SI|HG|CL|NG|ZN|ZB|ZF|ZT|6E|6B|6J|6A|BTC|ETH|USATECH|DAX|FDAX|VIX)\b")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
CONJ = re.compile(r"\b(y|con|sin|o|si|cuando|después|antes|entre)\b", re.I)

SIGNOS = dict(mecanismo=+1, prima=+1, literatura=+1, amplitud=+1, antecedente_pos=+1,
              regla=-1, condicional=-1, busqueda=-1, intradia=-1, complejo=-1, antecedente_neg=-1)
UMBRAL_COMPLEJO = 6          # tokens numéricos + conectores condicionales en el texto del factor (declarado en el pre-registro)
UMBRAL_ANTECEDENTE = 0.25    # Jaccard de términos (autopilot.contexto.novedad) con una idea anterior rotulada
BANDAS = ((-99, -2, "bajo"), (-1, 0, "medio"), (1, 99, "alto"))

# McLean y Pontiff (2016, JF 71(1)): rendimiento de 97 anomalías 26 % menor fuera de muestra antes de publicarse y 58 % menor después.
ACHIQUE_FUERA_DE_MUESTRA = 0.26
ACHIQUE_POST_PUBLICACION = 0.58


def complejidad(texto: str) -> int:
    return len(NUM.findall(texto)) + len(CONJ.findall(texto))


def rasgos(texto: str, antecedente: int = 0) -> dict:
    """Señales 0/1 de un texto que describe la idea ANTES de correrla. `antecedente`: +1 / −1 / 0 (ver `antecedente`)."""
    instr = set(INSTR.findall(texto))
    return dict(
        mecanismo=int(bool(ECO.search(texto))), regla=int(bool(REG.search(texto))), condicional=int(bool(COND.search(texto))),
        busqueda=int(bool(BUSQ.search(texto))), intradia=int(bool(INTRA.search(texto))), prima=int(bool(PRIMA.search(texto))),
        literatura=int(bool(LIT.search(texto))), amplitud=int(bool(AMPL.search(texto)) or len(instr) >= 3),
        complejo=int(complejidad(texto) >= UMBRAL_COMPLEJO),
        antecedente_pos=int(antecedente > 0), antecedente_neg=int(antecedente < 0))


def puntaje(r: dict) -> int:
    return int(sum(SIGNOS[k] * int(r.get(k, 0)) for k in SIGNOS))


def banda(p: int) -> str:
    for lo, hi, nombre in BANDAS:
        if lo <= p <= hi:
            return nombre
    return "medio"


def antecedente(texto: str, anteriores: list[tuple[str, str]], umbral: float | None = None) -> tuple[int, str | None, float]:
    """`anteriores`: (texto, estado) de ideas ya rotuladas. Devuelve (+1 si la más parecida sigue EN_SEGUIMIENTO, −1 si es NO_REPETIR,
    0 si no hay ninguna con Jaccard ≥ umbral o su estado es otro), el texto parecido y la similitud. `umbral` por defecto:
    UMBRAL_ANTECEDENTE, leído en la llamada."""
    umbral = UMBRAL_ANTECEDENTE if umbral is None else umbral
    from edgelab.autopilot.contexto import novedad
    umbral = UMBRAL_ANTECEDENTE if umbral is None else umbral
    rot = [(t, e) for t, e in anteriores if e in ("EN_SEGUIMIENTO", "NO_REPETIR")]
    if not rot:
        return 0, None, 0.0
    _, parecida, sim = novedad(dict(familia="", mecanismo=texto), [t for t, _ in rot], umbral=umbral)
    if sim < umbral:
        return 0, None, sim
    estado = dict(rot)[parecida]
    return (1 if estado == "EN_SEGUIMIENTO" else -1), parecida, sim


def efecto_esperado(efecto_fuente: float, publicado: bool, anio_publicacion: int | None = None) -> float:
    """Efecto que se espera ver en datos nuevos (McLean-Pontiff 2016). Publicado: × (1 − 0,58), lo que queda tras publicarse.
    No publicado (medido por nosotros en la muestra donde se eligió): × (1 − 0,26), lo que se pierde fuera de muestra; es un piso,
    la selección propia en grilla achica más (Falck-Rej-Thesmar 2021). `anio_publicacion` queda para una corrección por antigüedad
    que todavía no está medida (NO MEDIDO en TRIAGE.md)."""
    return efecto_fuente * (1 - (ACHIQUE_POST_PUBLICACION if publicado else ACHIQUE_FUERA_DE_MUESTRA))


def potencia_analitica(n_eventos: float, efecto: float, sd: float = 1.0, alfa: float = 0.05) -> float:
    """Potencia unilateral de la media de n eventos independientes con efecto `efecto` y desvío `sd` (aproximación normal)."""
    from statistics import NormalDist
    if n_eventos <= 1 or sd <= 0:
        return 0.0
    N = NormalDist()
    return float(N.cdf(efecto * math.sqrt(n_eventos) / sd - N.inv_cdf(1 - alfa)))


def potencia_previa(n_desc: int, n_rep: int, efecto: float, sd: float, competidoras: int, ses_rep: int | None = None,
                    mde_max: float | None = 0.1, k_max: int = 10, q: float = 0.10) -> dict:
    """Potencia de la cadena estándar de tablas (exploración en DESC + una confirmación en REP con BH) calculada con lápiz, sin mirar
    desenlaces. Medida contra el banco plantado (prueba 2 del pre-registro): AUC 0,94 dentro de cada efecto y pendiente 0,98.
      p_sel  = Φ(ef·√n_desc/sd − z_{1−k/M}): entrar entre las k mejores de M celdas que compiten en DESC;
      p_conf = Φ(ef·√n_rep/sd − z_{1−q/k}): pasar BH q entre k hipótesis en REP;
      puertas: ≥ 30 sesiones en REP (si se sabe) y MDE80 = 2,49·sd/√n_rep ≤ mde_max (None = cadena sin la puerta MDE).
    Para una hipótesis declarada sin búsqueda (una celda, M = k = 1) p_sel = Φ(ef·√n_desc/sd) ≥ 0,5: usar n_desc = 0 y competidoras = 1
    si no hay exploración y toda la prueba es la confirmación."""
    from statistics import NormalDist
    N = NormalDist(); sd = sd if sd > 0 else 1.0
    z_sel = N.inv_cdf(1 - min(0.5, k_max / max(competidoras, 1)))
    p_sel = N.cdf(efecto * math.sqrt(max(n_desc, 0)) / sd - z_sel) if n_desc > 0 else 1.0
    z_conf = N.inv_cdf(1 - q / max(min(k_max, competidoras), 1))
    p_conf = N.cdf(efecto * math.sqrt(n_rep) / sd - z_conf) if n_rep > 0 else 0.0
    mde80 = 2.49 * sd / math.sqrt(n_rep) if n_rep > 0 else math.inf
    puerta = (ses_rep is None or ses_rep >= 30) and (mde_max is None or mde80 <= mde_max)
    return dict(potencia=float(p_sel * p_conf * puerta), p_sel=float(p_sel), p_conf=float(p_conf), puerta=bool(puerta), mde80=float(mde80))


@dataclass
class Calibracion:
    """Tasa de seguir viva por banda medida en FACTORES (éxitos, n) y si el pre-registro la dejó vinculante."""
    tasas: dict
    vinculante: bool
    fuente: str = ""


def cargar_calibracion(p: Path | str | None = None) -> Calibracion | None:
    p = Path(p) if p else CALIBRACION
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    return Calibracion(tasas={k: tuple(v) for k, v in d["tasas_banda"].items()}, vinculante=bool(d["vinculante"]), fuente=d.get("fuente", ""))
