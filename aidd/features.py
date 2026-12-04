"""分子特征化：SMILES → Morgan 指纹矩阵。"""

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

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
