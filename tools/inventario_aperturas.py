#!/usr/bin/env python3
"""Inventario de aperturas: por clase de activo × mecanismo, cuántas campañas hubo, cuántas leyeron REP, cuántas abrieron HOLDOUT,
cuántos factores quedaron NO_REPETIR y cuántos confirmaron. Sirve para elegir la próxima familia donde todavía hay lecturas limpias.

  python tools/inventario_aperturas.py            # escribe docs/research/INVENTARIO_APERTURAS.{json,md}

Clasifica por palabras clave del pre-registro y del resultado: es un mapa para orientar, no un veredicto. Cada celda prometedora se
verifica con `python -m edgelab buscar` antes de pre-registrar."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "docs" / "research"

ACTIVOS = {   # tickers sensibles a mayúsculas; palabras con (?i:...)
    "indices_EEUU": r"\b(ES|NQ|YM|RTY|EMD|MES|MNQ|MYM|M2K)\b|S&P|Nasdaq|Russell|\bDow\b",
    "indices_intl": r"\b(DAX|CAC|FTSE|NKD|ASX)\b|Nikkei|Hang Seng|EuroStoxx|IDX(EUR|GBP|JPY|AUD|HKD)|(?i:índices internacionales)",
    "fx": r"\b6[EBJ]\b|EURUSD|USDJPY|GBPUSD|AUDUSD|\bFX\b|(?i:divisas)|\bG10\b",
    "metales": r"\b(GC|SI|HG|MGC)\b|(?i:\boro\b|\bplata\b|\bcobre\b)|XAU",
    "energia": r"\b(CL|NG|EIA|WTI)\b|(?i:petróleo|gas natural)",
    "tasas": r"\b(ZN|ZB|TLT|IEF|SHY)\b|(?i:\bbonos\b|tesoros)",
    "etf_sectores": r"\bETFs?\b|\bXL[BEFIKPUVY]\b|(?i:\bsectores\b)|\bEFA\b|\bEEM\b",
    "cripto": r"(?i:cripto|perpetuo|binance)|\bBTC|USDT|Lighter",
}
MECANISMOS = {
    "reversion": r"\bIBS\b|(?i:reversi|double 7|rebote|\bfade\b|\bdips\b|connors)|\bRSI",
    "tendencia_momentum": r"(?i:momentum|tendencia|donchian)|XSMOM|TSMOM|\bEMA\d*|\bCTA\b",
    "ruptura_apertura": r"(?i:ruptura|apertura de (NY|Nueva York|la sesi|Londres)|pre-?rango|breakout|rango de)|\bORB\b|09:30",
    "calendario_flujos": r"(?i:calendario|fin de mes|cambio de mes|estacional|temporada|vencimiento|feriado|rebalanceo)|\bFOMC\b|\bTOM\b",
    "microestructura": r"\b(HFT|L2|OFI|VWAP)\b|(?i:cluster|orderflow|taker|\bzonas\b|\bdelta\b)|LUX",
    "volatilidad": r"\b(VIX|VRP|GEX)\w*|(?i:volatilidad|gamma|compresi)",
    "carry_primas": r"(?i:carry|\bprimas?\b|funding|risk premia|low ?vol)|\bBAB\b",
    "eventos_macro": r"08:30|(?i:dato macro|anuncio|inventarios)|\b(CPI|NFP)\b",
}
NO_REP = re.compile(r"no se abri[oó] .?REP|sin abrir REP|REP sin abrir|no se arm[oó] ni se ley[oó] REP|no abrir (la )?REP", re.I)
SI_REP = re.compile(r"\bREP\b[^\n]{0,60}(neto|Sharpe|\bSh\b|\bt\b|\bp\b|R/op|REPLICA|SIN_POTENCIA|lectura|réplica)", re.I)
CONFIRMA = re.compile(r"\b(CONFIRMA|CONFIRMADO|REPLICA|NOMINADA_Y_REPLICADA|CONFIRMADO_HOLDOUT_A5)\b")


def _texto(d: Path, patron: str) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in sorted(d.glob(patron)))


def nucleo(pre: str) -> str:
    """Título, regla y justificación del pre-registro, sin antecedentes ni lectura previa (que nombran otras familias)."""
    fuera = ("Antecedentes", "Cambio respecto", "Lectura previa", "Potencia previa", "Encaje", "Puerta previa", "K68", "North Star", "Etapa")
    ls = [l for l in pre.splitlines() if not l.lstrip("-* ").startswith(fuera)]
    return "\n".join(ls)[:6000]


def clasificar(texto: str, tabla: dict[str, str]) -> list[str]:
    return [k for k, rx in tabla.items() if re.search(rx, texto)]


def campanias() -> list[dict]:
    hold = [json.loads(l) for l in (RES / "HOLDOUT_VENTANAS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    abiertas_pre = {str(h.get("preregistro", "")).replace("\\", "/") for h in hold if h.get("tipo") == "apertura"}
    abiertas_fam = {h.get("familia") for h in hold if h.get("tipo") in ("apertura", "consumida", "consumida_atras")}
    reg = [json.loads(l) for l in (RES / "TRIAL_REGISTRY_GLOBAL.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    fam_de = {r["campaign_id"].split("/")[0]: r["family_id"] for r in reg}
    fac = defaultdict(list)
    for l in (RES / "FACTORES.jsonl").read_text(encoding="utf-8").splitlines():
        if not l.strip(): continue
        x = json.loads(l)
        for e in x.get("evidencia") or []:
            partes = str(e).replace("\\", "/").split("/")
            if len(partes) > 2 and partes[0] == "docs" and partes[1] == "research": fac[partes[2]].append(x.get("estado"))
    out = []
    for d in sorted(p for p in RES.iterdir() if p.is_dir()):
        pre, res = _texto(d, "PREREGISTRO*.md"), _texto(d, "RESULTADO*.md")
        if not pre and not res: continue
        txt = nucleo(pre) if pre else res[:3000]
        fam = fam_de.get(d.name)
        rep = bool(SI_REP.search(res)) and not NO_REP.search(res)
        hol = fam in abiertas_fam or any(d.name in a for a in abiertas_pre) or bool(re.search(r"HOLDOUT A5[^\n]{0,40}(lectura|apertura|abierto|MEDIDO)", res))
        out.append(dict(campania=d.name, familia=fam, activos=clasificar(txt, ACTIVOS), mecanismos=clasificar(txt, MECANISMOS),
                        intradia=bool(re.search(r"intrad|\bM1\b|\bM5\b|plana de noche|flat", txt, re.I)), rep_leido=rep, holdout_abierto=hol,
                        no_repetir=fac[d.name].count("NO_REPETIR"), confirma=bool(CONFIRMA.search(res))))
    return out


def matriz(C: list[dict]) -> dict:
    M = defaultdict(lambda: dict(campanias=0, rep=0, holdout=0, no_repetir=0, confirma=0, intradia=0))
    for c in C:
        for a in c["activos"] or ["sin_clase"]:
            for m in c["mecanismos"] or ["sin_clase"]:
                x = M[f"{a}|{m}"]; x["campanias"] += 1; x["rep"] += c["rep_leido"]; x["holdout"] += c["holdout_abierto"]
                x["no_repetir"] += c["no_repetir"]; x["confirma"] += c["confirma"]; x["intradia"] += c["intradia"]
    return dict(M)


def main() -> int:
    C = campanias(); M = matriz(C)
    (RES / "INVENTARIO_APERTURAS.json").write_text(json.dumps(dict(campanias=C, matriz=M), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    act = list(ACTIVOS) + ["sin_clase"]; mec = list(MECANISMOS) + ["sin_clase"]
    filas = ["| Activo \\ mecanismo | " + " | ".join(mec) + " |", "|---" * (len(mec) + 1) + "|"]
    for a in act:
        celdas = []
        for m in mec:
            x = M.get(f"{a}|{m}")
            celdas.append("—" if not x else f"{x['campanias']} · {x['rep']} · {x['holdout']} · {x['no_repetir']} · {x['confirma']}")
        filas.append(f"| {a} | " + " | ".join(celdas) + " |")
    print(f"{len(C)} campañas clasificadas")
    print("Celda: campañas · leyeron REP · HOLDOUT abierto · factores NO_REPETIR · confirmaron")
    print("\n".join(filas))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
