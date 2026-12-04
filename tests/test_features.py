import numpy as np
import pandas as pd
import pytest

from aidd.features import FP_SIZE, TARGET, build_features, smiles_to_fp


def test_smiles_to_fp_shape_and_dtype():
    """输出形状、dtype、取值只能是 0/1。"""
    fp = smiles_to_fp("CCO")
    assert fp.shape == (FP_SIZE,)
    assert fp.dtype == np.int8
    assert set(np.unique(fp).tolist()).issubset({0, 1})


@pytest.mark.parametrize("bad", ["xxx", "", "C(C", "C1CC", "Zz", "[Na+"])
def test_smiles_to_fp_invalid_returns_none(bad):
    """非法 SMILES 返回 None。"""
    assert smiles_to_fp(bad) is None


def test_build_features_skips_invalid_and_keeps_alignment():
    """跳过非法行时，X 与 y 行数仍一致、且严格配对。"""
    df = pd.DataFrame({
        "smiles_std": ["CCO", "xxx", "c1ccccc1"],
        TARGET: [-0.5, -1.0, -2.0],
    })
    X, y = build_features(df)

    assert X.shape == (2, FP_SIZE)
    assert X.dtype == np.int8
    assert y.shape == (2,)
    np.testing.assert_array_equal(y, np.array([-0.5, -2.0]))
    np.testing.assert_array_equal(X[0], smiles_to_fp("CCO"))
    np.testing.assert_array_equal(X[1], smiles_to_fp("c1ccccc1"))