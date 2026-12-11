# Runbook

## Rodar

```bash
pytest -q                                   # 15 testes (cerca de 2 min)
python -m previsao validar                  # refaz a escolha no backtest e confere docs/escolha.json
python -m previsao relatorio                # gráficos, docs/resultados.md e entregas/proximo_trimestre.csv
python experimentos/cobertura_do_intervalo.py 42 1 2 3 4 5 6 7 8 9 10   # cerca de 5 min
python experimentos/vies_da_deriva.py 42 1 2 3 4 5 6 7 8 9 10           # cerca de 5 min
```

## Todo mês

1. Rode o `relatorio` com o mês fechado: a deriva e o intervalo usam a série até ali.
2. Publique a receita com o intervalo, nunca só o número central. Lembre que a deriva tende a ficar um pouco abaixo.
3. Não publique previsão mensal de vendas como meta. Para o trimestre, use o pipeline do projeto 11.
4. Confira se o mês real caiu no intervalo. Três meses fora em seis é sinal de mudança na série.

## Algo mudou

| Sintoma | O que fazer |
| --- | --- |
| `validar` falhou | o backtest mudou de escolha: veja quem ganhou e por quanto antes de trocar o modelo |
| A receita sai do intervalo vários meses seguidos | a série mudou de ritmo (preço, churn, campanha): refaça o backtest com as origens recentes |
| O SARIMA muda nas casas finais entre sistemas | esperado; o modelo em uso é a deriva, que é idêntica em qualquer sistema |
