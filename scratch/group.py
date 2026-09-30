import pandas as pd

df = pd.read_csv("data/processed/features_tree.csv")
print(len(df), df["equivalente"].value_counts().to_dict())
print("destinos únicos:", df["disciplina_destino"].nunique())
print("IES de origem únicas:", df["ies_origem"].nunique())
print(
    df.groupby("disciplina_destino")["equivalente"]
    .agg(["size", "mean"])
    .sort_values("size", ascending=False)
)