"""K68: no aplica. Arma los calendarios de eventos de IDEAS.md desde fuentes públicas. Uso: eventos.py CARPETA_CRUDA (ipo.xlsx, spch.wiki, div1.csv, nt.txt) -> CARPETA_CRUDA/ev.pkl y FED.csv acá.
ipo.xlsx: Jay Ritter, Universidad de Florida. spch.wiki: Wikipedia, Historical components of the S&P 500. div1.csv: Hugging Face siddharthmb/stocks-dividends. nt.txt: nasdaqtrader.com. FED.csv: markets.newyorkfed.org."""
import json, re, sys, urllib.request, zipfile
from pathlib import Path
import pandas as pd
NOMBRES = {"Alphabet": "GOOGL", "MicroStrategy": "MSTR", "Strategy": "MSTR", "Tesla": "TSLA", "NVIDIA": "NVDA", "Apple": "AAPL", "Berkshire": "BRK.B", "Palantir": "PLTR"}; NO = set("ETF ETN ETNS X II US USA AI ESG YTD LLC INC NYSE FANG S P MSCI ETFS REX T A AND OF THE CSI VIX SPX NDX UK EV DJ IT FTSE EAFE".split())


def ipos(f):
    z = zipfile.ZipFile(f); ss = [re.sub("<[^>]+>", "", x) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode("utf8"), re.S)]; R = []
    for r in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet1.xml").decode("utf8"), re.S)[1:]: d = {m[0]: (ss[int(m[2])] if 't="s"' in m[1] else m[2]) for m in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)><v>(.*?)</v>', r)}; R.append((d.get("A"), d.get("B"), d.get("C"), d.get("E")))
    d = pd.DataFrame(R, columns=["fecha", "nombre", "tk", "adr"]).dropna(subset=["fecha", "tk"]); d["fecha"] = pd.to_datetime(d.fecha.astype(str).str[:8], errors="coerce"); return d[(d.fecha > "2003") & ~d.nombre.str.contains(r"Acquisition|Blank|SPAC", case=False, na=False)]


def sp500(f):
    R = []; cl = lambda x: re.sub(r"\[\[(?:[^\]|]*\|)?|\]\]|<.*|\{\{(?:[^|}]*\|)*|\}\}", "", x).strip()
    for b in open(f).read().split("\n|-"):
        l = [x.strip().lstrip("|").strip() for x in b.strip().split("\n") if x.strip().startswith("|")]
        if len(l) == 1: l = [x.strip() for x in l[0].split("||")]
        if len(l) >= 5 and pd.notna(e := pd.to_datetime(cl(l[0]), errors="coerce")): R.append((e, cl(l[1]), cl(l[3])))
    return pd.DataFrame(R, columns=["fecha", "entra", "sale"])


def apalancados(f, tickers):
    out = {}
    for x in (l.split("|") for l in open(f).read().splitlines()[1:-1]):
        if x[5] != "Y" or not re.search(r"\b(-?[123](\.\d+)?X|Bull|Bear|Ultra)\b", x[2], re.I) or re.search("income|yield|option", x[2], re.I): continue
        u = [NOMBRES[k] for k in NOMBRES if k in x[2]] or [w for w in re.findall(r"\b[A-Z]{1,5}\b", x[2]) if w not in NO | {'U'} and w in tickers and w != x[1]]
        if len(set(u)) == 1: out[x[1]] = u[0]
    return out


def fed():
    R = []
    for a in (*range(2009, 2015), 2019, 2020, 2021, 2022):
        q = urllib.request.Request(f"https://markets.newyorkfed.org/api/tsy/all/results/summary/search.json?startDate={a}-01-01&endDate={a}-12-31", headers={"User-Agent": "research-client"})
        for o in json.load(urllib.request.urlopen(q, timeout=60))["treasury"]["auctions"]: R.append({k: o.get(k) for k in ("operationDate", "operationType", "operationDirection", "releaseTime", "closeTime", "maturityRangeStart", "maturityRangeEnd", "totalParAmtAccepted")})
    return pd.DataFrame(R)


def main():
    c = Path(sys.argv[1]); nt = [l.split("|") for l in open(c / "nt.txt").read().splitlines()[1:-1]]; etf = {x[1] for x in nt if x[5] == "Y"}; acc = {x[1] for x in nt if x[5] == "N"}
    d = pd.read_csv(c / "div1.csv"); d["fecha"] = pd.to_datetime(d.ex_date); d = d[(d.fecha >= "2003") & (d.amount > 0)].drop_duplicates(["act_symbol", "fecha"])[["act_symbol", "fecha", "amount"]].rename(columns=dict(act_symbol="tk", amount="monto"))
    E = dict(div=d, ipo=ipos(c / "ipo.xlsx"), sp=sp500(c / "spch.wiki"), apal=apalancados(c / "nt.txt", acc), etf=etf); pd.to_pickle(E, c / "ev.pkl"); F = fed(); F.to_csv(Path(__file__).resolve().parent / "FED.csv", index=False)
    print(len(d), len(E["ipo"]), len(E["sp"]), E["sp"].fecha.dt.year.value_counts().sort_index().to_dict(), len(E["apal"]), pd.Series(list(E["apal"].values())).value_counts().head(25).to_dict()); print(F.groupby([F.operationDate.str[:4], "operationType", "operationDirection"]).size().to_string()); print(F.head(3).to_string())


if __name__ == "__main__": main()
