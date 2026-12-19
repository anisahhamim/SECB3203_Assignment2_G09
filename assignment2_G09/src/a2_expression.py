"""Assignment 2 - expression analysis toolkit (synthetic teaching data only).

Clean a dirty expression table, wrap it in a validated ExpressionDataset, merge metadata,
summarise groups, normalise counts with NumPy and rank genes by log2 fold change and a
Welch t-statistic (NumPy only). Nothing here is a real experiment.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

GENE_PREFIX = "gene_"
CONDITIONS = ("control", "treated")
SCALES = ("raw", "cpm", "log2", "zscore")
SIGNED_SCALES = ("log2", "zscore")
CPM_FACTOR = 1_000_000
CLI_ARGUMENTS = 2


def gene_columns(df: pd.DataFrame) -> list[str]:
    """Names of the gene columns (they start with GENE_PREFIX), in table order."""
    return [c for c in df.columns if str(c).startswith(GENE_PREFIX)]


def clean_expression(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Return (cleaned copy, log). The input is never modified.

    Rules, in this order:
      1. sample ids: strip and upper-case; condition labels: strip and lower-case.
      2. gene columns are converted to numbers (text such as 'NA' becomes missing).
      3. a repeated sample id keeps the row with the fewest missing gene values
         (the first such row on a tie).
      4. rows with a negative gene value or a condition other than control or treated are dropped.
      5. remaining missing gene values are filled with that gene's median.
    Rows stay in file order. The log has the keys rows_in, rows_out, duplicates_removed,
    invalid_removed and missing_filled (all ints).
    """
    df = raw.copy()
    rows_in = len(df)
    genes = gene_columns(df)
    df["sample"] = df["sample"].astype(str).str.strip().str.upper()
    df["condition"] = df["condition"].astype(str).str.strip().str.lower()
    for i in genes:
        df[i] = pd.to_numeric(df[i], errors = "coerce")
    n_missing = df[genes].isna().sum(axis=1)
    df["_miss"] = n_missing
    df["_order"] = range(len(df))
    best = df.sort_values(["sample", "_miss", "_order"]).drop_duplicates("sample", keep = "first")
    df = best.sort_values("_order")
    duplicates_removed = rows_in - len(df)
    before = len(df)
    bad = (df[genes] < 0).any(axis=1) | ~df["condition"].isin(CONDITIONS)
    df = df[~bad]
    invalid_removed = before - len(df)
    missing_filled = int(df[genes].isna().sum().sum())
    for i in genes:
        df[i] = df[i].fillna(df[i].median())
    df = df.drop(columns=["_miss", "_order"]).reset_index(drop = True)
    log = {
        "rows_in": rows_in,
        "rows_out": len(df),
        "duplicates_removed": duplicates_removed,
        "invalid_removed": invalid_removed,
        "missing_filled": missing_filled,}
    return df, log


