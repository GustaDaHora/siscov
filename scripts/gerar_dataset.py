"""
Gera o dataset de pares de disciplinas para o sistema de covalidação da UNEMAT.

Fontes principais:
- PPC CC UNEMAT (Res. 028/2021-CONEPE)
- PPC CC UFMT
- PPC EC UFMT
- PPC ES UFR

O arquivo reúne:
- dados dos pares de disciplinas;
- ementas reais;
- regras institucionais básicas;
- validações e estatísticas do dataset final.

Campos principais:
- disciplina_origem / ies_origem
- disciplina_destino / ies_destino
- ementa_origem / ementa_destino
- carga_horaria_origem / carga_horaria_destino
- nota_origem
- ano_conclusao
- area_origem / area_destino
- credenciado_mec
- equivalente
- motivo
"""

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from datetime import date
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.pares import pares

HOJE = date.today().isoformat()

# PARÂMETROS INSTITUCIONAIS (parametrizáveis conforme RQ-NORM-05)
PROPORCAO_CARGA_MINIMA = 0.75   # threshold mínimo CH_origem / CH_destino
NOTA_MINIMA            = 5.0    # nota mínima aceita (algumas IES exigem 7.0)
PRAZO_MAXIMO_ANOS      = 10     # anos máximos desde a conclusão da disciplina

# GERAÇÃO DO DATAFRAME E CÁLCULOS AUTOMÁTICOS
df = pd.DataFrame(pares)
df.insert(0, "id", range(1, len(df) + 1))

# Proporção de carga horária (RQ-NORM-01)
df["proporcao_carga"] = (
    df["carga_horaria_origem"] / df["carga_horaria_destino"]
).round(2)

# Anos desde a conclusão (RQ-NORM-05)
ano_atual = date.today().year
df["anos_desde_conclusao"] = ano_atual - df["ano_conclusao"]

# Flags de alerta automáticas
df["alerta_carga"] = (df["proporcao_carga"] < PROPORCAO_CARGA_MINIMA).astype(int)
df["alerta_prazo"] = (df["anos_desde_conclusao"] > PRAZO_MAXIMO_ANOS).astype(int)
df["alerta_nota"]  = (df["nota_origem"] < NOTA_MINIMA).astype(int)
df["alerta_mec"]   = (df["credenciado_mec"] == 0).astype(int)

# FASE 2: Rótulo de conteúdo isolado
# Se foi aprovado, o conteúdo é equivalente (1).
# Se foi reprovado, verificamos se foi apenas por bloqueio normativo (ex: MEC).
df["equivalencia_conteudo"] = df["equivalente"]
# Casos onde o motivo explícito é um bloqueio normativo mas o texto cobria o conteúdo:
mask_bloqueio = (df["equivalente"] == 0) & (df["motivo"].str.contains("BLOQUEADO|Independente do conteúdo", case=False, regex=True))
df.loc[mask_bloqueio, "equivalencia_conteudo"] = 1

# VALIDAÇÕES
areas_validas = {"PROG", "MAT", "BD", "SI", "ENG", "IA", "HUM", "HW", "CG", "OPT"}

assert df["area_origem"].isin(areas_validas).all(),    "Área de origem inválida!"
assert df["area_destino"].isin(areas_validas).all(),   "Área de destino inválida!"
assert df["equivalente"].isin([0, 1]).all(),           "Campo equivalente deve ser 0 ou 1!"
assert df["credenciado_mec"].isin([0, 1]).all(),       "credenciado_mec deve ser 0 ou 1!"
assert (df["carga_horaria_origem"] > 0).all(),         "Carga horária de origem inválida!"
assert (df["carga_horaria_destino"] > 0).all(),        "Carga horária de destino inválida!"
assert df["ementa_origem"].str.strip().ne("").all(),   "Ementa de origem vazia!"
assert df["ementa_destino"].str.strip().ne("").all(),  "Ementa de destino vazia!"
assert df["motivo"].str.strip().ne("").all(),          "Campo motivo vazio!"

# ESTATÍSTICAS
total        = len(df)
equivalentes = df["equivalente"].sum()
nao_equiv    = total - equivalentes
ies_unicas   = df["ies_origem"].nunique()

print("=" * 60)
print("Dataset gerado com sucesso!")
print("=" * 60)
print(f"  Total de pares:             {total}")
print(f"  Equivalentes  (label=1):    {equivalentes} ({equivalentes/total*100:.0f}%)")
print(f"  Não equiv.    (label=0):    {nao_equiv} ({nao_equiv/total*100:.0f}%)")
print(f"  IES de origem:              {ies_unicas} ({', '.join(sorted(df['ies_origem'].unique()))})")
print(f"  IES de destino:             {', '.join(sorted(df['ies_destino'].unique()))}")
print(f"  Áreas cobertas (origem):    {', '.join(sorted(df['area_origem'].unique()))}")
print()
print("Alertas automáticos:")
print(f"  Carga insuficiente (<75%):  {df['alerta_carga'].sum()} par(es)")
print(f"  Prazo vencido (>{PRAZO_MAXIMO_ANOS} anos):    {df['alerta_prazo'].sum()} par(es)")
print(f"  MEC não credenciado:        {df['alerta_mec'].sum()} par(es)")
print()

# SPLIT TREINO/TESTE — Isolamento de grupos por disciplina_destino
# Garante que nenhuma disciplina de destino aparece simultaneamente no treino
# e no teste, evitando vazamento de dados (data leakage) por ementas repetidas.
print("Separando dataset em Treino/Teste com isolamento de grupos...")
gss = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=42)
train_idx, test_idx = next(gss.split(df, groups=df["disciplina_destino"]))

df_train = df.iloc[train_idx].copy()
df_test = df.iloc[test_idx].copy()

train_groups = set(df_train["disciplina_destino"].unique())
test_groups = set(df_test["disciplina_destino"].unique())
assert train_groups.isdisjoint(test_groups), "ERRO: Vazamento de grupos entre treino e teste!"

print(f"  Treino: {len(df_train)} pares  ({int(df_train['equivalente'].sum())} equiv / {int((df_train['equivalente']==0).sum())} não-equiv)")
print(f"  Teste:  {len(df_test)} pares  ({int(df_test['equivalente'].sum())} equiv / {int((df_test['equivalente']==0).sum())} não-equiv)")
print(f"  Grupos treino: {len(train_groups)} disciplinas destino")
print(f"  Grupos teste:  {len(test_groups)} disciplinas destino")
print(f"  Interseção:    {len(train_groups & test_groups)} (deve ser 0)")
print()

# EXPORTAR
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
output_dir = os.path.join(base_dir, "data", "processed")
os.makedirs(output_dir, exist_ok=True)

OUTPUT = os.path.join(output_dir, "dataset_pares.csv")
TRAIN_OUTPUT = os.path.join(output_dir, "dataset_pares_train.csv")
TEST_OUTPUT = os.path.join(output_dir, "dataset_pares_test.csv")

df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
df_train.to_csv(TRAIN_OUTPUT, index=False, encoding="utf-8-sig")
df_test.to_csv(TEST_OUTPUT, index=False, encoding="utf-8-sig")

print(f"Arquivos salvos:")
print(f"  Completo: {OUTPUT}")
print(f"  Treino:   {TRAIN_OUTPUT}")
print(f"  Teste:    {TEST_OUTPUT}")
print(f"Colunas: {list(df.columns)}")
