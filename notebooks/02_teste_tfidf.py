#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Encontra a pasta atual do notebook
pasta_atual = Path.cwd()

# Junta a pasta com o nome do arquivo .csv
caminho_arquivo = pasta_atual / "dataset_pares.csv"

# Carrega o arquivo
df = pd.read_csv(caminho_arquivo)

print(f"Total de pares: {len(df)}")
print(f"Equivalentes (label=1): {df['equivalencia_conteudo'].sum()}")
print(f"Não equivalentes (label=0): {(df['equivalencia_conteudo'] == 0).sum()}")
df.head(3)


# In[6]:


from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import re
import unicodedata
import nltk
from nltk.stem import RSLPStemmer

nltk.download('rslp', quiet=True)
stemmer = RSLPStemmer()

# Dicionário de normalização de siglas comuns na computação
ACRONIMOS = {
    r'\bia\b': 'inteligencia artificial',
    r'\bpoo\b': 'programacao orientada a objetos',
    r'\bbd\b': 'banco de dados',
    r'\bsgbd\b': 'sistema de gerenciamento de banco de dados',
    r'\ber\b': 'entidade relacionamento',
    r'\bso\b': 'sistemas operacionais',
    r'\bes\b': 'engenharia de software',
    r'\bihc\b': 'interacao humano computador',
    r'\bti\b': 'tecnologia da informacao',
    r'\bpln\b': 'processamento de linguagem natural',
    r'\bafd\b': 'automato finito deterministico',
    r'\bafnd\b': 'automato finito nao deterministico',
    r'\bavl\b': 'arvore balanceada',
    r'\buml\b': 'linguagem de modelagem unificada',
    r'\bhtml\b': 'linguagem de marcacao de hipertexto',
}

def remover_acentos(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto) if unicodedata.category(c) != 'Mn')

def pre_processar_texto(texto):
    if not isinstance(texto, str):
        return ""
    # Converter para minúsculas e remover acentos
    texto = remover_acentos(texto.lower())
    # Substituir acrônimos
    for padrao, substituto in ACRONIMOS.items():
        texto = re.sub(padrao, substituto, texto)
    # Tokenizar (por espaços/pontuação) e aplicar stemming
    tokens = re.findall(r'\b\w+\b', texto)
    # Stemming não é perfeito, mas aproxima radicais (computador -> comput, computacional -> comput)
    tokens_stemmed = [stemmer.stem(t) for t in tokens]
    return " ".join(tokens_stemmed)

# Aplicar pré-processamento no dataset
df["ementa_origem_prep"] = df["ementa_origem"].apply(pre_processar_texto)
df["ementa_destino_prep"] = df["ementa_destino"].apply(pre_processar_texto)

STOPWORDS_PT = [
    "a","ao","aos","as","com","como","da","das","de","do","dos","em",
    "ela","eles","entre","essa","esse","isto","isso","na","nas","no",
    "nos","o","os","ou","para","pela","pelas","pelo","pelos","por","que",
    "se","seu","seus","sua","suas","um","uma","umas","uns","ate","mais",
    "mas","me","mesmo","meu","minha","muito","nao","nosso","numa","numas",
    "num","nuns","ser","tambem","te","teu","tua","tuas","teus","tu","vos",
    "introducao","conceito","conceitos","estudo","aplicacao","aplicacoes",
    "tecnica","tecnicas","metodo","metodos","pratica","praticas",
    "nocoes","desenvolvimento","principais","basico","basicos","geral",
    "utilizando","atraves","aulas","laboratoriais","atividades",
    # Algarismos romanos (usados para enumerar conteúdos ou versões)
    "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"
]

# Precisamos aplicar stemming nas stopwords também, para que o vectorizer consiga filtrá-las
STOPWORDS_PT_STEMMED = [stemmer.stem(w) for w in STOPWORDS_PT]

# Corpus global com TODAS as ementas únicas já pré-processadas
corpus_global = list(dict.fromkeys(
    df["ementa_origem_prep"].tolist() + df["ementa_destino_prep"].tolist()
))
print(f"Corpus global: {len(corpus_global)} ementas únicas")

vectorizer_global = TfidfVectorizer(
    lowercase=False, # Já em minúsculas
    analyzer="word",
    ngram_range=(1, 2),
    min_df=1,
    max_df=0.80,
    sublinear_tf=True,
    stop_words=STOPWORDS_PT_STEMMED,
)
vectorizer_global.fit(corpus_global)

vocab_size = len(vectorizer_global.vocabulary_)
print(f"Vocabulário aprendido: {vocab_size} termos")

feature_names = vectorizer_global.get_feature_names_out()
idf_values    = vectorizer_global.idf_
top_idf_idx   = np.argsort(idf_values)[::-1][:15]
print(f"\nTermos mais específicos do corpus (maior IDF):")
for i in top_idf_idx:
    print(f"  {feature_names[i]:<35} IDF = {idf_values[i]:.3f}")

bot_idf_idx = np.argsort(idf_values)[:10]
print(f"\nTermos mais genéricos (menor IDF — filtro max_df):")
for i in bot_idf_idx:
    print(f"  {feature_names[i]:<35} IDF = {idf_values[i]:.3f}")


