import pytest

from aidd.chem import standardize


@pytest.mark.parametrize("smiles,expected", [
    ("CC(=O)Oc1ccccc1C(=O)O.Cl", "CC(=O)Oc1ccccc1C(=O)O"),
    ("CC(=O)Oc1ccccc1C(=O)[O-].[Na+]", "CC(=O)Oc1ccccc1C(=O)O"),
])
def test_standardize_removes_salt(smiles, expected):
    """盐酸盐和钠盐都应归一到游离酸。"""
    assert standardize(smiles) == expected


def test_standardize_aromatic_normalization():
    """苯的 Kekulé 与芳香写法应输出相同。"""
    assert standardize("C1=CC=CC=C1") == standardize("c1ccccc1")


def test_standardize_invalid_returns_none():
    """无效输入返回 None，不抛异常。"""
    assert standardize("xxx") is None
