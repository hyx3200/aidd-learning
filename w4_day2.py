import numpy as np
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)

def smiles_to_fp(smiles: str) -> np.ndarray:
    """单个 SMILES → 2048 维 int8 向量。"""
    # TODO 2.1-1：MolFromSmiles → GetFingerprint → 预分配 int8 数组 → ConvertToNumpyArray → return arr
    mol = Chem.MolFromSmiles(smiles)
    fp = gen.GetFingerprint(mol)

    arr = np.zeros((2048,), dtype=np.int8)   # 先分配
    DataStructs.ConvertToNumpyArray(fp, arr)  # 填进去，不接返回值
    return arr

import pandas as pd

TARGET = "measured log solubility in mols per litre"

def build_xy(df: pd.DataFrame):
    """DataFrame → (X, y)。X 为 int8 指纹矩阵，y 为 float 标签。"""
    # TODO 2.2-1：预分配 X → 循环填行 → to_numpy 取 y → return X, y
    X = np.zeros((len(df), 2048), dtype=np.int8)
    for i, smi in enumerate(df["smiles_std"]):
        X[i] = smiles_to_fp(smi)     # 整行赋值
    y = df[TARGET].to_numpy(dtype=float)
    return X, y


if __name__ == "__main__":
    train = pd.read_csv("data/esol_train.csv")
    X, y = build_xy(train)
    print("X.shape:", X.shape)
    print("X.dtype:", X.dtype)
    print("y.shape:", y.shape)
    print("X 内存:", round(X.nbytes / 1e6, 2), "MB")

from sklearn.ensemble import RandomForestRegressor

if __name__ == "__main__":
    train = pd.read_csv("data/esol_train.csv")
    test = pd.read_csv("data/esol_test.csv")

    X_train, y_train = build_xy(train)
    X_test, y_test = build_xy(test)

    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    # TODO 2.3-1：fit(X_train, y_train)
    # TODO 2.3-2：predict(X_test)，打印前 5 个预测值与真实值
    model.fit(X_train, y_train)      # 训练，返回模型自身
    pred = model.predict(X_test)     # 预测，返回一维数组
    for i in range(5):
        print(f"预测 {pred[i]:6.2f} | 真实 {y_test[i]:6.2f}")