# In[7]:


def calcular_similaridade_global(ementa_a_prep: str, ementa_b_prep: str) -> float:
    """
    Calcula similaridade cosseno usando o vectorizer treinado.
    """
    vecs = vectorizer_global.transform([ementa_a_prep, ementa_b_prep])
    score = cosine_similarity(vecs[0:1], vecs[1:2])[0][0]
    return round(float(score), 4)


# Recalcula scores para todos os pares usando as versões pré-processadas
scores_global = []
for _, row in df.iterrows():
    score = calcular_similaridade_global(
        row["ementa_origem_prep"], row["ementa_destino_prep"]
    )
    scores_global.append(score)

df["score_tfidf"] = scores_global

# Comparação direta: antes vs depois
print(f"{'Disciplina origem':<38} {'Label':<8} {'Score TF-IDF'}")
print("-" * 60)
pares_ref = [
    ("Programação Orientada a Objetos", "UFMT"),
    ("Inteligência Artificial",         "UFMT"),
    ("Algoritmos I",                    "UFMT"),
    ("Cálculo III EC",                  "UFMT-EC"),
    ("Computação Gráfica",              "UFMT"),
]

for (disc, ies) in pares_ref:
    row = df[(df["disciplina_origem"] == disc) & (df["ies_origem"] == ies)]
    if not row.empty:
        r     = row.iloc[0]
        label = "✓ EQUIV" if r["equivalente"] == 1 else "✗ N-EQ"
        print(f"{disc[:36]:<38} {label:<8} {r['score_tfidf']:.4f}")

print(f"\nScore médio — Equivalentes:      {df[df['equivalencia_conteudo']==1]['score_tfidf'].mean():.4f}")
print(f"Score médio — Não equivalentes:  {df[df['equivalencia_conteudo']==0]['score_tfidf'].mean():.4f}")
print(f"Score mínimo — Equivalentes:     {df[df['equivalencia_conteudo']==1]['score_tfidf'].min():.4f}")
print(f"Score máximo — Não equivalentes: {df[df['equivalencia_conteudo']==0]['score_tfidf'].max():.4f}")


# In[8]:


pares_teste = [
    # Par 1: deve ter score ALTO — ementas muito similares
    ("Programação Orientada a Objetos", "UFMT",
     "Programação Orientada a Objetos", "UNEMAT"),

    # Par 2: deve ter score MÉDIO-ALTO — conteúdo similar, vocabulário diferente
    ("Inteligência Artificial", "UFMT",
     "Inteligência Computacional", "UNEMAT"),

    # Par 3: deve ter score MÉDIO — mesmo tema, escopo diferente
    ("Algoritmos I", "UFMT",
     "Algoritmo e Laboratório de Programação I", "UNEMAT"),

    # Par 4: CASO CRÍTICO — títulos parecidos, ementas completamente diferentes
    ("Cálculo III EC", "UFMT-EC",
     "Cálculo Diferencial e Integral II", "UNEMAT"),

    # Par 5: deve ter score BAIXO — áreas completamente diferentes
    ("Computação Gráfica", "UFMT",
     "Sistemas Operacionais", "UNEMAT"),
]

print(f"{'Par':<5} {'Origem':<35} {'Destino':<40} {'Label':<8} {'Score TF-IDF'}")
print("-" * 105)

for orig_disc, orig_ies, dest_disc, dest_ies in pares_teste:
    row = df[
        (df["disciplina_origem"] == orig_disc) &
        (df["ies_origem"] == orig_ies) &
        (df["disciplina_destino"] == dest_disc) &
        (df["ies_destino"] == dest_ies)
    ]
    if not row.empty:
        r = row.iloc[0]
        label = "✓ EQUIV" if r["equivalente"] == 1 else "✗ N-EQ"
        print(f"     {r['disciplina_origem'][:33]:<35} {r['disciplina_destino'][:38]:<40} "
              f"{label:<8} {r['score_tfidf']:.4f}")


# In[9]:


fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Gráfico 1: histograma separado por classe
equiv    = df[df["equivalencia_conteudo"] == 1]["score_tfidf"]
nao_equiv = df[df["equivalencia_conteudo"] == 0]["score_tfidf"]

axes[0].hist(equiv,    bins=15, alpha=0.7, color="steelblue", label="Equivalente (1)")
axes[0].hist(nao_equiv, bins=15, alpha=0.7, color="tomato",   label="Não equiv. (0)")
axes[0].axvline(x=0.50, color="orange", linestyle="--", linewidth=1.5, label="Threshold 0.50")
axes[0].axvline(x=0.75, color="green",  linestyle="--", linewidth=1.5, label="Threshold 0.75")
axes[0].set_xlabel("Score TF-IDF (similaridade cosseno)")
axes[0].set_ylabel("Quantidade de pares")
axes[0].set_title("Distribuição de scores por classe")
axes[0].legend()

# Gráfico 2: boxplot comparativo
axes[1].boxplot([equiv, nao_equiv],
                tick_labels=["Equivalente (1)", "Não equivalente (0)"],
                patch_artist=True,
                boxprops=dict(facecolor="steelblue", alpha=0.6))
