import numpy as np
import pandas as pd
import pytest

from a2_expression import (
    ExpressionDataset,
    clean_expression,
    counts_to_dataset,
    export_ranking,
    gene_columns,
)


def _four_sample_ds():
    """Two controls, two treated — the shape every test below uses."""
    return ExpressionDataset(pd.DataFrame({
        "sample": ["S1", "S2", "S3", "S4"],
        "condition": ["control", "control", "treated", "treated"],
        "gene_A": [1.0, 2.0, 3.0, 4.0],
        "gene_B": [4.0, 3.0, 2.0, 9.0],
    }))


# tests for with_metadata
def test_metadata_rejects_missing_sample_column():
    ds = ExpressionDataset(pd.DataFrame({
        "sample": ["S1"], "condition": ["control"], "gene_A": [1.0],
    }))
    metadata = pd.DataFrame({"batch": ["B1"]})
    with pytest.raises(ValueError):
        ds.with_metadata(metadata)


def test_metadata_duplicate_sample():
    ds = ExpressionDataset(pd.DataFrame({
        "sample": ["S1"], "condition": ["control"], "gene_A": [1.0],
    }))
    bad_metadata = pd.DataFrame({
        "sample": ["S1", "S1"], "batch": ["B1", "B2"],
    })
    with pytest.raises(ValueError):
        ds.with_metadata(bad_metadata)


def test_metadata_missing_dataset_sample():
    ds = ExpressionDataset(pd.DataFrame({
        "sample": ["S1", "S2"],
        "condition": ["control", "treated"],
        "gene_A": [1.0, 2.0],
    }))
    metadata = pd.DataFrame({"sample": ["S1"], "batch": ["B1"]})
    with pytest.raises(ValueError):
        ds.with_metadata(metadata)


# tests for group_summary
def test_group_summary_by_condition():
    ds = _four_sample_ds()
    summary = ds.group_summary()

    assert list(summary.columns) == [
        "condition",
        "gene_A_mean", "gene_A_std", "gene_A_count",
        "gene_B_mean", "gene_B_std", "gene_B_count",
    ]
    assert list(summary["condition"]) == ["control", "treated"]

    control = summary[summary["condition"] == "control"].iloc[0]
    treated = summary[summary["condition"] == "treated"].iloc[0]

    assert control["gene_A_mean"] == pytest.approx(1.5)
    assert control["gene_A_std"] == pytest.approx(np.sqrt(0.5))   # ddof=1
    assert control["gene_A_count"] == 2
    assert control["gene_B_mean"] == pytest.approx(3.5)
    assert treated["gene_A_mean"] == pytest.approx(3.5)
    assert treated["gene_B_mean"] == pytest.approx(5.5)


def test_group_summary_by_metadata_batch():
    ds = _four_sample_ds()
    metadata = pd.DataFrame({
        "sample": ["S1", "S2", "S3", "S4"],
        "batch": ["B1", "B2", "B1", "B2"],
    })
    summary = ds.group_summary(by="batch", metadata=metadata)
    assert list(summary["batch"]) == ["B1", "B2"]
    b1 = summary[summary["batch"] == "B1"].iloc[0]
    b2 = summary[summary["batch"] == "B2"].iloc[0]
    assert b1["gene_A_mean"] == pytest.approx(2.0)   # S1 (1) + S3 (3)
    assert b2["gene_A_mean"] == pytest.approx(3.0)   # S2 (2) + S4 (4)


# tests for filter_genes
def test_filter_genes_invalid_min_sample_raises():
    ds = _four_sample_ds()
    with pytest.raises(ValueError):
        ds.filter_genes(min_cpm=1000, min_samples=5)


def test_filter_genes_keeps_expected_gene():
    ds = ExpressionDataset(pd.DataFrame({
        "sample": ["S1", "S2", "S3", "S4"],
        "condition": ["control", "control", "treated", "treated"],
        "gene_A": [100.0, 100.0, 100.0, 100.0],
        "gene_B": [1.0, 1.0, 1.0, 1.0],
    }))
    kept = ds.filter_genes(min_cpm=100_000, min_samples=4)
    assert kept.genes == ["gene_A"]
    assert kept.scale == "raw"
    assert kept.matrix().tolist() == [[100.0, 100.0, 100.0, 100.0]]


def test_filter_genes_does_not_modify_original():
    ds = ExpressionDataset(pd.DataFrame({
        "sample": ["S1", "S2", "S3", "S4"],
        "condition": ["control", "control", "treated", "treated"],
        "gene_A": [100.0, 100.0, 100.0, 100.0],
        "gene_B": [1.0, 1.0, 1.0, 1.0],
    }))
    before = ds.table.copy(deep=True)
    ds.filter_genes(min_cpm=100_000, min_samples=4)
    assert ds.table.equals(before)


# tests for counts_to_dataset
def test_counts_to_dataset_builds_expected_table():
    counts = pd.DataFrame({
        "gene": ["gene_01", "gene_02"],
        "S01": [10, 30], "S02": [20, 40],
        "S03": [30, 50], "S04": [40, 60],
    })
    ds = counts_to_dataset(counts)
    assert ds.samples == ["S01", "S02", "S03", "S04"]
    assert ds.genes == ["gene_01", "gene_02"]
    assert ds.scale == "raw"
    assert list(ds.table["condition"]) == [
        "control", "control", "treated", "treated",
    ]


