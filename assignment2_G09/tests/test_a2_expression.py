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
