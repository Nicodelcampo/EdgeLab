def reg(d, x):
    """Pendiente de g contra x con efecto fijo de mercado y error agrupado por día."""
    d = d[d[x].notna() & d.g.notna()]; X = d[x] - d.groupby("sym")[x].transform("mean"); y = d.g - d.groupby("sym").g.transform("mean"); b = (X * y).sum() / (X ** 2).sum(); e = (X * (y - b * X)).groupby(d.ses).sum(); return b, b / ((e ** 2).sum() ** .5 / (X ** 2).sum())
