from rdkit import Chem
from rdkit.Chem import Draw, Descriptors

# 阿司匹林的 SMILES
smiles = "CC(=O)Oc1ccccc1C(=O)O"
mol = Chem.MolFromSmiles(smiles)

# 打印基本信息
print(f"原子数: {mol.GetNumAtoms()}")
print(f"键数: {mol.GetNumBonds()}")
print(f"SMILES: {Chem.MolToSmiles(mol)}")
print(f"分子量: {Descriptors.MolWt(mol):.2f}")

# 画出分子结构并保存
img = Draw.MolToImage(mol, size=(300, 300))
img.save("aspirin.png")
print("分子结构图已保存为 aspirin.png")
