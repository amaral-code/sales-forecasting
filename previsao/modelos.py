"""Cada modelo recebe a série até a origem e devolve os 3 meses seguintes."""
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX

from .dados import H

SEMENTE = 16
# (p, d, q), (P, D, Q, 12), tendência: sempre com d = 1 e poucos parâmetros, porque há menos de 45 meses
GRADE = [((0, 1, 0), (0, 0, 0, 0), "t"), ((1, 1, 0), (0, 0, 0, 0), "t"), ((0, 1, 1), (0, 0, 0, 0), "t"),
         ((1, 1, 1), (0, 0, 0, 0), "t"), ((0, 1, 1), (0, 0, 0, 0), "n"), ((0, 1, 1), (1, 0, 0, 12), "t"),
         ((1, 1, 0), (1, 0, 0, 12), "t")]


def ingenuo(s: pd.Series) -> np.ndarray:
    return np.repeat(s.iloc[-1], H)


def sazonal(s: pd.Series) -> np.ndarray:
    return s.iloc[-12:-12 + H].to_numpy()


def deriva(s: pd.Series) -> np.ndarray:
    passo = (s.iloc[-1] - s.iloc[0]) / (len(s) - 1)
    return s.iloc[-1] + passo * np.arange(1, H + 1)


def ajustar_sarima(s: pd.Series):
    """A ordem de menor AICc da grade, ajustada no logaritmo (o erro cresce com o nível)."""
    melhor = None
    for ordem, saz, tend in GRADE:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = SARIMAX(np.log(s.to_numpy()), order=ordem, seasonal_order=saz, trend=tend).fit(disp=False)
        if melhor is None or r.aicc < melhor[0].aicc:
            melhor = (r, ordem, saz, tend)
    return melhor


def sarima(s: pd.Series) -> np.ndarray:
    return np.exp(ajustar_sarima(s)[0].forecast(H))


def _linha(dif: list, mes: int) -> list:
    return [dif[-1], dif[-2], dif[-3], mes]


def lightgbm(s: pd.Series) -> np.ndarray:
    """Prevê a variação do log, um mês de cada vez; a previsão de um mês vira defasagem do outro."""
    y = np.log(s.to_numpy())
    dif = list(np.diff(y))
    meses = [p.month for p in s.index]
    x = np.array([_linha(dif[:i], meses[i + 1]) for i in range(3, len(dif))])
    m = lgb.LGBMRegressor(n_estimators=60, learning_rate=0.1, num_leaves=4, min_child_samples=5, random_state=SEMENTE,
                          n_jobs=1, verbosity=-1, deterministic=True, force_row_wise=True).fit(x, dif[3:])
    nivel, out = y[-1], []
    for h in range(1, H + 1):
        d = float(m.predict(np.array([_linha(dif, (s.index[-1] + h).month)]))[0])
        dif.append(d)
        nivel += d
        out.append(np.exp(nivel))
    return np.array(out)


MODELOS = {"ingênuo": ingenuo, "ingênuo sazonal": sazonal, "deriva": deriva, "SARIMA": sarima, "LightGBM": lightgbm}
BASELINE, CANDIDATOS = "deriva", ("SARIMA", "LightGBM")
