from rdkit import Chem
from rdkit.Chem import AllChem, Draw
import os

drugs = {
    "阿司匹林": "CC(=O)Oc1ccccc1C(=O)O",
    "咖啡因":   "Cn1c(=O)c2c(ncn2C)n(C)c1=O",
    "布洛芬":   "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
}

# RDKit 的 SDWriter 不支持中文文件名，SDF 用英文名保存
sdf_names = {
    "阿司匹林": "aspirin",
    "咖啡因":   "caffeine",
    "布洛芬":   "ibuprofen",
}

output_dir = "molecules"
os.makedirs(output_dir, exist_ok=True)

for name, smi in drugs.items():
    mol = Chem.MolFromSmiles(smi)
    if mol is None:
        print(f"⚠️ {name}: 跳过")
        continue

    mol = Chem.AddHs(mol)                       # 加氢
    result = AllChem.EmbedMolecule(mol, randomSeed=42)  # 生成 3D 构象
    if result == -1:
        print(f"⚠️ {name}: 构象生成失败")
        continue

    AllChem.MMFFOptimizeMolecule(mol)          # 力场优化

    # 保存 2D 图（构象优化后的）
    img = Draw.MolToImage(mol, size=(250, 250))
    img.save(f"{output_dir}/{name}_3D.png")

    # 保存 SDF（3D 坐标）
    writer = Chem.SDWriter(f"{output_dir}/{sdf_names[name]}.sdf")
    writer.write(mol)
    writer.close()

    print(f"✓ {name}: 3D 构象已生成并保存")

print(f"\n产物在 {output_dir}/") 
#由于此内容已在笔记本完成过，所以不在重复，直接复制了conformer.py