class ExpressionDataset:
    """A validated samples x genes expression table. Instances are never changed after creation.

    The table has the columns sample, condition and at least one gene column. The constructor
    raises ValueError unless: both required columns exist, there is at least one sample and one
    gene column, sample ids are unique and not missing, every condition is control or treated,
    every gene column is numeric with no missing values, scale is one of SCALES, and gene values
    are not negative unless the scale is log2 or zscore. It raises TypeError if table is not a
    DataFrame. The table passed in is copied, never modified.
    """

    def __init__(
        self, table: pd.DataFrame, *, scale: str = "raw", cleaning_log: dict | None = None
    ):
        if not isinstance(table, pd.DataFrame):
            raise TypeError("Check table's format. Table must be a pandas DataFrame")
        if scale not in SCALES:
            raise ValueError(f"Check scale. Scale must be one of {SCALES}")
        for col in ("sample", "condition"):
            if col not in table.columns:
                raise ValueError(f"Check column. Table has no '{col}' column")
        genes = gene_columns(table)
        if len(table) < 1:
            raise ValueError("Couldn't find table's sample")
        if not genes:
            raise ValueError("Couldn't find gene columns")
        if table["sample"].isna().any() or table["sample"].duplicated().any():
            raise ValueError("Error on ID. ID must be unique and not missing")
        if not table["condition"].isin(CONDITIONS).all():
            raise ValueError("Every condition must be control or treated")
        for g in genes:
            if not pd.api.types.is_numeric_dtype(table[g]):
                raise ValueError(f"Check column. Gene column {g} is not numeric")
        values = table[genes].to_numpy(dtype=float)
        if np.isnan(values).any():
            raise ValueError("Gene values must not be missing")
        if scale not in SIGNED_SCALES and (values < 0).any():
            raise ValueError("Gene values must be positive!")
        self._table = table.copy(deep=True).reset_index(drop=True)
        self._scale = scale
        self._log = dict(cleaning_log) if cleaning_log else {}

    @classmethod
    def from_raw(cls, raw: pd.DataFrame) -> "ExpressionDataset":
        """Clean a raw table with clean_expression and keep the cleaning log."""
        cleaned, log = clean_expression(raw)
        return cls(cleaned, scale="raw", cleaning_log=log)

    @property
    def table(self) -> pd.DataFrame:
        """A copy of the table, so callers cannot change the dataset by accident."""
        return self._table.copy(deep=True)

    @property
    def samples(self) -> list[str]:
        return self._table["sample"].tolist()

    @property
    def genes(self) -> list[str]:
        return gene_columns(self.table)

    @property
    def scale(self) -> str:
        return self._scale

    @property
    def cleaning_log(self) -> dict:
        return dict(self._log)

    def __len__(self) -> int:
        return len(self._table)

    def __repr__(self) -> str:
        return f"ExpressionDataset(samples={len(self)}, genes={len(self.genes)}, scale={self._scale!r})"

    def matrix(self) -> np.ndarray:
        """Float array with one row per gene and one column per sample (a copy)."""
        return self._table[self.genes].to_numpy(dtype=float).T.copy()

    def _rebuild(self, values: np.ndarray, scale: str) -> "ExpressionDataset":
        table = self.table
        table[self.genes] = values.T
        return ExpressionDataset(table, scale=scale, cleaning_log=self._log)

    def cpm(self) -> "ExpressionDataset":
        """Counts per million, per sample. Needs scale 'raw'; ValueError if a sample total is 0."""
        if self._scale != "raw":
            raise ValueError("cpm needs scale 'raw'")
        s = self.matrix()
        totals = s.sum(axis=0, keepdims=True)
        if np.any(totals == 0):
            raise ValueError("Sample total count cannot be zero")
        return self._rebuild(
            s / totals * CPM_FACTOR, "cpm"
        )

    def log2(self, pseudocount: float = 1.0) -> "ExpressionDataset":
        """log2(value + pseudocount). Needs scale 'raw' or 'cpm'; pseudocount must be > 0."""
        if self._scale not in ("raw", "cpm"):
            raise ValueError("log2 needs scale 'raw' or 'cpm'")

        if pseudocount <= 0:
            raise ValueError("Pseudocount must be > 0")

        return self._rebuild(
            np.log2(self.matrix() + pseudocount), "log2"
        )

    def zscore(self) -> "ExpressionDataset":
        """Standardise each gene across samples (population std, ddof=0).

        A gene with zero variance becomes all 0.0. ValueError if already scale 'zscore'.
        """
        if self._scale == "zscore":
            raise ValueError("zscore already exists")

        m = self.matrix()

        mean = m.mean(axis=1, keepdims=True)
        std = m.std(axis=1, ddof=0, keepdims=True)

        z = np.zeros_like(m, dtype=float)

        np.divide(
            m - mean,
            std,
            out=z,
            where=std != 0
        )

        return self._rebuild(z, "zscore")

    def filter_genes(self, min_cpm: float, min_samples: int) -> "ExpressionDataset":
        """Keep genes with CPM >= min_cpm in at least min_samples samples (raw counts needed).

        The kept genes keep their original column order and their original (raw) values.

        Raises:
            ValueError: if min_samples is below 1 or above the number of samples, or no gene passes.
        """
        if self.scale != "raw":
            raise ValueError("filter_genes needs scale 'raw'")

        n_samples = len(self.samples)
        if min_samples < 1 or min_samples > n_samples:
            raise ValueError(f"min_samples must be between 1 and {n_samples}")

        m = self.matrix()
        totals = m.sum(axis=0, keepdims=True)

        if np.any(totals == 0):
            raise ValueError("filter_genes cannot handle a sample with total count 0")

        cpm_matrix = (m / totals) * CPM_FACTOR
        mask = (cpm_matrix >= min_cpm).sum(axis=1) >= min_samples

        if not np.any(mask):
            raise ValueError("no gene passes the filter")

        kept_genes = [gene for gene, keep in zip(self.genes, mask, strict=True) if keep]
        kept_values = m[mask, :]

        src = self.table
        table = pd.DataFrame(kept_values.T, columns=kept_genes)
        table.insert(0, "sample", self.samples)
        table.insert(1, "condition", src["condition"].tolist())

        return ExpressionDataset(table, scale="raw", cleaning_log=self.cleaning_log)

    def with_metadata(self, metadata: pd.DataFrame) -> pd.DataFrame:
        """Merge sample metadata onto the table (one row per sample on both sides).

        Extra metadata rows are ignored.

        Raises:
            ValueError: if metadata has no 'sample' column, repeats a sample id, or lacks a
                sample of the dataset.
        """
        if "sample" not in metadata.columns:
            raise ValueError("metadata has no 'sample' column")
        if metadata["sample"].duplicated().any():
            raise ValueError("metadata repeats a sample id")

        missing = set(self.samples) - set(metadata["sample"])
        if missing:
            raise ValueError(f"metadata lacks a sample of the dataset: {missing}")

        return self.table.merge(metadata, on="sample", how="left", validate="one_to_one")

    def group_summary(
        self, by: str = "condition", metadata: pd.DataFrame | None = None
    ) -> pd.DataFrame:
        """Mean, sample standard deviation (ddof=1) and count of every gene per group.

        One row per group (sorted), first column `by`, then <gene>_mean, <gene>_std, <gene>_count.
        If `by` is not a column of the table, metadata is merged first.

        Raises:
            ValueError: if `by` cannot be found.
        """
        df = self.table
        if by not in df.columns:
            if metadata is None:
                raise ValueError(f"cannot find '{by}' in table or metadata")
            df = self.with_metadata(metadata)

        if by not in df.columns:
            raise ValueError(f"cannot find '{by}' in table or metadata")

        genes = self.genes
        grouped = df.groupby(by, sort=True)
        mean = grouped[genes].mean()
        std = grouped[genes].std(ddof=1)
        count = grouped[genes].count()

        out = pd.DataFrame({by: mean.index.to_numpy()})
        for gene in genes:
            out[f"{gene}_mean"] = mean[gene].to_numpy()
            out[f"{gene}_std"] = std[gene].to_numpy()
            out[f"{gene}_count"] = count[gene].to_numpy()
        return out.reset_index(drop=True)

    def rank_genes(self, top_n: int | None = None) -> pd.DataFrame:
        """Rank genes by |Welch t| (treated versus control), largest first, ties by gene name.

        Columns: rank (from 1), gene, mean_treated, mean_control, log2_fold_change, t_stat.
        t = (mean_t - mean_c) / sqrt(var_t / n_t + var_c / n_c) with var using ddof=1; t is 0.0
        when the denominator is 0. log2_fold_change is mean_t - mean_c when scale is 'log2',
        otherwise log2(mean_t / mean_c).

        Raises:
            ValueError: if scale is 'zscore', a group has fewer than 2 samples, top_n < 1,
                or a group mean is not positive when a ratio is needed.
        """
        if self._scale == "zscore":
            raise ValueError("rank_genes cannot use zscore")

        if top_n is not None and top_n < 1:
            raise ValueError("top_n must be at least 1")

        # Get condition labels and expression matrix
        cond = self._table["condition"].to_numpy()
        m = self.matrix()

        # Boolean masks for the two groups
        t_mask = cond == "treated"
        c_mask = cond == "control"

        n_t = int(t_mask.sum())
        n_c = int(c_mask.sum())

        if n_t < 2 or n_c < 2:
            raise ValueError("At least 2 samples are needed")

        # Calculate group means
        mt = m[:, t_mask].mean(axis=1)
        mc = m[:, c_mask].mean(axis=1)

        # Calculate sample variances
        vt = m[:, t_mask].var(axis=1, ddof=1)
        vc = m[:, c_mask].var(axis=1, ddof=1)

        # Calculate log2 fold change
        if self._scale == "log2":
            lfc = mt - mc
        else:
            if np.any(mt <= 0) or np.any(mc <= 0):
                raise ValueError("Group means must be positive")
            lfc = np.log2(mt / mc)

        # Calculate Welch t-statistic
        den = np.sqrt(vt / n_t + vc / n_c)
        difference = mt - mc

        t = np.zeros_like(difference, dtype=float)
        np.divide(difference, den, out=t, where=den != 0)

        # Create ranking table
        out = pd.DataFrame({
            "gene": self.genes,
            "mean_treated": mt,
            "mean_control": mc,
            "log2_fold_change": lfc,
            "t_stat": t
        })

        # Sort by absolute t-statistic, then gene name
        out["_abs"] = out["t_stat"].abs()
        out = out.sort_values(
            ["_abs", "gene"],
            ascending=[False, True]
        ).drop(columns="_abs")

        out = out.reset_index(drop=True)
        out.insert(0, "rank", range(1, len(out) + 1))

        if top_n is not None:
            out = out.head(top_n).reset_index(drop=True)

        return out

    def to_csv(self, path) -> Path:
        """Write the table to a CSV file (no index column); parent folders are created."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self._table.to_csv(path, index=False)
        return path


def counts_to_dataset(counts: pd.DataFrame) -> ExpressionDataset:
    """Turn a genes x samples count table (first column 'gene') into a raw ExpressionDataset.

    The first half of the sample columns are 'control', the second half 'treated'.

    Raises:
        ValueError: if the 'gene' column is missing or a gene name does not start with GENE_PREFIX.
    """
    if "gene" not in counts.columns:
        raise ValueError("counts table has no 'gene' column")

    gene_list = counts["gene"].astype(str).tolist()
    if not all(gene.startswith(GENE_PREFIX) for gene in gene_list):
        raise ValueError("all gene names must start with 'gene_'")

    sample_columns = counts.columns[1:]
    num_samples = len(sample_columns)
    num_control = num_samples // 2

    conditions = ["control"] * num_control + ["treated"] * (num_samples - num_control)
    values = counts[sample_columns].to_numpy(dtype=float).T

    table = pd.DataFrame(values, columns=gene_list)
    table.insert(0, "sample", sample_columns)
    table.insert(1, "condition", conditions)

    return ExpressionDataset(table, scale="raw")


def export_ranking(ranking: pd.DataFrame, path, decimals: int = 4) -> Path:
    """Write a ranking table to CSV: numbers rounded to `decimals`, no index, parents created."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ranking.round(decimals).to_csv(path, index=False)
    return path


