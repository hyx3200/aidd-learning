from rdkit import Chem

# 用阿司匹林做示例
smiles = "CC(=O)Oc1ccccc1C(=O)O"
mol = Chem.MolFromSmiles(smiles)

# SMILES → InChI
inchi = Chem.MolToInchi(mol)
print(f"SMILES:  {Chem.MolToSmiles(mol)}")
print(f"InChI:   {inchi}")

# SMILES → InChIKey（数据库检索用）
inchikey = Chem.MolToInchiKey(mol)
print(f"InChIKey: {inchikey}")

# InChI → SMILES（反查验证）
mol2 = Chem.MolFromInchi(inchi)
print(f"反推 SMILES: {Chem.MolToSmiles(mol2)}")