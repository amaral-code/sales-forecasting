# Resultados

Gerado por `python -m previsao relatorio`.

## Receita

| Modelo | MAPE no backtest | MAPE no teste | Erro da soma do trimestre |
| --- | ---: | ---: | ---: |
| ingênuo | 8,0% | 7,2% | 7,3% |
| ingênuo sazonal | 48,1% | 35,5% | 35,5% |
| deriva (escolhido) | 3,1% | 2,6% | 2,6% |
| SARIMA | 6,9% | 2,5% | 2,4% |
| LightGBM | 7,0% | 3,7% | 3,8% |

Intervalo de 80% no teste: 11 de 12 meses dentro.

Próximo trimestre:

| Mês | Previsto | Intervalo de 80% |
| --- | ---: | ---: |
| 2026-12 | R$ 949.015 | R$ 929.570 a R$ 983.972 |
| 2027-01 | R$ 969.450 | R$ 934.124 a R$ 1.022.621 |
| 2027-02 | R$ 989.886 | R$ 952.073 a R$ 1.070.346 |

## Vendas

| Modelo | MAPE no backtest | MAPE no teste | Erro da soma do trimestre |
| --- | ---: | ---: | ---: |
| ingênuo | 36,6% | 38,1% | 35,1% |
| ingênuo sazonal | 38,8% | 27,0% | 17,8% |
| deriva (escolhido) | 38,5% | 39,4% | 36,4% |
| SARIMA | 33,8% | 29,6% | 17,1% |
| LightGBM | 61,4% | 39,3% | 23,7% |

Intervalo de 80% no teste: 6 de 12 meses dentro.

Próximo trimestre:

| Mês | Previsto | Intervalo de 80% |
| --- | ---: | ---: |
| 2026-12 | R$ 471.203 | R$ 245.441 a R$ 795.488 |
| 2027-01 | R$ 473.830 | R$ 254.055 a R$ 717.042 |
| 2027-02 | R$ 476.457 | R$ 242.280 a R$ 704.632 |

## Sazonalidade (até nov/2025)

| Série | p-valor dos meses | Mais forte | Mais fraco |
| --- | ---: | ---: | ---: |
| leads | < 0,001 | mês 3 (1,30) | mês 12 (0,64) |
| vendas | 0,672 | mês 5 (1,40) | mês 2 (0,65) |
| receita | 0,694 | mês 5 (1,13) | mês 2 (0,94) |
