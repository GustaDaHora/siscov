"""Executa a análise SBERT e pipeline completo — script de validação."""
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer, util
from sklearn.metrics import roc_auc_score, roc_curve

import os

csv_path = "data/processed/dataset_pares.csv"
if not os.path.exists(csv_path):
    csv_path = "../data/processed/dataset_pares.csv"

df = pd.read_csv(csv_path)
print(f"Dataset: {len(df)} pares")
print(f"Ementas vazias origem:  {df['ementa_origem'].isna().sum()}")
print(f"Ementas vazias destino: {df['ementa_destino'].isna().sum()}")

print("\nCarregando modelo SBERT...")
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

emb_o = model.encode(df["ementa_origem"].fillna("").tolist(), convert_to_tensor=True)
emb_d = model.encode(df["ementa_destino"].fillna("").tolist(), convert_to_tensor=True)
scores = [float(util.cos_sim(emb_o[i], emb_d[i])) for i in range(len(df))]
df["score_sbert"] = scores

eq = df[df["equivalencia_conteudo"] == 1]["score_sbert"]
ne = df[df["equivalencia_conteudo"] == 0]["score_sbert"]

print(f"\n{'='*60}")
print(f"ESTATISTICAS SBERT")
print(f"{'='*60}")
print(f"  Score medio Equiv:     {eq.mean():.4f}")
print(f"  Score medio Nao-Equiv: {ne.mean():.4f}")
print(f"  Score min Equiv:       {eq.min():.4f}")
print(f"  Score max Nao-Equiv:   {ne.max():.4f}")
print(f"  Separacao (min_eq - max_neq): {eq.min() - ne.max():.4f}")
print(f"    -> Positivo = sem sobreposicao")

auc = roc_auc_score(df["equivalencia_conteudo"], df["score_sbert"])
fpr, tpr, thresholds = roc_curve(df["equivalencia_conteudo"], df["score_sbert"])
youden = tpr - fpr
opt_idx = np.argmax(youden)
print(f"\n  AUC-ROC SBERT: {auc:.4f}  (TF-IDF baseline: 0.9162)")
print(f"  Threshold Youden: {thresholds[opt_idx]:.4f}")

# --- Threshold alto: Precisao = 100% (ZERO FP) ---
best_alto, best_recall_alto = 1.0, 0.0
for t in np.arange(0.30, 0.99, 0.005):
    pp = df[df["score_sbert"] >= t]
    if len(pp) == 0: continue
    tp = (pp["equivalencia_conteudo"] == 1).sum()
    fp_count = len(pp) - tp
    if fp_count == 0 and tp > 0:
        recall = tp / (df["equivalencia_conteudo"] == 1).sum()
        if recall > best_recall_alto:
            best_alto, best_recall_alto = t, recall

# --- Threshold baixo: Specificidade >= 95% ---
best_baixo = float(thresholds[opt_idx])
for t in np.arange(0.05, 0.50, 0.01):
    pn = df[df["score_sbert"] < t]
    if len(pn) == 0:
        continue
    tn = (pn["equivalencia_conteudo"] == 0).sum()
    if tn / len(pn) >= 0.95:
        best_baixo = t
        break

TA = round(best_alto, 2)
TB = round(best_baixo, 2)

print(f"\n{'='*60}")
print(f"THRESHOLDS CALIBRADOS")
print(f"{'='*60}")
print(f"  Thresh ALTO  (aprovacao):  {TA}")
print(f"  Thresh BAIXO (rejeicao):   {TB}")
print(f"  Zona cinza: [{TB}, {TA})")

# --- Decisao SBERT puro ---
def dec_sbert(s):
    if s >= TA: return "APROVADO"
    if s < TB:  return "REPROVADO"
    return "MANUAL"

df["dec_sbert"] = df["score_sbert"].apply(dec_sbert)
c = df["dec_sbert"].value_counts()
total = len(df)

print(f"\n{'='*60}")
print(f"DECISOES SBERT (sem filtros normativos)")
print(f"{'='*60}")
for cat in ["APROVADO", "MANUAL", "REPROVADO"]:
    n = c.get(cat, 0)
    print(f"  {cat:<12} {n:>3} ({n/total*100:.0f}%)")

manual_sbert = c.get("MANUAL", 0) / total * 100
print(f"\n  Manual: {manual_sbert:.0f}%  (TF-IDF baseline: 71%)")

# --- Pipeline completo ---
def pipeline(row):
    if row.get("alerta_mec", 0) == 1:   return "REP_NORM"
    if row.get("alerta_nota", 0) == 1:  return "REP_NORM"
    if row.get("alerta_carga", 0) == 1: return "REP_NORM"
    if row.get("alerta_prazo", 0) == 1: return "REP_NORM"
    s = row["score_sbert"]
    if s >= TA: return "APROVADO"
    if s < TB:  return "REPROVADO"
    return "MANUAL"

df["pipe"] = df.apply(pipeline, axis=1)
cp = df["pipe"].value_counts()

print(f"\n{'='*60}")
print(f"PIPELINE COMPLETO (Normas + SBERT)")
print(f"{'='*60}")
for cat in ["APROVADO", "MANUAL", "REPROVADO", "REP_NORM"]:
    n = cp.get(cat, 0)
    print(f"  {cat:<12} {n:>3} ({n/total*100:.0f}%)")

mp = cp.get("MANUAL", 0) / total * 100
print(f"\n  Manual pipeline: {mp:.0f}%")
print(f"  Reducao vs TF-IDF (71%): {71 - mp:.0f}pp")

# --- FP check ---
apr = df[df["pipe"] == "APROVADO"]
fp = (apr["equivalencia_conteudo"] == 0).sum()
print(f"\n{'='*60}")
print(f"VALIDACAO DE FALSOS POSITIVOS")
print(f"{'='*60}")
print(f"  Aprovados automaticamente: {len(apr)}")
print(f"  Falsos Positivos: {fp}")
if fp == 0:
    print("  ZERO FP - Precisao mantida!")
else:
    print(f"  ALERTA: {fp} FP detectado(s)!")
    bad = apr[apr["equivalencia_conteudo"] == 0]
    for _, r in bad.iterrows():
        print(f"    ID {r['id']}: {r['disciplina_origem']} -> {r['disciplina_destino']} (score={r['score_sbert']:.4f})")

# --- Hard negatives ---
print(f"\n{'='*60}")
print(f"HARD NEGATIVES")
print(f"{'='*60}")
hn = df[df["motivo"].str.contains("HARD NEGATIVE", na=False)]
for _, r in hn.iterrows():
    print(f"  {r['disciplina_origem'][:35]:<37} score={r['score_sbert']:.4f}  dec={r['pipe']}")

# --- Comparativo ---
print(f"\n{'='*60}")
print(f"COMPARATIVO FINAL")
print(f"{'='*60}")
print(f"  {'Metrica':<30} {'TF-IDF':>10} {'SBERT':>10} {'Pipeline':>10}")
print(f"  {'-'*62}")
print(f"  {'AUC-ROC':<30} {'0.9162':>10} {auc:>10.4f} {'--':>10}")
print(f"  {'Analise Manual (%)':<30} {'71%':>10} {manual_sbert:>9.0f}% {mp:>9.0f}%")
print(f"  {'Falsos Positivos':<30} {'0':>10} {'--':>10} {fp:>10}")
print(f"  {'Thresh Alto':<30} {'0.55':>10} {TA:>10} {TA:>10}")
print(f"  {'Thresh Baixo':<30} {'0.067':>10} {TB:>10} {TB:>10}")
