"""Executa a análise SBERT e pipeline completo — script de validação."""
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer, util
from sklearn.metrics import roc_auc_score, roc_curve

import os

csv_train = "data/processed/dataset_pares_train.csv"
csv_test = "data/processed/dataset_pares_test.csv"
if not os.path.exists(csv_train):
    csv_train = "../data/processed/dataset_pares_train.csv"
    csv_test = "../data/processed/dataset_pares_test.csv"

df_train = pd.read_csv(csv_train)
df_test = pd.read_csv(csv_test)
print(f"Dataset Treino: {len(df_train)} pares | Dataset Teste: {len(df_test)} pares")

print("\nCarregando modelo SBERT...")
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

def compute_sbert(df):
    df = df.copy()
    emb_o = model.encode(df["ementa_origem"].fillna("").tolist(), convert_to_tensor=True)
    emb_d = model.encode(df["ementa_destino"].fillna("").tolist(), convert_to_tensor=True)
    df["score_sbert"] = [float(util.cos_sim(emb_o[i], emb_d[i])) for i in range(len(df))]
    return df

df_train = compute_sbert(df_train)
df_test = compute_sbert(df_test)

eq_tr = df_train[df_train["equivalencia_conteudo"] == 1]["score_sbert"]
ne_tr = df_train[df_train["equivalencia_conteudo"] == 0]["score_sbert"]

print(f"\n{'='*60}")
print(f"ESTATISTICAS SBERT (TREINO - CALIBRAÇÃO)")
print(f"{'='*60}")
print(f"  Score medio Equiv:     {eq_tr.mean():.4f}")
print(f"  Score medio Nao-Equiv: {ne_tr.mean():.4f}")
print(f"  Score min Equiv:       {eq_tr.min():.4f}")
print(f"  Score max Nao-Equiv:   {ne_tr.max():.4f}")
print(f"  Separacao (min_eq - max_neq): {eq_tr.min() - ne_tr.max():.4f}")

auc_tr = roc_auc_score(df_train["equivalencia_conteudo"], df_train["score_sbert"])
fpr, tpr, thresholds = roc_curve(df_train["equivalencia_conteudo"], df_train["score_sbert"])
youden = tpr - fpr
opt_idx = np.argmax(youden)
print(f"\n  AUC-ROC SBERT (Treino): {auc_tr:.4f}")
print(f"  Threshold Youden: {thresholds[opt_idx]:.4f}")

# --- Calibração dos Thresholds SOMENTE NO TREINO ---
# Threshold alto: Precisao = 100% (ZERO FP) no Treino
best_alto, best_recall_alto = 1.0, 0.0
for t in np.arange(0.30, 0.99, 0.005):
    pp = df_train[df_train["score_sbert"] >= t]
    if len(pp) == 0: continue
    tp = (pp["equivalencia_conteudo"] == 1).sum()
    fp_count = len(pp) - tp
    if fp_count == 0 and tp > 0:
        recall = tp / (df_train["equivalencia_conteudo"] == 1).sum()
        if recall > best_recall_alto:
            best_alto, best_recall_alto = t, recall

# Threshold baixo: Specificidade >= 95% no Treino
best_baixo = float(thresholds[opt_idx])
for t in np.arange(0.05, 0.50, 0.01):
    pn = df_train[df_train["score_sbert"] < t]
    if len(pn) == 0:
        continue
    tn = (pn["equivalencia_conteudo"] == 0).sum()
    if tn / len(pn) >= 0.95:
        best_baixo = t
        break

TA = round(best_alto, 2)
TB = round(best_baixo, 2)

print(f"\n{'='*60}")
print(f"THRESHOLDS CALIBRADOS NO TREINO")
print(f"{'='*60}")
print(f"  Thresh ALTO  (aprovacao):  {TA}")
print(f"  Thresh BAIXO (rejeicao):   {TB}")
print(f"  Zona cinza: [{TB}, {TA})")

# --- Funções de Decisão ---
def dec_sbert(s):
    if s >= TA: return "APROVADO"
    if s < TB:  return "REPROVADO"
    return "MANUAL"

def pipeline(row):
    if row.get("alerta_mec", 0) == 1:   return "REP_NORM"
    if row.get("alerta_nota", 0) == 1:  return "REP_NORM"
    if row.get("alerta_carga", 0) == 1: return "REP_NORM"
    if row.get("alerta_prazo", 0) == 1: return "REP_NORM"
    s = row["score_sbert"]
    if s >= TA: return "APROVADO"
    if s < TB:  return "REPROVADO"
    return "MANUAL"

# =====================================================================
# AVALIAÇÃO CEGA NO TESTE
# =====================================================================
print(f"\n{'='*60}")
print(f"AVALIAÇÃO CEGA NO CONJUNTO DE TESTE ({len(df_test)} pares)")
print(f"{'='*60}")

auc_te = roc_auc_score(df_test["equivalencia_conteudo"], df_test["score_sbert"])
df_test["dec_sbert"] = df_test["score_sbert"].apply(dec_sbert)
df_test["pipe"] = df_test.apply(pipeline, axis=1)

c_test = df_test["dec_sbert"].value_counts()
cp_test = df_test["pipe"].value_counts()
total_te = len(df_test)

print("\nDecisões SBERT no Teste:")
for cat in ["APROVADO", "MANUAL", "REPROVADO"]:
    n = c_test.get(cat, 0)
    print(f"  {cat:<12} {n:>3} ({n/total_te*100:.0f}%)")

print("\nPipeline Completo no Teste:")
for cat in ["APROVADO", "MANUAL", "REPROVADO", "REP_NORM"]:
    n = cp_test.get(cat, 0)
    print(f"  {cat:<12} {n:>3} ({n/total_te*100:.0f}%)")

apr_te = df_test[df_test["pipe"] == "APROVADO"]
fp_te = (apr_te["equivalencia_conteudo"] == 0).sum()
print(f"\nFalsos Positivos no Teste: {fp_te}")
if fp_te == 0:
    print("  ZERO FP no Teste!")
else:
    print(f"  ALERTA: {fp_te} FP no Teste!")

print(f"\n{'='*60}")
print(f"COMPARATIVO TREINO vs TESTE")
print(f"{'='*60}")
print(f"  {'Metrica':<30} {'Treino':>10} {'Teste':>10}")
print(f"  {'-'*52}")
print(f"  {'AUC-ROC':<30} {auc_tr:>10.4f} {auc_te:>10.4f}")
print(f"  {'Taxa Manual Pipeline':<30} {cp_test.get('MANUAL', 0)/total_te*100:>9.0f}%")
