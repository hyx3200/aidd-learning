"""分子描述符特征：SMILES → 可解释的连续描述符矩阵。

与 features.py 的 Morgan 指纹互补：
- 指纹 = 高维稀疏 0/1（2048 位），适合树模型，不可解释
- 描述符 = 低维连续量（~12 维），尺度差异大，线性模型必须先缩放
"""

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors

TARGET = "measured log solubility in mols per litre"

# 名称 → 描述符函数，所有函数签名统一为 f(mol) -> float
# 顺序即输出矩阵的列顺序
DESCRIPTOR_FUNCS: dict[str, callable] = {
    "MolWt": Descriptors.MolWt,               # 分子量，~500
    "MolLogP": Descriptors.MolLogP,           # 脂水分配系数，~5
    "TPSA": Descriptors.TPSA,                 # 拓扑极性表面积，~150
    "NumHDonors": Descriptors.NumHDonors,     # 氢键供体数
    "NumHAcceptors": Descriptors.NumHAcceptors,  # 氢键受体数
    "NumRotatableBonds": Descriptors.NumRotatableBonds,  # 可旋转键数
    "RingCount": Descriptors.RingCount,       # 环数
    "NumAromaticRings": Descriptors.NumAromaticRings,    # 芳香环数
    "FractionCSP3": Descriptors.FractionCSP3,  # sp3 碳比例 0~1
    "NumHeteroatoms": Descriptors.NumHeteroatoms,  # 杂原子数
    "NumValenceElectrons": Descriptors.NumValenceElectrons,  # 价电子数
    "BalabanJ": Descriptors.BalabanJ,         # Balaban J 指数（可能出 nan）
}

DESCRIPTOR_NAMES = list(DESCRIPTOR_FUNCS.keys())


def descriptors_for_smiles(smiles: str) -> np.ndarray | None:
    """单个 SMILES → 描述符向量，形状 (len(DESCRIPTOR_FUNCS),) float64。

    解析失败或空分子（0 原子）返回 None。返回值保证无 nan/inf。
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        return None

    vals = [f(mol) for f in DESCRIPTOR_FUNCS.values()]
    arr = np.array(vals, dtype=np.float64)
    return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)


def build_descriptors(
    df: pd.DataFrame, col: str = "smiles_std"
) -> tuple[np.ndarray, np.ndarray]:
    """DataFrame → (X, y)。

    X 形状 (n, len(DESCRIPTOR_FUNCS)) float64，y 为一维 float。
    解析失败的行直接跳过（与 build_features 行为一致）。
    """
    rows, ys = [], []
    for smi, y in zip(df[col], df[TARGET]):
        v = descriptors_for_smiles(smi)
        if v is not None:
            rows.append(v)
            ys.append(float(y))

    n_desc = len(DESCRIPTOR_FUNCS)
    X = np.vstack(rows) if rows else np.empty((0, n_desc), dtype=np.float64)
    return X, np.array(ys, dtype=float)
