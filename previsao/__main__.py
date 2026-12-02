"""python -m previsao relatorio   gráficos, docs/resultados.md e entregas/proximo_trimestre.csv
python -m previsao validar     refaz a escolha no backtest e confere docs/escolha.json"""
import argparse

from . import avaliacao as A
from . import dados as D
from . import graficos
from . import relatorio as T


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m previsao", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("comando", choices=["relatorio", "validar"])
    if p.parse_args(argv).comando == "validar":
        for n in D.SERIES:
            r = A.escolher(n)
            assert r["escolhido"] == T.ESCOLHA[n]["escolhido"], (n, r["escolhido"])
            print(n, {m: round(v, 4) for m, v in r["mape"].items()}, r["escolhido"])
        return
    graficos.todos(T.RAIZ / "imagens")
    (T.RAIZ / "docs/resultados.md").write_text(T.resultados_md(), encoding="utf-8", newline="\n")
    (T.RAIZ / "entregas").mkdir(exist_ok=True)
    T.lista().to_csv(T.RAIZ / "entregas/proximo_trimestre.csv", index=False, encoding="utf-8", lineterminator="\n")


if __name__ == "__main__":
    main()
