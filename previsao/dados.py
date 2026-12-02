"""As séries mensais do gerador e as origens do protocolo."""
from functools import lru_cache

import pandas as pd
from novatech.config import Config
from novatech.generate import generate

BACKTEST = list(pd.period_range("2024-11", "2025-08", freq="M"))
TESTE = [pd.Period(x, "M") for x in ("2025-11", "2026-02", "2026-05", "2026-08")]
FIM = pd.Period("2026-11", "M")
H = 3
SERIES = ("receita", "vendas")


@lru_cache(maxsize=1)
def _base() -> dict:
    d = generate(Config())
    i, o, le = d["invoices"], d["opportunities"], d["leads"]
    g = o[o["stage"] == "Fechada Ganha"]
    return {"receita": i.groupby(i["invoice_date"].dt.to_period("M"))["amount"].sum(),
            "vendas": g.groupby(g["closed_date"].dt.to_period("M"))["amount"].sum(),
            "leads": le.groupby(le["created_date"].dt.to_period("M")).size().astype(float)}


def serie(nome: str) -> pd.Series:
    s = _base()[nome].sort_index()
    return s.reindex(pd.period_range(s.index[0], FIM, freq="M")).astype(float)
