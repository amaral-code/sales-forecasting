"""Tabelas do teste, da previsão e docs/resultados.md."""
import json
from pathlib import Path

import pandas as pd

from . import avaliacao as A
from . import dados as D
from . import modelos as M
from . import sazonalidade as Z

RAIZ = Path(__file__).resolve().parents[1]
ESCOLHA = json.loads((RAIZ / "docs/escolha.json").read_text(encoding="utf-8"))


def _faixas(nome: str) -> pd.DataFrame:
    return A.faixas(A.prever(nome, ESCOLHA[nome]["escolhido"], D.BACKTEST))


def teste(nome: str) -> pd.DataFrame:
    return A.com_intervalo(A.prever(nome, ESCOLHA[nome]["escolhido"], D.TESTE), _faixas(nome))


def futuro(nome: str) -> pd.DataFrame:
    return A.com_intervalo(A.prever(nome, ESCOLHA[nome]["escolhido"], [D.FIM]), _faixas(nome))


def cobertura(nome: str) -> tuple[int, int]:
    t = teste(nome)
    return int(((t["real"] >= t["baixo"]) & (t["real"] <= t["alto"])).sum()), len(t)


def br(v: float, casas: int = 0) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float) -> str:
    return br(v * 100, 1) + "%"


def resultados_md() -> str:
    out = ["# Resultados", "", "Gerado por `python -m previsao relatorio`.", ""]
    for n in D.SERIES:
        c = cobertura(n)
        out += [f"## {n.capitalize()}", "", "| Modelo | MAPE no backtest | MAPE no teste | Erro da soma do trimestre |",
                "| --- | ---: | ---: | ---: |"]
        for m in M.MODELOS:
            t = A.prever(n, m, D.TESTE)
            marca = " (escolhido)" if m == ESCOLHA[n]["escolhido"] else ""
            out.append(f"| {m}{marca} | {pct(ESCOLHA[n]['mape_backtest'][m])} | {pct(A.mape_por_origem(t).mean())} | "
                       f"{pct(A.mape_do_trimestre(t).mean())} |")
        out += ["", f"Intervalo de 80% no teste: {c[0]} de {c[1]} meses dentro.", "", "Próximo trimestre:", "",
                "| Mês | Previsto | Intervalo de 80% |", "| --- | ---: | ---: |"]
        out += [f"| {r.mes} | R$ {br(r.previsto)} | R$ {br(r.baixo)} a R$ {br(r.alto)} |" for r in futuro(n).itertuples()]
        out.append("")
    out += ["## Sazonalidade (até nov/2025)", "", "| Série | p-valor dos meses | Mais forte | Mais fraco |", "| --- | ---: | ---: | ---: |"]
    for n in ("leads", "vendas", "receita"):
        r = Z.testar(n)
        i = r["indice"]
        out.append(f"| {n} | {'< 0,001' if r['p'] < 0.001 else br(r['p'], 3)} | mês {i.idxmax()} ({br(i.max(), 2)}) | "
                   f"mês {i.idxmin()} ({br(i.min(), 2)}) |")
    return "\n".join(out) + "\n"


def lista() -> pd.DataFrame:
    return pd.concat([futuro(n).assign(serie=n)[["serie", "mes", "previsto", "baixo", "alto"]] for n in D.SERIES]).round(2)
