"""分子特征化：SMILES → Morgan 指纹矩阵。"""

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

from aidd.descriptors import build_descriptors

FP_SIZE = 2048
RADIUS = 2
TARGET = "measured log solubility in mols per litre"

_gen = rdFingerprintGenerator.GetMorganGenerator(radius=RADIUS, fpSize=FP_SIZE)


def smiles_to_fp(smiles: str) -> np.ndarray | None:
    """单个 SMILES → FP_SIZE 维 int8 向量；解析失败或空分子返回 None。"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        return None

    arr = np.zeros((FP_SIZE,), dtype=np.int8)
    DataStructs.ConvertToNumpyArray(_gen.GetFingerprint(mol), arr)
    return arr


def build_features(df: pd.DataFrame, col: str = "smiles_std") -> tuple[np.ndarray, np.ndarray]:
    """DataFrame → (X, y)。X 形状 (n, FP_SIZE) int8，y 为一维 float。"""
    fps, ys = [], []
    for smi, y in zip(df[col], df[TARGET]):
        v = smiles_to_fp(smi)
        if v is not None:
            fps.append(v)
            ys.append(float(y))
    X = np.vstack(fps).astype(np.int8) if fps else np.empty((0, FP_SIZE), dtype=np.int8)
    return X, np.array(ys, dtype=float)


# ---------- Day 4b：统一入口，一条命令切换三种方案 ----------

SCHEME_CHOICES = ("fp", "desc", "both")


def build_matrix(
    df: pd.DataFrame, features: str = "both", col: str = "smiles_std"
) -> tuple[np.ndarray, np.ndarray]:
    """按方案构造特征矩阵，三种方案返回的样本顺序严格一致。

    features:
      "fp"   → 仅 Morgan 指纹      (n, FP_SIZE)      int8
      "desc" → 仅 12 个描述符       (n, 12)           float64
      "both" → 指纹与描述符按列拼接  (n, FP_SIZE + 12) float64
    """
    # TODO 4b-1：校验 features 取值
    valid = ("fp", "desc", "both")
    if features not in valid:
        raise ValueError(f"features 必须是 {valid} 之一，收到 {features!r}")

    # TODO 4b-2：三个分支
    if features == "fp":
        return build_features(df, col)

    if features == "desc":
        return build_descriptors(df, col)

    # features == "both"
    Xf, y_f = build_features(df, col)
    Xd, y_d = build_descriptors(df, col)

    if not np.array_equal(y_f, y_d):
        raise ValueError(
            "指纹与描述符丢弃的样本不一致，无法拼接："
            f"len(y_f)={len(y_f)}, len(y_d)={len(y_d)}"
        )

    return np.hstack([Xf, Xd]), y_f

