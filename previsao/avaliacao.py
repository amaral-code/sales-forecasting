"""Backtest por origem móvel, a regra de escolha do protocolo e o intervalo pelo erro do passado."""
import math

import numpy as np
import pandas as pd

from . import dados as D
from . import modelos as M


def prever(nome: str, modelo: str, origens) -> pd.DataFrame:
    """Uma linha por origem e mês do horizonte. O modelo só recebe a série até a origem."""
    s = D.serie(nome)
    linhas = []
    for o in origens:
        for h, p in enumerate(M.MODELOS[modelo](s[:o]), start=1):
            linhas.append({"origem": o, "h": h, "mes": o + h, "previsto": float(p), "real": s.get(o + h, np.nan)})
    return pd.DataFrame(linhas)


def mape_por_origem(t: pd.DataFrame) -> pd.Series:
    return ((t["previsto"] / t["real"] - 1).abs()).groupby(t["origem"]).mean()


def mape_do_trimestre(t: pd.DataFrame) -> pd.Series:
    g = t.groupby("origem")[["previsto", "real"]].sum()
    return (g["previsto"] / g["real"] - 1).abs()


def escolher(nome: str) -> dict:
    """Lê só o backtest."""
    tabs = {m: prever(nome, m, D.BACKTEST) for m in M.MODELOS}
    erro = {m: mape_por_origem(t) for m, t in tabs.items()}
    escolhido, melhor = M.BASELINE, erro[M.BASELINE].mean()
    comp = {}
    for m in M.CANDIDATOS:
        dif = erro[M.BASELINE] - erro[m]
        comp[m] = (dif.mean(), dif.std(ddof=1) / math.sqrt(len(dif)))
        if dif.mean() > comp[m][1] and erro[m].mean() < melhor:
            escolhido, melhor = m, erro[m].mean()
    return {"escolhido": escolhido, "mape": {m: float(e.mean()) for m, e in erro.items()}, "comparacao": comp, "tabelas": tabs}


def faixas(t: pd.DataFrame) -> pd.DataFrame:
    """Quantis 10% e 90% de real ÷ previsto no backtest, por mês do horizonte."""
    r = (t["real"] / t["previsto"]).groupby(t["h"])
    return pd.DataFrame({"baixo": r.quantile(0.1), "alto": r.quantile(0.9)})


def com_intervalo(t: pd.DataFrame, f: pd.DataFrame) -> pd.DataFrame:
    return t.assign(baixo=t["previsto"] * t["h"].map(f["baixo"]), alto=t["previsto"] * t["h"].map(f["alto"]))
