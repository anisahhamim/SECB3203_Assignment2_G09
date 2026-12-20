# Expression Analysis Toolkit (SECB3203 Assignment 2)

> Replace the text in this template. The README must let a stranger install, run and test the
> project with the exact commands below. All data are synthetic teaching data, not experimental data.

## Group

- Group ID: G09
- Members: Nur Anisah Solehah, Fakhira Anisa, Mindy Ng Yu Fang, Batrisyia Amani

## What this project does

The toolkit cleans a messy synthetic expression table by tidying sample ids and condition labels, turns text such as NA into missing values, removes duplicate samples and invalid rows, and fills gaps with the gene median. ExpressionDataset guarantees a validated table that is never changed after creation, with unique sample ids, valid conditions and complete numeric gene values. The pipeline writes the cleaned table, group summaries by condition and batch, two gene rankings, and a z-score table of the filtered log2(CPM) counts to results/.

## Set up

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python src/a2_expression.py data results
```

Files written to `results/`:
- `cleaned_expression.csv`: The validated and cleaned expression dataset produced from `data/expression_raw.csv`.
- `group_summary.csv`: Per-condition mean, sample standard deviation (`ddof=1`), and sample count for every gene.
- `group_summary_batch.csv`: Per-batch mean, sample standard deviation (`ddof=1`), and sample count after merging `data/sample_metadata.csv`.
- `ranking_expression.csv`: Top genes from the expression dataset ranked by `|Welch t|` with `mean_treated`, `mean_control`, `log2_fold_change`, and `t_stat`.
- `ranking_counts.csv`: Top genes from the filtered and log2(CPM) count matrix ranked by `|Welch t|`.
- `counts_zscore.csv`: Gene-wise z-score standardized matrix (`ddof=0`) of the filtered and log2(CPM) counts.

## Test and lint

```bash
python -m pytest
ruff check src
```
## Our parameters

Our `pseudocount`, `min_cpm`, `min_samples`, and `top_n` are in `data/params.json` (`pseudocount`: <value>, `min_cpm`: <value>, `min_samples`: <value>, `top_n`: <value>).
They are read by `main()` via `load_params()` and passed to the methods; they are not typed into the methods.

## Design

`ExpressionDataset` never mutates its internal `_table` so that callers cannot accidentally corrupt data shared across pipeline steps; the constructor copies the input DataFrame, the `.table` property returns a copy, and `.matrix()` returns a copied NumPy array. Transformation and filtering methods (`cpm`, `log2`, `zscore`, and `filter_genes`) return a new `ExpressionDataset` instance while preserving the original object. Table cleaning, validation, metadata merging, group summaries, and CSV I/O use **pandas**, while matrix calculations (`cpm`, `log2`, `zscore`, `filter_genes` CPM thresholding, and Welch's t-statistic in `rank_genes`) use **NumPy**.

## Design

`ExpressionDataset` never mutates its internal `_table` so that callers cannot accidentally corrupt data shared across pipeline steps; the constructor copies the input DataFrame, the `.table` property returns a copy, and `.matrix()` returns a copied NumPy array. Transformation and filtering methods (`cpm`, `log2`, `zscore`, and `filter_genes`) return a new `ExpressionDataset` instance while preserving the original object. Table cleaning, validation, metadata merging, group summaries, and CSV I/O use **pandas**, while matrix calculations (`cpm`, `log2`, `zscore`, `filter_genes` CPM thresholding, and Welch's t-statistic in `rank_genes`) use **NumPy**.

## Results and interpretation

See [docs/interpretation.md](docs/interpretation.md) for the full analysis. The top-ranked gene in `results/ranking_counts.csv` is gene_05 (higher in treated, log2 fold change 1.7478, Welch t = 36.5522).

## Limitations

- All expression and count tables are synthetic teaching data and do not represent a real biological experiment.
- The sample size per condition is small, which limits statistical power and makes variance estimates sensitive to outliers.
- Genes are ranked by Welch's t-statistic and log2 fold change only; no p-values or multiple-testing corrections (such as FDR) are computed.

## Who did what

| Member | Main contributions | Commits |
|---|---|---|
| Nur Anisah Solehah Binti Mohd Hamim | `gene_columns`, `clean_expression`, `ExpressionDataset` validation/properties/`matrix`/`to_csv`, `export_ranking`, Member 1 unit tests, `GROUP_CONTRACT.md`, `AI_USE_LOG.md` | 10 commits |
| Fakhira Anisa | `with_metadata`, `group_summary`, `counts_to_dataset`, `filter_genes`, Member 2 unit tests, `GROUP_CONTRACT.md`, `AI_USE_LOG.md` | 7 commits |
| Mindy Ng Yu Fang | `cpm`, `log2`, `zscore`, `rank_genes`, Member 3 unit tests, `GROUP_CONTRACT.md`, `AI_USE_LOG.md` | 11 commits |
| Batrisyia Amani Binti Khairun Haled | Pipeline execution (`results/`), `docs/interpretation.md`, final `README.md` | 29 commits |

## AI use

See [AI_USE_LOG.md](AI_USE_LOG.md) for full details; AI tools were used to explain assignment concepts, plan git commits, review code, and draft/debug unit tests, and all outputs were verified locally using `python -m pytest`, `ruff check src tests`, and manual checks against the assignment docstrings.