def test_counts_to_dataset_rejects_bad_gene_name():
    counts = pd.DataFrame({
        "gene": ["gene_01", "BAD_NAME"],
        "S01": [1, 2], "S02": [3, 4],
    })
    with pytest.raises(ValueError):
        counts_to_dataset(counts)


# --- Member 1 tests: gene_columns and clean_expression ---
def test_gene_columns_returns_prefixed_in_order():
    df = pd.DataFrame({"sample": ["S1"], "gene_B": [1], "other": [2], "gene_A": [3]})
    assert gene_columns(df) == ["gene_B", "gene_A"]


def test_clean_expression_rules_and_log():
    raw = pd.DataFrame(
        {
            "sample": [" s1 ", "S1", "s2", "s3", "s4"],
            "condition": ["Treated", "TREATED", "control ", "unknown", "control"],
            "gene_A": ["NA", 4.0, 6.0, 8.0, -2.0],
            "gene_B": [2.0, 3.0, np.nan, 5.0, 1.0],
        }
    )
    raw_before = raw.copy()
    cleaned, log = clean_expression(raw)

    # Original input must never be modified
    assert raw.equals(raw_before)
    assert list(cleaned["sample"]) == ["S1", "S2"]
    assert list(cleaned["condition"]) == ["treated", "control"]
    # Missing gene_B in S2 filled with median of remaining rows (3.0)
    assert cleaned.loc[cleaned["sample"] == "S2", "gene_B"].iloc[0] == 3.0
    assert log == {
        "rows_in": 5,
        "rows_out": 2,
        "duplicates_removed": 1,
        "invalid_removed": 2,
        "missing_filled": 1,
    }


# --- Member 1 tests: ExpressionDataset validation and immutability ---
def test_dataset_rejects_invalid_inputs():
    with pytest.raises(TypeError):
        ExpressionDataset("not_a_dataframe")

    base = _four_sample_ds().table
    with pytest.raises(ValueError):
        ExpressionDataset(base, scale="invalid")

    bad_neg = base.copy()
    bad_neg.loc[0, "gene_A"] = -1.0
    with pytest.raises(ValueError):
        ExpressionDataset(bad_neg, scale="raw")

    bad_dup = base.copy()
    bad_dup.loc[1, "sample"] = "S1"
    with pytest.raises(ValueError):
        ExpressionDataset(bad_dup)

    bad_missing = base.copy()
    bad_missing.loc[0, "gene_A"] = np.nan
    with pytest.raises(ValueError):
        ExpressionDataset(bad_missing)


def test_dataset_immutability_and_properties():
    df = _four_sample_ds().table
    ds = ExpressionDataset(df)

    # Mutating original input DataFrame must not affect dataset
    df.loc[0, "gene_A"] = 999.0
    assert ds.table.loc[0, "gene_A"] == 1.0

    # Mutating returned table or matrix must not affect dataset
    table_copy = ds.table
    table_copy.loc[0, "gene_A"] = 888.0
    assert ds.table.loc[0, "gene_A"] == 1.0

    mat = ds.matrix()
    mat[0, 0] = 777.0
    assert np.isclose(ds.matrix()[0, 0], 1.0)

    assert len(ds) == 4
    assert ds.samples == ["S1", "S2", "S3", "S4"]
    assert ds.genes == ["gene_A", "gene_B"]
    assert ds.scale == "raw"
    assert repr(ds) == "ExpressionDataset(samples=4, genes=2, scale='raw')"


# --- Member 1 tests: CSV export ---
def test_to_csv_and_export_ranking(tmp_path):
    ds = ExpressionDataset.from_raw(_four_sample_ds().table)
    csv_path = ds.to_csv(tmp_path / "nested" / "cleaned.csv")
    assert csv_path.exists()
    loaded = pd.read_csv(csv_path)
    assert list(loaded.columns) == ["sample", "condition", "gene_A", "gene_B"]

    ranking = pd.DataFrame({"rank": [1], "gene": ["gene_A"], "t_stat": [2.34567]})
    rank_path = export_ranking(ranking, tmp_path / "nested" / "rank.csv", decimals=2)
    written = pd.read_csv(rank_path)
    assert written.loc[0, "t_stat"] == 2.35

# --- Member 3 tests: hand-calculated gene ranking ---
def test_rank_genes_hand_calculation():
    """Check log2 fold change and Welch t-statistic by hand."""

    table = pd.DataFrame({
        "sample": ["S1", "S2", "S3", "S4"],
        "condition": ["control", "control", "treated", "treated"],
        "gene_A": [2.0, 4.0, 6.0, 8.0],
    })

    ds = ExpressionDataset(table)
    ranking = ds.rank_genes()

    result = ranking.iloc[0]

    # Check group means
    assert result["mean_control"] == pytest.approx(3.0)
    assert result["mean_treated"] == pytest.approx(7.0)

    # Check log2 fold change
    assert result["log2_fold_change"] == pytest.approx(
        1.222392421336448
    )

    # Check Welch's t-statistic
    assert result["t_stat"] == pytest.approx(2.8284271247461903)

    # Check ranking information
    assert result["gene"] == "gene_A"
    assert result["rank"] == 1
