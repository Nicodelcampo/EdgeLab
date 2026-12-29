"""K68: no aplica, calendario público. Lee los meses del calendario de la Reserva Federal ya bajados (AAAA-mes.htm) y escribe DISCURSOS.csv: fecha, hora de Nueva York, quién, título, si trata de política monetaria. Uso: bajar.py CARPETA"""
import html, re, sys
from pathlib import Path
import pandas as pd
AQ = Path(__file__).resolve().parent; MES = "january february march april may june july august september october november december".split()
POL = r"monetary policy|economic outlook|outlook|inflation|econom(?:y|ic) (?:conditions|developments|and)|the economy|labor market|employment|interest rate|balance sheet|policy strateg|price stability|dual mandate|federal funds|recovery|jackson hole|data.dependen|normaliz|framework review|soft landing|policy path|maximum employment"
NOM = r"supervis|regulat|bank capital|stress test|fintech|payments?|community|crypto|digital|consumer|financial literacy|cyber|climate|diversity|artificial intelligence|innovation"


def leer(f):
    a, m = f.stem.split("-"); s = f.read_text(errors="replace"); L = []; tipo = ""
    for t in re.split(r"(?=cal-nojs__rowTitle|panel panel-unstyled)", s):
        if t.startswith("cal-nojs__rowTitle"): tipo = re.sub(r"\s+", " ", re.search(r"<h4[^>]*>(.*?)</h4>", t, re.S).group(1)).strip(); continue
        if not t.startswith("panel panel-unstyled") or not tipo.startswith(("Speech", "Testimon")): continue
        p = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip() for x in re.findall(r"<p[^>]*>(.*?)</p>", t, re.S)]; h = re.search(r"(\d+):(\d+) ([ap])\.m\.", p[0]) if p else None; d = re.match(r"(\d+)", p[-1]) if p else None; ti = re.search(r"calendar__title'>(.*?)</p>", t, re.S); ti = html.unescape(re.sub(r"<[^>]+>|\s+", " ", ti.group(1))).strip() if ti else ""
        if h and d: L.append(dict(fecha=int(a) * 10000 + (MES.index(m) + 1) * 100 + int(d.group(1)), minuto=(int(h.group(1)) % 12 + 12 * (h.group(3) == "p")) * 60 + int(h.group(2)), tipo=tipo[:9].strip(), quien=re.sub(r"^.*?--\s*|\s+$", "", p[1]), titulo=re.sub(r"\s+", " ", ti)))
    return L


if __name__ == "__main__":
    E = pd.DataFrame([x for f in sorted(Path(sys.argv[1]).glob("20??-*.htm")) if f.stat().st_size and "cal-nojs" in f.read_text(errors="replace") for x in leer(f)]).drop_duplicates().sort_values(["fecha", "minuto"]); t = E.titulo.str.lower()
    E["politica"] = (t.str.contains(POL) & ~t.str.contains(NOM)).astype(int); E["jefe"] = E.quien.str.contains(r"(?<!Vice )\bChair(?:man|woman)? (?!for)").astype(int); E = E[E.fecha < 20261001]; E.to_csv(AQ / "DISCURSOS.csv", index=False)
    print(len(E), E.fecha.min(), E.fecha.max()); print(E.groupby(E.fecha // 10000).agg(n=("minuto", "size"), pol=("politica", "sum"), jefe=("jefe", "sum")).T.to_string()); print(E.minuto.floordiv(60).value_counts().sort_index().to_dict()); print(E.tipo.value_counts().to_dict()); print(E[["quien", "titulo", "politica"]].sample(25, random_state=2).to_string())
