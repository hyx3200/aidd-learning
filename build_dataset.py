"""从 ChEMBL 获取分子数据，计算 Morgan 指纹，保存为 CSV。
用法: python build_dataset.py
产出: chembl_dataset.csv (smiles + 描述符), chembl_fingerprints.csv (2048位指纹)
"""
import time
from urllib.parse import urljoin

import numpy as np
import requests
import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem, DataStructs, Descriptors
from tqdm import tqdm

BASE = "https://www.ebi.ac.uk/chembl/api/data"
TARGET_COUNT = 10000


def fetch_molecules(limit_total: int) -> pd.DataFrame:
    """分页拉取已通过结构确认的分子"""
    url = f"{BASE}/molecule.json"
    params = {"molecule_type": "Small molecule", "limit": 1000}
    rows, seen = [], set()
    page = 0
    while url and len(rows) < limit_total:
        resp = requests.get(url, params=params, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        for m in data["molecules"]:
            struct = m.get("molecule_structures")
            if not struct:
                continue
            smi = struct.get("canonical_smiles")
            if not smi or smi in seen:
                continue
            seen.add(smi)
            rows.append({
                "chembl_id": m.get("molecule_chembl_id") or m.get("chembl_id", "N/A"),
                "smiles": smi,
            })
            if len(rows) >= limit_total:
                break
        # 翻页：next 是相对路径，必须用 urljoin 拼成完整 URL
        next_url = data["page_meta"]["next"]
        url = urljoin(BASE, next_url) if next_url else None
        params = None  # next 里已含分页参数
        page += 1
        print(f"第 {page} 页完成，已获取 {len(rows)} 条...")
        time.sleep(0.2)
    return pd.DataFrame(rows[:limit_total])


def morgan_fp(smiles: str, radius=2, nbits=2048):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=nbits)
    arr = np.zeros((nbits,), dtype=np.int8)
    DataStructs.ConvertToNumpyArray(fp, arr)
    return arr


if __name__ == "__main__":
    print("== 1. 从 ChEMBL 拉取数据 ==")
    df = fetch_molecules(TARGET_COUNT)
    print(f"拉取完成: {len(df)} 条")

    print("== 2. RDKit 清洗（解析失败的剔除）==")
    df["mol"] = df["smiles"].apply(Chem.MolFromSmiles)
    n_bad = df["mol"].isna().sum()
    df = df.dropna(subset=["mol"]).reset_index(drop=True)
    print(f"剔除无效 SMILES: {n_bad} 条, 剩余 {len(df)} 条")

    print("== 3. 计算描述符 ==")
    df["mw"] = df["mol"].apply(Descriptors.MolWt)
    df["logp"] = df["mol"].apply(Descriptors.MolLogP)
    df["hbd"] = df["mol"].apply(Descriptors.NumHDonors)
    df["hba"] = df["mol"].apply(Descriptors.NumHAcceptors)

    print("== 4. 计算 Morgan 指纹 ==")
    fp_rows = []
    for smi in tqdm(df["smiles"]):
        fp_rows.append(morgan_fp(smi))
    fp_df = pd.DataFrame(fp_rows, columns=[f"fp_{i}" for i in range(2048)])

    print("== 5. 保存 CSV ==")
    out_main = df[["chembl_id", "smiles", "mw", "logp", "hbd", "hba"]]
    out_main.to_csv("chembl_dataset.csv", index=False)
    fp_df.insert(0, "chembl_id", df["chembl_id"].values)
    fp_df.to_csv("chembl_fingerprints.csv", index=False)
    print(f"完成! chembl_dataset.csv ({len(out_main)} 行), "
          f"chembl_fingerprints.csv ({fp_df.shape})")