axes[1].set_ylabel("Score TF-IDF")
axes[1].set_title("Boxplot: score por classe")
axes[1].axhline(y=0.50, color="orange", linestyle="--", linewidth=1.5, label="0.50")
axes[1].axhline(y=0.75, color="green",  linestyle="--", linewidth=1.5, label="0.75")
axes[1].legend()

plt.tight_layout()
plt.savefig("../notebooks/02_distribuicao_scores.png", dpi=150)
plt.show()

print(f"\nScore médio — Equivalentes:      {equiv.mean():.4f}")
print(f"Score médio — Não equivalentes:  {nao_equiv.mean():.4f}")
print(f"Score mínimo — Equivalentes:     {equiv.min():.4f}")
print(f"Score máximo — Não equivalentes: {nao_equiv.max():.4f}")


# In[10]:


from sklearn.metrics import roc_curve, auc

# Encontra o threshold ótimo via curva ROC
fpr, tpr, thresholds = roc_curve(df["equivalencia_conteudo"], df["score_tfidf"])
roc_auc = auc(fpr, tpr)

# Índice de Youden: maximiza (TPR - FPR)
youden_idx      = np.argmax(tpr - fpr)
threshold_otimo = thresholds[youden_idx]

print(f"AUC-ROC: {roc_auc:.4f}")
print(f"Threshold ótimo (Youden): {threshold_otimo:.4f}")
print(f"  TPR nesse ponto: {tpr[youden_idx]:.4f}")
print(f"  FPR nesse ponto: {fpr[youden_idx]:.4f}")

# Plota a curva ROC
plt.figure(figsize=(7, 5))
plt.plot(fpr, tpr, color="steelblue", lw=2, label=f"TF-IDF (AUC = {roc_auc:.3f})")
plt.plot([0, 1], [0, 1], color="gray", linestyle="--", label="Aleatório (AUC = 0.50)")
plt.axvline(x=fpr[youden_idx], color="tomato", linestyle=":", linewidth=1.5)
plt.axhline(y=tpr[youden_idx], color="tomato", linestyle=":", linewidth=1.5,
            label=f"Threshold ótimo = {threshold_otimo:.2f}")
plt.xlabel("Taxa de Falsos Positivos (FPR)")
plt.ylabel("Taxa de Verdadeiros Positivos (TPR)")
plt.title("Curva ROC — TF-IDF Corpus Global")
plt.legend()
plt.tight_layout()
plt.savefig("../notebooks/02_roc_curve.png", dpi=150)
plt.show()


# In[11]:


from sklearn.metrics import classification_report, confusion_matrix

def aplicar_threshold(score, thresh_alto=0.55, thresh_baixo=0.067):
    """
    Lógica da árvore de decisão — apenas a dimensão NLP.
    Retorna: 1 (equiv.), 0 (não equiv.), ou -1 (análise manual)
    """
    if score >= thresh_alto:
        return 1   # APROVADO AUTOMATICAMENTE
    elif score >= thresh_baixo:
        return -1  # ANÁLISE MANUAL
    else:
        return 0   # REPROVADO AUTOMATICAMENTE

# Aplica o threshold e descarta os "análise manual" para medir precisão
df["pred_tfidf"] = df["score_tfidf"].apply(aplicar_threshold)
df_decidido = df[df["pred_tfidf"] != -1].copy()

print(f"Pares com decisão automática: {len(df_decidido)} / {len(df)}")
print(f"Pares enviados para análise manual: {(df['pred_tfidf'] == -1).sum()}")
print()
print("=== Métricas (apenas pares com decisão automática) ===")
print(classification_report(
    df_decidido["equivalente"],
    df_decidido["pred_tfidf"],
    target_names=["Não equiv. (0)", "Equivalente (1)"]
))

# Matriz de confusão
cm = confusion_matrix(df_decidido["equivalente"], df_decidido["pred_tfidf"])
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Pred: N-Equiv", "Pred: Equiv"],
            yticklabels=["Real: N-Equiv", "Real: Equiv"])
plt.title("Matriz de confusão (TF-IDF, pares decididos)")
plt.tight_layout()
plt.savefig("../notebooks/02_matriz_confusao.png", dpi=150)
plt.show()


# In[12]:


# Falsos positivos: NLP disse equivalente, mas não é
fp = df_decidido[
    (df_decidido["pred_tfidf"] == 1) & (df_decidido["equivalente"] == 0)
]

# Falsos negativos: NLP disse não equivalente, mas é
fn = df_decidido[
    (df_decidido["pred_tfidf"] == 0) & (df_decidido["equivalente"] == 1)
]

print("=== FALSOS POSITIVOS (sistema aprovou, deveria reprovar) ===")
print(fp[["disciplina_origem", "ies_origem", "disciplina_destino",
          "score_tfidf", "motivo"]].to_string(index=False))

print("\n=== FALSOS NEGATIVOS (sistema reprovou, deveria aprovar) ===")
print(fn[["disciplina_origem", "ies_origem", "disciplina_destino",
          "score_tfidf", "motivo"]].to_string(index=False))

