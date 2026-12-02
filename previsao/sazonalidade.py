"""O mês importa? Regressão do log com tendência e mês, só com dados até nov/2025 (antes do teste)."""
import numpy as np
import pandas as pd
import statsmodels.api as sm

from . import dados as D

ATE = pd.Period("2025-11", "M")


def testar(nome: str) -> dict:
    """p-valor conjunto dos 11 meses, com a tendência já descontada, e o índice de cada mês (média = 1).

    Receita acumula: o que se testa é a variação do log. Nas outras, o nível.
    """
    s = np.log(D.serie(nome)[:ATE])
    y = s.diff().dropna() if nome == "receita" else s
    mes = pd.get_dummies(pd.Index([p.month for p in y.index]), drop_first=True).astype(float).to_numpy()
    tempo = np.arange(len(y), dtype=float)[:, None]
    cheio = sm.OLS(y.to_numpy(), sm.add_constant(np.hstack([tempo, mes]))).fit()
    magro = sm.OLS(y.to_numpy(), sm.add_constant(tempo)).fit()
    _, p, _ = cheio.compare_f_test(magro)
    efeito = np.concatenate([[0.0], cheio.params[2:]])
    return {"p": float(p), "meses": len(y), "indice": pd.Series(np.exp(efeito - efeito.mean()), index=range(1, 13))}
