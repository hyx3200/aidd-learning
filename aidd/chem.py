from rdkit import Chem
from rdkit import RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

_lfc = rdMolStandardize.LargestFragmentChooser()
_uncharger = rdMolStandardize.Uncharger()

def standardize(smiles: str) -> str | None:
    """标准化 SMILES：清洗 → 去盐 → 去电荷 → canonical；无效输入返回 None。"""
    # TODO 4.2-1：从 w3_day2.py 搬四步
    # 提示：解析 → 判空 return None → Cleanup → _lfc.choose → _uncharger.uncharge → MolToSmiles
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = rdMolStandardize.Cleanup(mol)
    mol = _lfc.choose(mol)
    mol = _uncharger.uncharge(mol)
    return Chem.MolToSmiles(mol, canonical=True)

def is_valid(smiles: str) -> bool:
    """SMILES 能否被 RDKit 解析。"""
    # 提示：一行；解析失败时 MolFromSmiles 返回 None
    return Chem.MolFromSmiles(smiles) is not None