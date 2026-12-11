# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Protocolo commitado antes de qualquer modelo ([protocolo.md](protocolo.md)) | origens, regra de escolha e teste não podem mudar depois do resultado |
| Backtest de 10 origens, cada uma só vê o passado | é como a previsão roda de verdade, mês a mês |
| Deriva como baseline, e só troca se o candidato ganhar além do erro padrão | um modelo sofisticado que não ganha de uma reta dá falsa segurança |
| MAPE por origem como métrica | a meta é em porcentagem do realizado; a receita não chega perto de zero |
| Intervalo pelo erro do próprio backtest | não supõe distribuição; usa o erro que o modelo teve de fato |
| **Quantis 5% e 95% para o intervalo de 80%** (desvio 1) | com 10 origens, os quantis 10% e 90% deixam o intervalo estreito |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Modelo da receita | deriva | SARIMA (2,5% no teste, empatado); LightGBM; deriva em log; deriva dos últimos 12 meses | A deriva fica abaixo do real em 10 de 11 seeds, mas só 1,1% em média. A deriva em log erra 25% (a série começa perto de zero); a de 12 meses empata (2,2% contra 2,3%) |
| Modelo das vendas | deriva, pela regra | SARIMA (29,6% no teste contra 39,4%) | Pela regra, o SARIMA não ganhou além do ruído no backtest. Nenhum dos dois serve para meta mensal |
| Intervalo | quantis 5% e 95% do erro, por mês do horizonte | 10% e 90% (como era); erro agrupado em log, simétrico; intervalo do próprio SARIMA | Mais largo: na receita acerta 85,6%, acima dos 80%. O agrupado acertaria 87% nas vendas, mas com intervalo de 167% da previsão |
| Granularidade das vendas | mensal | trimestral (erro de 31% contra 43%); pipeline por etapa (projeto 11) | O trimestre erra menos, mas o protocolo era mensal. O pipeline vê a etapa de cada negócio, que esta série não tem |

## Desvios

1. **O intervalo de 80% acertava 70,5% nas vendas.** No teste da seed 42, o intervalo das vendas acertou 6 de 12 meses.
   Repetindo o backtest e o teste do protocolo em 11 seeds do gerador
   ([experimento](../experimentos/cobertura_do_intervalo.py)), foram 93 de 132 meses (70,5%) nas vendas e 105 de 132
   (79,5%) na receita. Os quantis 10% e 90% saem de só 10 valores por mês do horizonte. Pela correção de amostra
   finita, um valor novo cai entre o k-ésimo e o (n+1−k)-ésimo de n valores com chance (n+1−2k)/(n+1); com n = 10,
   80% pede quase as pontas. Com 5% e 95%: 78,0% nas vendas e 85,6% na receita. A troca foi feita depois do teste,
   por isso é desvio; o achado foi commitado como teste xfail antes do conserto.
2. **"A sazonalidade some nas vendas" era falta de amostra.** Na seed 42, o mês não se separa do acaso nas vendas
   (p = 0,67). No gerador, as vendas nascem dos leads, que têm sazonalidade forte (p < 0,001 nas 11 seeds). Com o
   mesmo teste do projeto em 11 seeds, as vendas dão p < 0,05 em só 1, mas p < 0,30 em 9; sem efeito nenhum, seriam
   cerca de 3. A sazonalidade existe nas vendas, fraca demais para 33 meses separarem do acaso.
