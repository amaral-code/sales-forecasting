"""O intervalo "de 80%" acerta 80% dos meses?

O intervalo vem do erro do backtest: quantis de real ÷ previsto em 10 origens, por mês do horizonte. Com só 10 valores,
os quantis 10% e 90% ficam por dentro das pontas e o intervalo sai estreito. Para cada seed do gerador, refaz o
backtest e o teste do protocolo (mesmas origens, deriva) e conta quantos dos 12 meses de teste caem no intervalo
calculado por `previsao.avaliacao.faixas`, o que o projeto usa.

    python experimentos/cobertura_do_intervalo.py 42 1 2 3 4 5 6 7 8 9 10   # grava resultados/cobertura_do_intervalo.csv
"""
import sys
from pathlib import Path

import pandas as pd
from novatech.config import Config
from novatech.generate import generate

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from previsao import avaliacao as A  # noqa: E402
from previsao import dados as D  # noqa: E402
from previsao import modelos as M  # noqa: E402


def series(seed: int) -> dict:
    d = generate(Config(seed=seed))
    i, o = d["invoices"], d["opportunities"]
    g = o[o["stage"] == "Fechada Ganha"]
    out = {"receita": i.groupby(i["invoice_date"].dt.to_period("M"))["amount"].sum(),
           "vendas": g.groupby(g["closed_date"].dt.to_period("M"))["amount"].sum()}
    return {k: s.sort_index().reindex(pd.period_range(s.index.min(), D.FIM, freq="M")).astype(float) for k, s in out.items()}


def prever(s: pd.Series, origens) -> pd.DataFrame:
    return pd.DataFrame([{"origem": o, "h": h, "previsto": float(p), "real": s[o + h]}
                         for o in origens for h, p in enumerate(M.deriva(s[:o]), start=1)])


def medir(seed: int) -> list[dict]:
    linhas = []
    for nome, s in series(seed).items():
        te = A.com_intervalo(prever(s, D.TESTE), A.faixas(prever(s, D.BACKTEST)))
        dentro = (te["real"] >= te["baixo"]) & (te["real"] <= te["alto"])
        linhas.append({"seed": seed, "serie": nome, "meses": len(te), "dentro": int(dentro.sum()),
                       "largura_media": round(float(((te["alto"] - te["baixo"]) / te["previsto"]).mean()), 3)})
    return linhas


if __name__ == "__main__":
    linhas = []
    for seed in [int(x) for x in sys.argv[1:]] or [42]:
        linhas += medir(seed)
        print(linhas[-2:], flush=True)
    df = pd.DataFrame(linhas)
    (RAIZ / "resultados").mkdir(exist_ok=True)
    df.to_csv(RAIZ / "resultados" / "cobertura_do_intervalo.csv", index=False, lineterminator="\n")
    t = df.groupby("serie")[["dentro", "meses"]].sum()
    print((t["dentro"] / t["meses"]).round(3).to_dict())
