import pandas as pd

from .chem import standardize

def load_csv(path: str) -> pd.DataFrame:
    """读取 CSV。"""
    return pd.read_csv(path)

def save_csv(df: pd.DataFrame, path: str) -> None:
    """保存 CSV，不写行号。"""
    df.to_csv(path, index=False)

def clean_smiles(df: pd.DataFrame, col: str = "smiles") -> pd.DataFrame:
    """新增 smiles_std 列；不修改传入的 df。"""
    out = df.copy()
    out["smiles_std"] = out[col].map(standardize)
    return out

def dedup(df: pd.DataFrame, col: str = "smiles_std") -> pd.DataFrame:
    """按标准化 SMILES 去重并剔除空值；返回新表。"""
    out = df.dropna(subset=[col])
    out = out.drop_duplicates(subset=[col], keep="first")
    return out

def quality_report(df: pd.DataFrame) -> dict:
    """返回至少 6 项质量指标。"""
    return {
        "n_rows": len(df),
        "n_invalid": df["smiles_std"].isna().sum(),
        "n_unique": df["smiles_std"].nunique(),
        "n_duplicates": len(df) - df["smiles_std"].nunique(),
        "mw_mean": round(df["mw"].mean(), 2),
        "mw_max": df["mw"].max(),
        "logp_median": df["logp"].median(),
        "hbd_max": df["hbd"].max(),
    }