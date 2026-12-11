"""A deriva fica abaixo da receita real por acaso da seed 42, ou sempre?

No teste, a deriva ficou abaixo do real em 10 de 12 meses. A receita do gerador é a soma do MRR da base, e a base
cresce cada vez mais rápido (mais leads, mais clientes somando MRR), então a curva é convexa e uma reta pela série
inteira tende a ficar para trás. Para cada seed do gerador, mede no backtest e no teste do protocolo (mesmas origens):
- deriva (como é): último mês + subida média desde o primeiro mês;
- deriva em log: último mês × crescimento médio (subida proporcional, e não em reais);
- deriva de 12 meses: último mês + subida média dos últimos 12 meses.
Viés = média de real ÷ previsto − 1 (positivo: a previsão fica abaixo). Cobertura = intervalo de 80% do protocolo.

    python experimentos/vies_da_deriva.py 42 1 2 3 4 5 6 7 8 9 10   # grava resultados/vies_da_deriva.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from novatech.config import Config
from novatech.generate import generate

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from previsao import dados as D  # noqa: E402
from previsao import modelos as M  # noqa: E402


def deriva_log(s: pd.Series) -> np.ndarray:
    y = np.log(s.to_numpy())
    return np.exp(y[-1] + (y[-1] - y[0]) / (len(y) - 1) * np.arange(1, D.H + 1))


def deriva_12(s: pd.Series) -> np.ndarray:
    return M.deriva(s.iloc[-13:])


VARIANTES = {"deriva": M.deriva, "deriva em log": deriva_log, "deriva de 12 meses": deriva_12}


def receita(seed: int) -> pd.Series:
    i = generate(Config(seed=seed))["invoices"]
    s = i.groupby(i["invoice_date"].dt.to_period("M"))["amount"].sum().sort_index()
    return s.reindex(pd.period_range(s.index[0], D.FIM, freq="M")).astype(float)


def prever(s: pd.Series, f, origens) -> pd.DataFrame:
    return pd.DataFrame([{"origem": o, "h": h, "previsto": float(p), "real": s[o + h]}
                         for o in origens for h, p in enumerate(f(s[:o]), start=1)])


def medir(seed: int) -> list[dict]:
    s, linhas = receita(seed), []
    for nome, f in VARIANTES.items():
        bt, te = prever(s, f, D.BACKTEST), prever(s, f, D.TESTE)
        r = (bt["real"] / bt["previsto"]).groupby(bt["h"])
        baixo, alto = te["h"].map(r.quantile(0.1)) * te["previsto"], te["h"].map(r.quantile(0.9)) * te["previsto"]
        linhas.append({"seed": seed, "modelo": nome,
                       "mape_backtest": round(float((bt["previsto"] / bt["real"] - 1).abs().mean()), 4),
                       "mape_teste": round(float((te["previsto"] / te["real"] - 1).abs().mean()), 4),
                       "vies_teste": round(float((te["real"] / te["previsto"] - 1).mean()), 4),
                       "meses_abaixo": int((te["previsto"] < te["real"]).sum()),
                       "cobertura_80": int(((te["real"] >= baixo) & (te["real"] <= alto)).sum())})
    return linhas


if __name__ == "__main__":
    linhas = []
    for seed in [int(x) for x in sys.argv[1:]] or [42]:
        linhas += medir(seed)
        print(pd.DataFrame(linhas[-3:]).to_string(index=False, header=len(linhas) == 3), flush=True)
    df = pd.DataFrame(linhas)
    (RAIZ / "resultados").mkdir(exist_ok=True)
    df.to_csv(RAIZ / "resultados" / "vies_da_deriva.csv", index=False, lineterminator="\n")
    print(df.groupby("modelo")[["mape_backtest", "mape_teste", "vies_teste", "meses_abaixo", "cobertura_80"]].mean().round(4))
    print("seeds com a deriva abaixo em 9+ dos 12 meses:", int((df[df.modelo == "deriva"].meses_abaixo >= 9).sum()), "de", df.seed.nunique())
