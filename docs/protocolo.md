# Protocolo da avaliação

Commitado **antes** de rodar qualquer modelo. O que mudar depois vai para "Desvios", no fim.

| Item | Decisão |
| --- | --- |
| Séries | receita (faturas do mês) e vendas ganhas (valor anual fechado no mês), de mar/2023 a nov/2026 |
| Horizonte | os 3 meses seguintes, e a soma deles |
| Backtest | 10 origens, de nov/2024 a ago/2025, uma por mês; cada uma treina só até a origem |
| Teste | 4 trimestres: origens em nov/2025, fev, mai e ago/2026. Aberto uma vez, depois da escolha |
| Baseline | deriva (último valor mais a subida média). Referências: ingênuo e ingênuo sazonal (12 meses) |
| Candidatos | SARIMA (ordem por AICc em cada origem, na grade de `previsao/modelos.py`) e LightGBM recursivo sobre as variações, com defasagens de 1 a 3 meses e o mês |
| Escolha | por série: menor MAPE mensal no backtest. Um candidato só tira a deriva se a melhora passar de 1 erro padrão da diferença pareada entre origens |
| Intervalo | 80%, pelos quantis do erro relativo do modelo escolhido no backtest, por mês do horizonte |
| No teste | MAPE mensal, MAPE da soma do trimestre e cobertura do intervalo |
| Entrega | previsão de dez/2026 a fev/2027 com tudo até nov/2026 |

## O que já era conhecido

- **O teste não é cego.** Os valores de 2026 das duas séries apareceram nos projetos 01, 11 e 13: receita de
  R$ 928.579 em nov/2026, vendas por trimestre. O que não foi visto é o erro de um modelo neles.
- O código do gerador foi lido: os leads têm sazonalidade e crescimento de 25% ao ano; a receita acumula
  clientes, então quase não mostra a sazonalidade.

## Limites já sabidos

- 45 meses é pouco: SARIMA sazonal com menos de 3 anos, e 4 trimestres de teste.
- As origens do backtest se sobrepõem, então o erro padrão da escolha é otimista.

## Desvios

Nenhum até este commit.
