"""Sem futuro no treino, a escolha, os números do README e o que está versionado."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from previsao import avaliacao as A
from previsao import dados as D
from previsao import modelos as M
from previsao import relatorio as T
from previsao import sazonalidade as Z


def test_origens_do_protocolo():
    assert len(D.BACKTEST) == 10 and len(D.TESTE) == 4
    assert D.BACKTEST[-1] + D.H == D.TESTE[0]              # o backtest acaba onde o teste começa
    meses = [o + h for o in D.TESTE for h in range(1, D.H + 1)]
    assert len(set(meses)) == 12 and max(meses) == D.FIM


@pytest.mark.parametrize("modelo", list(M.MODELOS))
def test_modelo_nao_ve_o_futuro(modelo, monkeypatch):
    o = D.BACKTEST[3]
    antes = A.prever("vendas", modelo, [o])["previsto"]
    real = D.serie
    def trocada(n):
        s = real(n)
        s[o + 1:] = 1e9
        return s
    monkeypatch.setattr(A.D, "serie", trocada)
    assert np.allclose(antes, A.prever("vendas", modelo, [o])["previsto"])


def test_deriva_na_ponta_do_lapis():
    s = pd.Series([10.0, 20.0, 40.0], index=pd.period_range("2024-01", periods=3, freq="M"))
    assert M.deriva(s).tolist() == [55, 70, 85]


def test_ingenuo_sazonal_usa_o_mesmo_mes():
    s = D.serie("receita")[:pd.Period("2025-11", "M")]
    assert M.sazonal(s).tolist() == D.serie("receita")["2024-12":"2025-02"].tolist()


@pytest.mark.parametrize("nome", D.SERIES)
def test_escolha_gravada_e_a_da_regra(nome):
    r = A.escolher(nome)
    assert r["escolhido"] == T.ESCOLHA[nome]["escolhido"] == "deriva"
    assert r["mape"]["deriva"] == pytest.approx(T.ESCOLHA[nome]["mape_backtest"]["deriva"], abs=1e-4)


def test_numeros_do_teste():
    t = {n: T.teste(n) for n in D.SERIES}
    assert round(A.mape_por_origem(t["receita"]).mean(), 3) == 0.026 and round(A.mape_por_origem(t["vendas"]).mean(), 3) == 0.394
    assert T.cobertura("receita") == (11, 12) and T.cobertura("vendas") == (6, 12)


def test_sazonalidade_aparece_nos_leads():
    r = Z.testar("leads")
    assert r["p"] < 0.001 and r["meses"] == 35 and r["indice"][[1, 12]].max() < 0.9
    assert Z.testar("vendas")["p"] > 0.05


def _sem_sarima_e_lightgbm(texto):
    return [x for x in texto.splitlines() if not x.startswith(("| SARIMA", "| LightGBM"))]


def test_resultados_md_atual():
    # os otimizadores do SARIMA e do LightGBM mudam nas casas finais entre sistemas; o modelo em uso, não
    salvo = (T.RAIZ / "docs/resultados.md").read_text(encoding="utf-8")
    assert _sem_sarima_e_lightgbm(salvo) == _sem_sarima_e_lightgbm(T.resultados_md())


def test_previsao_versionada_e_atual():
    d = pd.read_csv(T.RAIZ / "entregas/proximo_trimestre.csv")
    n = T.lista().reset_index(drop=True).assign(mes=lambda x: x["mes"].astype(str))
    pd.testing.assert_frame_equal(d, n, check_dtype=False)
    assert d["mes"].unique().tolist() == ["2026-12", "2027-01", "2027-02"]


@pytest.mark.xfail(strict=True, reason="achado: com 10 origens, os quantis 10%-90% dão intervalo estreito nas vendas")
def test_intervalo_de_80_por_cento_acerta_perto_de_80_nas_vendas():
    # 11 seeds do gerador, 12 meses de teste cada (experimentos/cobertura_do_intervalo.py)
    r = pd.read_csv(Path(__file__).resolve().parents[1] / "resultados/cobertura_do_intervalo.csv")
    t = r.groupby("serie")[["dentro", "meses"]].sum()
    cobertura = t["dentro"] / t["meses"]
    assert cobertura["vendas"] >= 0.75 and cobertura["receita"] >= 0.75
