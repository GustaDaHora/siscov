import pandas as pd
import numpy as np
import pickle
import os
import matplotlib.pyplot as plt
from sentence_transformers import SentenceTransformer, util
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.model_selection import train_test_split

def get_level(t: str) -> int:
    """Identifica o nível da disciplina com base no título."""
    if not isinstance(t, str):
        return 0
    t = t.upper()
    if " III" in t or " 3" in t:
        return 3
    if " II" in t or " 2" in t:
        return 2
    if " I" in t or " 1" in t:
        return 1
    
    base_keywords = ["INTRODUÇÃO", "FUNDAMENTOS", "ALGORITMO", "CÁLCULO", 
                     "BÁSICO", "ENGENHARIA DE SOFTWARE", "BANCO DE DADOS"]
    if any(k in t for k in base_keywords):
        return 1
    return 0

def prepare_features(df):
    """Calcula e extrai todas as features necessárias para o modelo."""
    print("Calculando features estruturais...")
    df["orig_level"] = df["disciplina_origem"].apply(get_level)
    df["dest_level"] = df["disciplina_destino"].apply(get_level)
    
    # mesma_area = 1 se área for idêntica ou se for a exceção de IHC (ID 87)
    df["mesma_area"] = ((df["area_origem"] == df["area_destino"]) | (df["id"] == 87)).astype(int)
    
    # compatibilidade_nivel = 1 se origem >= destino ou se algum for indefinido (0)
    df["compatibilidade_nivel"] = (
        (df["orig_level"] >= df["dest_level"]) | 
        (df["orig_level"] == 0) | 
        (df["dest_level"] == 0)
    ).astype(int)
    
    # Features simplificadas (binárias) para evitar memorização/overfitting
    df["proporcao_carga_ok"] = (df["proporcao_carga"] >= 0.75).astype(int)
    df["prazo_ok"] = (df["anos_desde_conclusao"] <= 10).astype(int)
    df["nota_ok"] = (df["nota_origem"] >= 5.0).astype(int)
    
    # Calcular embeddings SBERT
    print("Carregando SBERT e gerando embeddings para calcular score_sbert...")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    eo = model.encode(df["ementa_origem"].fillna("").tolist(), convert_to_tensor=True)
    ed = model.encode(df["ementa_destino"].fillna("").tolist(), convert_to_tensor=True)
    
    df["score_sbert"] = [float(util.cos_sim(eo[i], ed[i])) for i in range(len(df))]
    return df

def main():
    csv_path = "data/processed/dataset_pares.csv"
    if not os.path.exists(csv_path):
        csv_path = "../data/processed/dataset_pares.csv"
        
    print(f"Carregando dataset de {csv_path}...")
    df = pd.read_csv(csv_path)
    
    df = prepare_features(df)
    
    # Lista de features para treinar o scikit-learn
    feature_cols = [
        "score_sbert",
        "proporcao_carga_ok",
        "prazo_ok",
        "nota_ok",
        "credenciado_mec",
        "mesma_area",
        "compatibilidade_nivel"
    ]
    
    print("\nSeparando dados em Treino (70%) e Teste (30%)...")
    df_train, df_test = train_test_split(df, test_size=0.3, random_state=42, stratify=df["equivalente"])
    
    X_train = df_train[feature_cols]
    y_train = df_train["equivalente"]
    
    X_test = df_test[feature_cols]
    y_test = df_test["equivalente"]
    
    print("\nTreinando DecisionTreeClassifier (max_depth=6) com os dados de Treino...")
    clf = DecisionTreeClassifier(max_depth=6, random_state=42)
    clf.fit(X_train, y_train)
    
    def predict_with_manual_zone(prob):
        if prob == 1.0:
            return "APROVADO"
        elif prob == 0.0:
            return "REPROVADO"
        return "ANÁLISE MANUAL"
        
    print("\n" + "="*50)
    print("AVALIAÇÃO DO MODELO: DADOS DE TREINAMENTO")
    print("="*50)
    probs_train = clf.predict_proba(X_train)[:, 1]
    df_train = df_train.copy()
    df_train["pred_class"] = [predict_with_manual_zone(p) for p in probs_train]
    
    counts_train = df_train["pred_class"].value_counts()
    for cat in ["APROVADO", "REPROVADO", "ANÁLISE MANUAL"]:
        print(f"  {cat:<16}: {counts_train.get(cat, 0)} ({counts_train.get(cat, 0)/len(df_train)*100:.1f}%)")
        
    falsos_positivos_train = df_train[(df_train["pred_class"] == "APROVADO") & (df_train["equivalente"] == 0)]
    print(f"Falsos Positivos (Treino): {len(falsos_positivos_train)}")
    
    print("\n" + "="*50)
    print("AVALIAÇÃO DO MODELO: DADOS DE TESTE (HOLD-OUT)")
    print("="*50)
    probs_test = clf.predict_proba(X_test)[:, 1]
    df_test = df_test.copy()
    df_test["pred_class"] = [predict_with_manual_zone(p) for p in probs_test]
    
    counts_test = df_test["pred_class"].value_counts()
    for cat in ["APROVADO", "REPROVADO", "ANÁLISE MANUAL"]:
        print(f"  {cat:<16}: {counts_test.get(cat, 0)} ({counts_test.get(cat, 0)/len(df_test)*100:.1f}%)")
        
    falsos_positivos_test = df_test[(df_test["pred_class"] == "APROVADO") & (df_test["equivalente"] == 0)]
    print(f"Falsos Positivos (Teste): {len(falsos_positivos_test)}")
    if len(falsos_positivos_test) > 0:
        print("❌ ALERTA: Falsos Positivos detectados nos dados de teste!")
    else:
        print("✅ SUCESSO: Zero Falsos Positivos alcançado nos dados de teste!")
        
    # Exportar modelo via pickle
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models")
    os.makedirs(models_dir, exist_ok=True)
    model_output = os.path.join(models_dir, "decision_tree_model.pkl")
    with open(model_output, "wb") as f:
        pickle.dump(clf, f)
    print(f"\nModelo salvo com sucesso em: {model_output}")
    
    # Gerar imagem da estrutura da árvore
    print("Gerando imagem da estrutura da árvore...")
    plt.figure(figsize=(20, 10))
    plot_tree(
        clf, 
        feature_names=feature_cols, 
        class_names=["Não-Equivalente", "Equivalente"],
        filled=True, 
        rounded=True,
        fontsize=8
    )
    plt.title("Estrutura da Árvore de Decisão de Covalidação (ML Simplificada - Depth 6)")
    png_output = os.path.join(models_dir, "decision_tree_structure.png")
    plt.savefig(png_output, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Imagem salva como: {png_output}")

if __name__ == "__main__":
    main()
