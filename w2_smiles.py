from rdkit import Chem

# 1. canonical SMILES：三种写法归一
variants = ["CCO", "OCC", "C(O)C"]
for smi in variants:
    mol = Chem.MolFromSmiles(smi)
    print(f"{smi:8s} -> canonical: {Chem.MolToSmiles(mol)}")
# 三个输出都应该是 CCO

# 2. 立体化学：L-乳酸 vs D-乳酸
l_lactic = Chem.MolFromSmiles("C[C@H](O)C(=O)O")
d_lactic = Chem.MolFromSmiles("C[C@@H](O)C(=O)O")
print("L:", Chem.MolToSmiles(l_lactic))
print("D:", Chem.MolToSmiles(d_lactic))
# 不带手性的写法会丢失信息：
plain = Chem.MolFromSmiles("CC(O)C(=O)O")
print("无手性:", Chem.MolToSmiles(plain))

# 3. 坏 SMILES 的防御性写法（本周最重要的习惯）
def safe_mol(smiles: str):
    """解析 SMILES，失败返回 None 并打印警告"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        print(f"[警告] 无法解析: {smiles}")
    return mol

bad = safe_mol("C(C(C")   # 括号不配对
good = safe_mol("c1ccccc1")  # 苯
print("good 原子数:", good.GetNumAtoms())