def load_params(path) -> dict:
    """Read the group parameters (data/params.json) into a dict."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def main(argv: list[str] | None = None) -> int:
    """Command line: python src/a2_expression.py DATA_DIR OUT_DIR."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) != CLI_ARGUMENTS:
        print("usage: python src/a2_expression.py data results")
        return 2
    data, out = Path(args[0]), Path(args[1])
    params = load_params(data / "params.json")

    dataset = ExpressionDataset.from_raw(pd.read_csv(data / "expression_raw.csv"))
    dataset.to_csv(out / "cleaned_expression.csv")
    metadata = pd.read_csv(data / "sample_metadata.csv")
    summary = dataset.group_summary("condition")
    summary.round(4).to_csv(out / "group_summary.csv", index=False)
    by_batch = dataset.group_summary("batch", metadata)
    by_batch.round(4).to_csv(out / "group_summary_batch.csv", index=False)
    export_ranking(dataset.rank_genes(params["top_n"]), out / "ranking_expression.csv")

    counts = counts_to_dataset(pd.read_csv(data / "counts_matrix.csv"))
    kept = counts.filter_genes(params["min_cpm"], params["min_samples"])
    logged = kept.cpm().log2(params["pseudocount"])
    export_ranking(logged.rank_genes(params["top_n"]), out / "ranking_counts.csv")
    logged.zscore().to_csv(out / "counts_zscore.csv")

    print("cleaning log:", dataset.cleaning_log)
    print(f"genes kept after the CPM filter: {len(kept.genes)} of {len(counts.genes)}")
    print(dataset)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
