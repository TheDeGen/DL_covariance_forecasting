# Does asset order matter for deep covariance forecasting?

**Nicolas Alioth** · Master’s thesis in Banking and Finance · ZHAW School of Management and Law · June 2026

[Defence slides (PDF)](presentation/thesis_presentation.pdf) · [Manuscript (LaTeX)](writing/thesis_export_v1.tex) · [Model code](final_code/src/thesis/) · [Experiment settings](final_code/configs/primary_grid.yaml)

A convolutional network looks at neighbouring pixels. When the image is a covariance matrix, **we get to choose which assets are neighbours**. I tested whether placing assets with similar return patterns next to each other helps the network forecast how they will move together.

Hierarchical clustering produced clearer visual blocks, but I found **no statistically significant forecasting advantage** over grouping assets by class. The experiment had limited power to detect small differences.

## One matrix, four layouts

The four panels show the same correlations from the training period of the final test fold. Follow the red blocks along the diagonal. The top row shows the two layouts in the main experiment. The bottom row shows what happens when we sort by ticker or shuffle the assets.

<p align="center">
  <img src="presentation/figures/quasidiag_heatmap_grid.png" width="620" alt="Fold 11 correlations for 32 instruments arranged by asset class, hierarchical clustering, ticker and seeded random order. Clustering brings several blocks of correlated assets together.">
</p>

## What changed in the forecasts?

I used daily returns from 2008 to 2025 for [32 instruments](final_code/src/thesis/data/universe.py) across currencies, equities, commodities and bonds. The CNN–LSTM–attention model read a sequence of 60 rolling covariance matrices, each estimated from 60 trading days, and forecast covariance over the next 60 trading days.

The [main experiment](final_code/configs/primary_grid.yaml) paired the two layouts across 11 annual test folds and three random seeds, for 66 runs. Lower values indicate smaller forecast errors on both measures.

| Forecast loss | By asset class | Hierarchical | Paired p-value |
| --- | ---: | ---: | ---: |
| Squared Frobenius distance in log space | 25.66 | 26.54 | 0.240 |
| QLIKE | 19.35 | 20.31 | 0.081 |

## Did the portfolio benefit?

The answer depended on how the portfolio used the forecast. These are annualised Sharpe ratios after transaction costs in the backtest.

| Portfolio | Reuse historical covariance | Forecast by asset class | Forecast with clustering |
| --- | ---: | ---: | ---: |
| Global minimum variance | 0.666 | 0.793 | 0.827 |
| Hierarchical risk parity | 0.963 | 0.790 | 0.813 |

Both forecasts improved on historical covariance for minimum-variance weighting. For hierarchical risk parity, the historical estimate gave the highest Sharpe ratio. The small gaps between the two forecast layouts remain statistically unresolved.

[Compare the portfolio results](presentation/figures/central_ladder.png) · [Inspect the per-fold losses](presentation/figures/per_fold_qlike_strip.png)

## Explore the project

- Open [the defence deck](presentation/thesis_presentation.pdf) for a guided walkthrough. For the animated version, open [presentation/index.html](presentation/index.html) locally after cloning.
- Read [the manuscript](writing/thesis_export_v1.tex) for the statistical tests, power analysis and DCC-GARCH comparison.
- For the **60-day** experiment, use [primary_grid.yaml](final_code/configs/primary_grid.yaml). The [single-run example](final_code/configs/base.yaml) uses a **20-day** horizon. The repository includes the implementation and figures. Rebuilding the market dataset requires access to Financial Modeling Prep.

To try the training pipeline on synthetic data, run the following from the repository root with [uv](https://docs.astral.sh/uv/) and Python 3.11 or later.

```sh
cd final_code
THESIS_FORCE_CPU=1 uv run --locked thesis-smoke --n 12 --epochs 1
```

The two 5×5 convolutions need at least nine assets. The command uses 12 because the default of eight fails with this architecture. A successful run prints `SMOKE OK`. It checks the training loop on synthetic data and needs no market data key.
