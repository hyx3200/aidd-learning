import pandas as pd

from aidd.data_utils import load_csv, save_csv, clean_smiles, dedup


def test_load_save_roundtrip(tmp_path):
    """存了再读，列和行数不变。"""
    df = pd.DataFrame({
        "chembl_id": ["CHEMBL1", "CHEMBL2"],
        "smiles": ["CCO", "CCO.Cl"],
        "mw": [46.07, 80.51],
    })
    path = tmp_path / "roundtrip.csv"
    save_csv(df, str(path))
    loaded = load_csv(str(path))
    assert list(loaded.columns) == list(df.columns)
    assert len(loaded) == len(df)


def test_clean_smiles_does_not_mutate():
    """调用后原表不应多出 smiles_std 列。"""
    df = pd.DataFrame({"smiles": ["CCO", "CCO.Cl"]})
    cleaned = clean_smiles(df)
    assert "smiles_std" not in df.columns
    assert "smiles_std" in cleaned.columns


def test_dedup_removes_duplicates():
    """重复的标准化 SMILES 只保留一条。"""
    df = pd.DataFrame({"smiles_std": ["CCO", "CCO", "CCC"]})
    deduped = dedup(df)
    assert len(deduped) == 2
