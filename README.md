# Previsão de vendas e receita · NovaTech

[![CI](https://github.com/amaral-code/sales-forecasting/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/sales-forecasting/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/sales-forecasting/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/sales-forecasting/actions/workflows/release.yml)

[English](README.en.md)

Quanto a NovaTech fatura no próximo trimestre, e **em qual previsão dá para confiar?** Baseline ingênuo, SARIMA e LightGBM comparados por backtest no tempo. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 16 da série.

## Como explicar em 1 minuto

1. **Problema:** a meta e a contratação dependem da receita dos próximos 3 meses. Um modelo sofisticado que não ganha de uma reta só dá falsa segurança.
2. **Decisão:** protocolo antes do modelo; a deriva (uma reta) é o baseline, e só perde para quem ganhar além do erro padrão; intervalo pelo erro do próprio backtest. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** 10 origens em que cada previsão só vê o passado; SARIMA com grade por AICc; LightGBM recursivo; teste de 4 trimestres aberto uma vez; os mesmos números refeitos em 11 seeds do gerador.
4. **Prova:** na receita, a reta erra 2,6%, empatada com o SARIMA (2,5%). Nas vendas, todos erram perto de 40% no mês, e por isso a recomendação é não usar.
5. **O que deu errado:** o intervalo "de 80%" das vendas acertava só 70,5% dos meses em 11 seeds. A causa era tirar os quantis de 10% e 90% de só 10 valores. Com a correção de amostra finita (5% e 95%), passou para 78,0%.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>faturas, negócios, leads"] --> S["3 séries mensais<br/>receita, vendas, leads"]
    S --> B["backtest<br/>10 origens"]
    B --> E["escolha pela regra<br/>deriva"]
    E --> P["próximo trimestre<br/>com intervalo"]
    P -. vendas por trimestre .-> P11["11 Power BI<br/>pipeline por etapa"]
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Séries | pandas, sobre o gerador | local e CI | receita, vendas e leads por mês |
| Modelos | deriva, SARIMA (statsmodels), LightGBM | local e CI | do mais simples ao mais flexível |
| Backtest e escolha | origem móvel e erro padrão da diferença | local e CI | regra do protocolo, refeita no CI |
| Sazonalidade | regressão com tendência e mês, teste F (statsmodels) | local e CI | onde o mês importa |
| Robustez | `experimentos/` em 11 seeds | local, cerca de 5 min cada | viés da deriva e acerto do intervalo |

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

O intervalo de 80% acertou 12 de 12 meses. A deriva **ficou abaixo do real em 10 de 12**: a receita acelera, e a reta não acompanha. Em 11 seeds do gerador, ela fica abaixo em 10, mas só 1,1% em média ([experimento](experimentos/vies_da_deriva.py)).

![Receita](imagens/1-receita.png)

**2. Nas vendas, a previsão mensal não serve.** A escolhida, a deriva, errou **39,4%**. O SARIMA errou 29,6%, mas no backtest a vantagem dele cabia no ruído, e a regra mandava ficar com a deriva. O intervalo "de 80%" acertou só **7 de 12** meses na seed 42.

![Vendas](imagens/2-vendas.png)

**3. A sazonalidade está nos leads, e quase some depois.** Nos leads, março é 1,30 vez a média e dezembro 0,64 (p < 0,001). Em vendas (p = 0,67) e na variação da receita (p = 0,69) ela não se separa do acaso nestes 33 meses. Não é que ela suma: com o mesmo teste em 11 seeds do gerador, as vendas dão p < 0,30 em 9 (sem efeito, seriam cerca de 3), mas p < 0,05 em só 1. Ela existe e é fraca demais para 33 meses separarem do acaso.

![Sazonalidade](imagens/3-sazonalidade.png)

**4. Próximo trimestre, receita:** R$ 949 mil em dezembro (de R$ 927 mil a R$ 1,01 mi), R$ 969 mil em janeiro e R$ 990 mil em fevereiro, com intervalos em [`docs/resultados.md`](docs/resultados.md). Pelo viés do teste, é mais provável ficar acima do que abaixo.

**5. O intervalo de 80% acertava 70%.** O intervalo vem do erro do backtest: quantis de real ÷ previsto em 10 origens, por mês do horizonte. O [experimento](experimentos/cobertura_do_intervalo.py) refaz o protocolo em 11 seeds ([números](resultados/cobertura_do_intervalo.csv)):

| Intervalo de 80%, 11 seeds × 12 meses | Vendas | Receita |
| --- | ---: | ---: |
| quantis 10% e 90% (como era) | 70,5% | 79,5% |
| quantis 5% e 95%, correção de amostra finita (como ficou) | 78,0% | 85,6% |

Com só 10 valores, os quantis 10% e 90% ficam por dentro das pontas. Um valor novo cai entre o k-ésimo e o (n+1−k)-ésimo de n valores com chance (n+1−2k)/(n+1); com n = 10, 80% pede quase as pontas.

## Recomendações

1. **Usar a deriva para a receita**, com o intervalo, e avisar que ela tende a ficar abaixo.
2. **Não usar a previsão mensal de vendas para meta.** Para o trimestre, o forecast pelo pipeline do [projeto 11](https://github.com/amaral-code/powerbi-revops-kpis) usa a etapa de cada negócio, que esta série não vê. Os dois não foram comparados nas mesmas condições.
3. **Planejar o time de pré-vendas pelos leads,** onde o mês importa de verdade.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| O intervalo de 80% acertava 70,5% nas vendas | 11 seeds do gerador, 10/12; teste xfail antes do conserto | quantis 5% e 95%: 78,0% nas vendas e 85,6% na receita |
| "A sazonalidade some nas vendas" | o mesmo teste em 11 seeds: p < 0,30 em 9 (sem efeito, cerca de 3) | é falta de amostra, e não ausência; o README diz isso |
| A deriva fica abaixo da receita | 10 de 12 meses no teste; 10 de 11 seeds | é só 1,1% em média; a deriva em log erra 25%, e a de 12 meses empata |

## Limites

- **O teste não é cego:** os valores de 2026 apareceram nos projetos 01, 11 e 13, e eu li o código do gerador. Isso está no protocolo.
- **45 meses e 4 trimestres** é pouco; as origens do backtest se sobrepõem, então o erro padrão da escolha é otimista.
- **SARIMA e LightGBM** mudam nas casas finais entre sistemas. O modelo em uso, não.
- **O intervalo trocou depois do teste** (desvio 1 em [decisoes.md](docs/decisoes.md)): a troca foi medida em 11 seeds, e não ajustada à seed 42.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, 15 testes, backtest refeito e relatório |
| Release | tag `v*` | refaz a previsão e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q                            # 15 testes
python -m previsao validar           # refaz a escolha no backtest
python -m previsao relatorio         # gráficos, resultados e a previsão
```

Rotina mensal e sintomas: [docs/runbook.md](docs/runbook.md).

## Licença

MIT
