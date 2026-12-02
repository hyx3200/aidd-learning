"""分子特征化：SMILES → Morgan 指纹矩阵。"""

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

FP_SIZE = 2048
RADIUS = 2
TARGET = "measured log solubility in mols per litre"

_gen = rdFingerprintGenerator.GetMorganGenerator(radius=RADIUS, fpSize=FP_SIZE)

def smiles_to_fp(smiles: str) -> np.ndarray:
    """单个 SMILES → 2048 维 int8 向量。"""
    # TODO 2.1-1：MolFromSmiles → GetFingerprint → 预分配 int8 数组 → ConvertToNumpyArray → return arr
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    fp = _gen.GetFingerprint(mol)

    arr = np.zeros((2048,), dtype=np.int8)   # 先分配
    DataStructs.ConvertToNumpyArray(fp, arr)  # 填进去，不接返回值
    return arr

def build_features(df: pd.DataFrame, col: str = "smiles_std") -> tuple[np.ndarray, np.ndarray]:
    """DataFrame → (X, y)。X 形状 (n, FP_SIZE) int8，y 为一维 float。"""
    # TODO 4.1-2
    fps, ys = [], []
    for smi, y in zip(df[col], df[TARGET]):
        v = smiles_to_fp(smi)
        if v is not None:
            fps.append(v)
            ys.append(float(y))
    X = np.vstack(fps).astype(np.int8) if fps else np.empty((0, FP_SIZE), dtype=np.int8)
    return X, np.array(ys, dtype=float)
