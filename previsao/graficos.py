"""Gráficos do README."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

from . import dados as D
from . import relatorio as T
from . import sazonalidade as Z

AZUL, CINZA, VERMELHO = "#2A6FDB", "#9AA5B1", "#C8372D"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
MIL = mtick.FuncFormatter(lambda v, _: f"R$ {v / 1000:.0f} mil")


def _salvar(fig, caminho: Path):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)


def previsao(nome: str, caminho: Path):
    s = D.serie(nome)["2024-11":]
    fig, ax = plt.subplots(figsize=(10, 4.4))
    ax.plot(s.index.to_timestamp(), s, color="#333", lw=1.8, label="real")
    for i, (_, g) in enumerate(T.teste(nome).groupby("origem")):
        x = g["mes"].dt.to_timestamp()
        ax.plot(x, g["previsto"], color=AZUL, lw=2, marker="o", ms=4, label="previsto no teste" if i == 0 else None)
        ax.fill_between(x, g["baixo"], g["alto"], color=AZUL, alpha=0.18)
    f = T.futuro(nome)
    x = f["mes"].dt.to_timestamp()
    ax.plot(x, f["previsto"], color=VERMELHO, lw=2, marker="o", ms=4, label="próximo trimestre")
    ax.fill_between(x, f["baixo"], f["alto"], color=VERMELHO, alpha=0.18, label="intervalo de 80%")
    ax.yaxis.set_major_formatter(MIL)
    ax.set_ylim(0)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title({"receita": "Receita mensal", "vendas": "Vendas ganhas por mês"}[nome], loc="left", fontweight="bold")
    _salvar(fig, caminho)


def meses(caminho: Path):
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6), sharey=True)
    for ax, n in zip(axes, ("leads", "vendas", "receita")):
        r = Z.testar(n)
        ax.bar(range(12), r["indice"], color=AZUL if r["p"] < 0.05 else CINZA)
        ax.axhline(1, color="#333", lw=0.8)
        ax.set_xticks(range(12), MESES, fontsize=8)
        p = "< 0,001" if r["p"] < 0.001 else f"= {r['p']:.2f}".replace(".", ",")
        ax.set_title(f"{n}{' (variação)' if n == 'receita' else ''}: p {p}", loc="left", fontweight="bold")
    _salvar(fig, caminho)


def todos(pasta: Path):
    previsao("receita", pasta / "1-receita.png")
    previsao("vendas", pasta / "2-vendas.png")
    meses(pasta / "3-sazonalidade.png")
