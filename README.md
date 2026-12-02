# Previsão de vendas e receita · NovaTech

[![CI](https://github.com/amaral-code/sales-forecasting/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/sales-forecasting/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/sales-forecasting/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/sales-forecasting/actions/workflows/release.yml)

[English below](#english)

Quanto a NovaTech fatura no próximo trimestre, e **em qual previsão dá para confiar?** Baseline ingênuo, SARIMA e LightGBM comparados por backtest no tempo. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 16 da série.

## Problema

A meta e a contratação dependem da receita dos próximos 3 meses. Um modelo sofisticado que não ganha de uma reta só dá falsa segurança.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| Protocolo | origens, regra de escolha e intervalo [commitados antes de rodar modelo](docs/protocolo.md) |
| Séries | receita e vendas ganhas, 45 meses |
| Modelos | ingênuo, ingênuo sazonal, deriva (baseline), SARIMA e LightGBM |
| Backtest | 10 origens até ago/2025; cada uma só vê o passado |
| Teste | 4 trimestres, de dez/2025 a nov/2026, abertos depois da escolha |

## Resultado

**1. Na receita, a reta basta.** A deriva (último mês mais a subida média) venceu o backtest com 3,1% de erro, contra 6,9% do SARIMA e 7,0% do LightGBM. No teste:

| Receita, MAPE no teste | Erro |
| --- | ---: |
| SARIMA | 2,5% |
| **deriva (escolhida)** | **2,6%** |
| LightGBM | 3,7% |
| ingênuo | 7,2% |
| ingênuo sazonal | 35,5% |

O intervalo de 80% acertou 11 de 12 meses. A deriva **ficou abaixo do real em 10 de 12**: a receita acelera, e a reta não acompanha.

![Receita](imagens/1-receita.png)

**2. Nas vendas, a previsão mensal não serve.** A escolhida, a deriva, errou **39,4%**. O SARIMA errou 29,6%, mas no backtest a vantagem dele cabia no ruído, e a regra mandava ficar com a deriva. O intervalo "de 80%" acertou só **6 de 12** meses: o erro do passado não representou o de 2026.

![Vendas](imagens/2-vendas.png)

**3. A sazonalidade está nos leads, e quase some depois.** Nos leads, março é 1,30 vez a média e dezembro 0,64 (p < 0,001). Em vendas (p = 0,67) e na variação da receita (p = 0,69) ela não se separa do acaso nestes 33 meses. Uma explicação provável, não testada, é o atraso até fechar e os poucos negócios por mês.

![Sazonalidade](imagens/3-sazonalidade.png)

**4. Próximo trimestre, receita:** R$ 949 mil em dezembro, R$ 969 mil em janeiro e R$ 990 mil em fevereiro, com intervalos em [`docs/resultados.md`](docs/resultados.md). Pelo viés do teste, é mais provável ficar acima do que abaixo.

## Recomendações

1. **Usar a deriva para a receita**, com o intervalo, e avisar que ela tende a ficar abaixo.
2. **Não usar a previsão mensal de vendas para meta.** Para o trimestre, o forecast pelo pipeline do [projeto 11](https://github.com/amaral-code/powerbi-revops-kpis) usa a etapa de cada negócio, que esta série não vê. Os dois não foram comparados nas mesmas condições.
3. **Planejar o time de pré-vendas pelos leads,** onde o mês importa de verdade.

## Limites

- **O teste não é cego:** os valores de 2026 apareceram nos projetos 01, 11 e 13, e eu li o código do gerador. Isso está no protocolo.
- **45 meses e 4 trimestres** é pouco; as origens do backtest se sobrepõem, então o erro padrão da escolha é otimista.
- **SARIMA e LightGBM** mudam nas casas finais entre sistemas. O modelo em uso, não.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, 14 testes, backtest refeito e relatório |
| Release | tag `v*` | refaz a previsão e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python -m previsao validar           # refaz a escolha no backtest
python -m previsao relatorio         # gráficos, resultados e a previsão
```

---

## English

Revenue and sales forecasting for NovaTech, a fictional B2B SaaS, on 45 months of synthetic data: naive baselines, SARIMA and LightGBM compared by rolling-origin backtest. Project 16 of a series.

**Result.** For revenue a straight line is enough: drift won the backtest (3.1% vs 6.9% SARIMA and 7.0% LightGBM MAPE) and scored 2.6% on the four test quarters, tied with SARIMA (2.5%); its 80% interval held 11 of 12 months, though it ran below actuals in 10 of 12. For monthly won sales the forecast is not usable: drift missed by 39.4%, SARIMA by 29.6%, and the 80% interval held only 6 of 12. Seasonality is strong in leads (p < 0.001) and not separable from chance in sales or revenue. **The test was not blind**: 2026 values had appeared in earlier projects, and the protocol says so.

## Licença · License

MIT
