"""W3 Day 2：化学数据标准化练习。

标准化顺序（不可调换）：
MolFromSmiles → Cleanup → LargestFragmentChooser → Uncharger → MolToSmiles(canonical)
"""

from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

_lfc = rdMolStandardize.LargestFragmentChooser()
_uncharger = rdMolStandardize.Uncharger()


def is_valid(smiles: str) -> bool:
    """SMILES 能否被 RDKit 解析。"""
    return Chem.MolFromSmiles(smiles) is not None


def standardize(smiles: str) -> str | None:
    """标准化 SMILES：清洗 → 去盐 → 去电荷 → canonical。无效输入返回 None。"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = rdMolStandardize.Cleanup(mol)
    mol = _lfc.choose(mol)
    mol = _uncharger.uncharge(mol)
    return Chem.MolToSmiles(mol, canonical=True)


def morgan_fp(smiles: str):
    """对原始 SMILES（不做标准化）生成 Morgan 指纹。"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    return gen.GetFingerprint(mol)


def tanimoto(smi_a: str, smi_b: str) -> float:
    """两个 SMILES 的 Morgan 指纹 Tanimoto 相似度。"""
    fp_a, fp_b = morgan_fp(smi_a), morgan_fp(smi_b)
    return DataStructs.TanimotoSimilarity(fp_a, fp_b)


# 基础 9 个用例
CASES = [
    ("阿司匹林 Kekulé 写法", "CC(=O)Oc1ccccc1C(=O)O"),
    ("阿司匹林盐酸盐", "CC(=O)Oc1ccccc1C(=O)O.Cl"),
    ("阿司匹林钠盐", "CC(=O)Oc1ccccc1C(=O)[O-].[Na+]"),
    ("苯 Kekulé 写法", "C1=CC=CC=C1"),
    ("苯 芳香写法", "c1ccccc1"),
    ("阿司匹林一水合物", "CC(=O)Oc1ccccc1C(=O)O.O"),
    ("食盐", "[Na+].[Cl-]"),
    ("甲胺盐酸盐", "C[NH3+].[Cl-]"),
    ("坏输入", "xxx"),
]

# 练习 2：补充 4 个用例
EXTRA_CASES = [
    ("水杨酸钾", "O=C([O-])c1ccccc1O.[K+]"),
    ("氯化铵", "[NH4+].[Cl-]"),
    ("双醋酸钙", "CC(=O)[O-].CC(=O)[O-].[Ca+2]"),
    ("吡啶 n 写法", "n1ccccc1"),
    ("吡啶 c 写法", "c1ccncc1"),
]


def main() -> None:
    print("== 练习 1：9 个基础用例 ==")
    for name, smi in CASES:
        print(f"{name:<16} {smi:<32} -> {standardize(smi)}")

    invalid = [smi for _, smi in CASES if not is_valid(smi)]
    print(f"\n无效条数：{len(invalid)} / {len(CASES)} -> {invalid}")

    print("\n== 练习 2：补充用例 ==")
    for name, smi in EXTRA_CASES:
        print(f"{name:<16} {smi:<32} -> {standardize(smi)}")

    print("\n== 练习 3：盐酸盐 vs 游离酸 的 Morgan 指纹相似度 ==")
    free_acid = "CC(=O)Oc1ccccc1C(=O)O"
    hcl_salt = "CC(=O)Oc1ccccc1C(=O)O.Cl"

    before = tanimoto(free_acid, hcl_salt)
    std_free = standardize(free_acid)
    std_salt = standardize(hcl_salt)
    after = tanimoto(std_free, std_salt)

    print(f"标准化前：Tanimoto = {before:.4f}")
    print(f"标准化后：Tanimoto = {after:.4f}")
    print(f"标准化后 SMILES 是否相同：{std_free == std_salt} ({std_free})")


if __name__ == "__main__":
    main()
