import pandas as pd

URL = "https://raw.githubusercontent.com/deepchem/deepchem/master/datasets/delaney-processed.csv"

# TODO 1.1-1：pd.read_csv(URL) 读入，打印 shape 和列名
# TODO 1.1-2：保存到 data/esol_raw.csv（index=False）
df = pd.read_csv(URL)
print(df.shape,df.columns)
df.to_csv("data/esol_raw.csv",index=False)

y = df["measured log solubility in mols per litre"]
print(y.describe())

from aidd.data_utils import clean_smiles, dedup

# TODO 1.3-1：clean_smiles(df) → dedup(...)，每步打印行数
df = pd.read_csv("data/esol_raw.csv")
print("清洗前:", len(df))
df = clean_smiles(df)
print("标准化后:", len(df))
df = dedup(df)
print("去重后:", len(df))
df.to_csv("data/esol_clean.csv", index=False)

from sklearn.model_selection import train_test_split

train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)
print("训练集:", len(train_df))
print("测试集:", len(test_df))
train_df.to_csv("data/esol_train.csv", index=False)
test_df.to_csv("data/esol_test.csv", index=False)
