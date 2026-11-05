from rdkit import Chem
from rdkit.Chem import Draw, Descriptors
import os

# 5 个常见药物的 SMILES
drugs = {
    "阿司匹林": "CC(=O)Oc1ccccc1C(=O)O",
    "咖啡因":   "Cn1c(=O)c2c(ncn2C)n(C)c1=O",
    "布洛芬":   "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
    "对乙酰氨基酚": "CC(=O)NC1=CC=C(O)C=C1",
    "青霉素":   "CC1(C(N2C(S1)C(C2=O)NC(=O)C(=NOC)C3=CC=CC=C3)C(=O)O)C",
}

output_dir = "molecules"
os.makedirs(output_dir, exist_ok=True)

for name, smi in drugs.items():
    mol = Chem.MolFromSmiles(smi)
    if mol is None:
        print(f"⚠️ {name}: SMILES 解析失败，跳过")
        continue

    # 打印信息
    print(f"✓ {name}")
    print(f"   原子数: {mol.GetNumAtoms()}, 键数: {mol.GetNumBonds()}")
    print(f"   分子量: {Descriptors.MolWt(mol):.2f}")

    # 可视化保存
    img = Draw.MolToImage(mol, size=(250, 250))
    img.save(f"{output_dir}/{name}.png")

print(f"\n所有分子图已保存到 {output_dir}/")