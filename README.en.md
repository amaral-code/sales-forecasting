# Sales and revenue forecasting · NovaTech

[![CI](https://github.com/amaral-code/sales-forecasting/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/sales-forecasting/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/amaral-code/sales-forecasting)](https://github.com/amaral-code/sales-forecasting/releases)

[Português](README.md)

How much will NovaTech bill next quarter, and **which forecast can you trust?** This project compares naive baselines, SARIMA and LightGBM with a rolling-origin backtest. The data is synthetic, from the [generator](https://github.com/amaral-code/novatech-data-generator) (01), and NovaTech is fictional. This is project 16 of the series.

## Explain it in 1 minute

1. **Problem:** targets and hiring depend on the next 3 months of revenue. A sophisticated model that can't beat a straight line only gives false confidence.
2. **Decision:**
   - a protocol written before any model;
   - drift (a straight line) is the baseline, and a candidate replaces it only if it wins by more than the standard error;
   - the interval comes from the model's own backtest error.

   Alternatives and their costs are in [docs/decisoes.md](docs/decisoes.md).
3. **Engineering:**
   - 10 origins where each forecast sees only the past;
   - SARIMA chosen by AICc;
   - a recursive LightGBM;
   - 4 test quarters opened once;
   - the key numbers repeated on 11 generator seeds.
4. **Proof:**
   - Revenue: drift misses by 2.6%, tied with SARIMA (2.5%).
   - Sales: every model misses by about 40% per month, so the recommendation is not to use the monthly sales forecast.
5. **What went wrong:**
   - The "80%" interval for sales held only 70.5% of months across 11 seeds.
   - The cause: the 10% and 90% quantiles came from just 10 values.
   - With a finite-sample correction (5% and 95%), it now holds 78.0%.

## Where it fits

```mermaid
flowchart LR
    G["01 generator<br/>invoices, deals, leads"] --> S["3 monthly series"]
    S --> B["backtest<br/>10 origins"]
    B --> E["rule-based choice<br/>drift"]
    E --> P["next quarter<br/>with interval"]
```

## What ran where

| Piece | Tool | Where | Why |
| --- | --- | --- | --- |
| Series | pandas on the generator | local and CI | revenue, sales, leads per month |
| Models | drift, SARIMA, LightGBM | local and CI | simplest to most flexible |
| Backtest | rolling origin, standard error of the difference | local and CI | protocol rule, redone in CI |
| Robustness | `experimentos/`, 11 seeds | local | drift bias, interval coverage |

## Results

| Revenue, test MAPE | Error |
| --- | ---: |
| SARIMA | 2.5% |
| **drift (chosen)** | **2.6%** |
| LightGBM | 3.7% |
| naive | 7.2% |

- **Drift runs slightly below actual revenue.** It was below in 10 of 12 test months and in 10 of 11 seeds, but only by 1.1% on average.
- **Monthly sales:** drift missed by 39.4%. Do not use it for targets.
- **Seasonality** is strong in leads (p < 0.001 in all 11 seeds). In sales it is weak: p < 0.30 in 9 of 11 seeds, against about 3 expected with no effect.
- **Next December's revenue:** R$ 949k, interval R$ 927k to R$ 1.01M.

| 80% interval, 11 seeds × 12 months | Sales | Revenue |
| --- | ---: | ---: |
| 10%/90% quantiles (before) | 70.5% | 79.5% |
| 5%/95% quantiles, finite-sample correction (now) | 78.0% | 85.6% |

## Failures and findings

| What happened | How it showed | What changed |
| --- | --- | --- |
| The 80% interval held 70.5% for sales | 11 seeds; xfail test before the fix | 5%/95% quantiles |
| "Seasonality vanishes in sales" | same test on 11 seeds | it is a sample-size problem, not absence |
| Drift runs below revenue | 10 of 11 seeds | only 1.1%; log drift is worse (25%) |

## Limits

- **The test was not blind.** 2026 values appeared in earlier projects.
- **45 months is short,** and the backtest origins overlap.
- **The interval was changed after the test.** The change was measured on 11 seeds, not tuned to seed 42.

## How to use

```bash
pip install -r requirements.txt
pytest -q                            # 15 tests
python -m previsao validar
python -m previsao relatorio
```

Runbook: [docs/runbook.md](docs/runbook.md).

## License

MIT
