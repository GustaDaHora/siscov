import sys
import os
import pandas as pd
import pickle
import matplotlib.pyplot as plt
import torch
from sentence_transformers import SentenceTransformer, util
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.model_selection import train_test_split
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.decision_tree import avaliar_normas, avaliar_area, avaliar_nivel

SBERT_MODEL_NAME = "rufimelo/bert-large-portuguese-cased-sts"


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula quais pares passam pelos filtros determinísticos (normas, área,
    nível) e, só para esses, calcula o score SBERT e a proporção de carga
    horária -- as duas únicas features que de fato chegam à árvore de ML
    em produção (core/decision_tree.py::pipeline_decisao).
    """
    print("Aplicando filtros determinísticos (normas, área, nível)...")

    def passa_filtros(r):
        normas_ok = avaliar_normas(
            carga_horaria_origem=r["carga_horaria_origem"],
            carga_horaria_destino=r["carga_horaria_destino"],
            nota=r["nota_origem"],
            anos_desde_conclusao=r["anos_desde_conclusao"],
            credenciado_mec=r["credenciado_mec"],
        )
        area_ok = avaliar_area(r["area_origem"], r["area_destino"], r.get("id"))
        nivel_ok = avaliar_nivel(r["disciplina_origem"], r["disciplina_destino"])
        return normas_ok and area_ok and nivel_ok

    df["passa_filtros"] = df.apply(passa_filtros, axis=1)
    n_bloqueados = (~df["passa_filtros"]).sum()
    print(f"  {n_bloqueados} par(es) bloqueados por regra determinística (não usados para treinar a árvore de ML).")

    df = df[df["passa_filtros"]].copy()

    df["proporcao_carga"] = (df["carga_horaria_origem"] / df["carga_horaria_destino"]).round(4)

    print(f"Carregando SBERT ({SBERT_MODEL_NAME}) e gerando embeddings...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"  Dispositivo: {device}")
    model = SentenceTransformer(SBERT_MODEL_NAME, device=device)

    eo = model.encode(df["ementa_origem"].fillna("").tolist(), convert_to_tensor=True, batch_size=32)
    ed = model.encode(df["ementa_destino"].fillna("").tolist(), convert_to_tensor=True, batch_size=32)

    df["score_sbert"] = [float(util.cos_sim(eo[i], ed[i])) for i in range(len(df))]
    return df



def cross_validate_tree(df, feature_cols, group_col, n_splits=5, n_repeats=10, **tree_params):
    """
    Validação cruzada agrupada e repetida.
    Em cada repetição, todo par é avaliado exatamente uma vez (predição
    fora da amostra), e nenhum grupo aparece no treino e no teste ao mesmo tempo.
    """
    resultados = []
    for seed in range(n_repeats):
        cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        aprovados = 0
        falsos_positivos = 0
        for tr, te in cv.split(df, df["equivalente"], groups=df[group_col]):
            clf = DecisionTreeClassifier(random_state=seed, **tree_params)
            clf.fit(df.iloc[tr][feature_cols], df.iloc[tr]["equivalente"])

            probs = clf.predict_proba(df.iloc[te][feature_cols])[:, 1]
            y_te = df.iloc[te]["equivalente"].to_numpy()

            aprovado = probs == 1.0  # mesma regra do predict_with_manual_zone
            aprovados += int(aprovado.sum())
            falsos_positivos += int((aprovado & (y_te == 0)).sum())

        resultados.append({
            "seed": seed,
            "aprovados": aprovados,
            "falsos_positivos": falsos_positivos,
            "taxa_aprovacao": aprovados / len(df),
            "taxa_fp": falsos_positivos / aprovados if aprovados else np.nan,
        })

    res = pd.DataFrame(resultados)
    print(f"\nCV agrupada por '{group_col}' ({n_splits} folds x {n_repeats} repetições)")
    print(f"  Taxa de aprovação automática: {res['taxa_aprovacao'].mean():.1%} ± {res['taxa_aprovacao'].std():.1%}")
    print(f"  Falsos positivos por repetição: {res['falsos_positivos'].mean():.2f} ± {res['falsos_positivos'].std():.2f}")
    print(f"  Taxa de FP entre aprovados:     {res['taxa_fp'].mean():.1%} ± {res['taxa_fp'].std():.1%}")
    return res

def main():
    # Resolve caminhos para os splits pré-definidos (gerados por gerar_dataset.py)
    data_dir = "data/processed" if os.path.exists("data/processed") else "../data/processed"

    train_csv = os.path.join(data_dir, "dataset_pares_train.csv")
    test_csv = os.path.join(data_dir, "dataset_pares_test.csv")
    train_cache = os.path.join(data_dir, "features_tree_train.csv")
    test_cache = os.path.join(data_dir, "features_tree_test.csv")

    # --- Carregar/computar features do TREINO ---
    if os.path.exists(train_cache) and "--recompute" not in sys.argv:
        print(f"Carregando features de treino do cache: {train_cache}...")
        df_train = pd.read_csv(train_cache)
    else:
        print(f"Carregando split de treino de {train_csv}...")
        df_train = pd.read_csv(train_csv)
        df_train = prepare_features(df_train)
        df_train.to_csv(train_cache, index=False)
        print(f"Features de treino salvas em cache: {train_cache}")

    # --- Carregar/computar features do TESTE ---
    if os.path.exists(test_cache) and "--recompute" not in sys.argv:
        print(f"Carregando features de teste do cache: {test_cache}...")
        df_test = pd.read_csv(test_cache)
    else:
        print(f"Carregando split de teste de {test_csv}...")
        df_test = pd.read_csv(test_csv)
        df_test = prepare_features(df_test)
        df_test.to_csv(test_cache, index=False)
        print(f"Features de teste salvas em cache: {test_cache}")

    feature_cols = ["score_sbert", "proporcao_carga"]

    print(f"\nDados após filtros determinísticos:")
    print(f"  Treino: {len(df_train)} pares ({df_train['equivalente'].sum()} equiv / {(df_train['equivalente']==0).sum()} não-equiv)")
    print(f"  Teste:  {len(df_test)} pares ({df_test['equivalente'].sum()} equiv / {(df_test['equivalente']==0).sum()} não-equiv)")

    # Validação cruzada interna (somente no TREINO)
    cross_validate_tree(
        df_train, feature_cols, group_col="disciplina_destino",
        max_depth=4, min_samples_leaf=5,
    )

    # Treino no split de treino COMPLETO
    print("\nTreinando DecisionTreeClassifier no split de treino completo (max_depth=4, min_samples_leaf=5)...")
    X_train, y_train = df_train[feature_cols], df_train["equivalente"]
    clf = DecisionTreeClassifier(max_depth=4, min_samples_leaf=5, random_state=42)
    clf.fit(X_train, y_train)

    def predict_with_manual_zone(prob):
        if prob == 1.0:
            return "APROVADO"
        elif prob == 0.0:
            return "REPROVADO"
        return "ANÁLISE MANUAL"

    def avaliar(df_split, nome):
        print("\n" + "=" * 50)
        print(f"AVALIAÇÃO DO MODELO: {nome}")
        print("=" * 50)
        probs = clf.predict_proba(df_split[feature_cols])[:, 1]
        df_split = df_split.copy()
        df_split["pred_class"] = [predict_with_manual_zone(p) for p in probs]

        counts = df_split["pred_class"].value_counts()
        for cat in ["APROVADO", "REPROVADO", "ANÁLISE MANUAL"]:
            print(f"  {cat:<16}: {counts.get(cat, 0)} ({counts.get(cat, 0) / len(df_split) * 100:.1f}%)")

        falsos_positivos = df_split[(df_split["pred_class"] == "APROVADO") & (df_split["equivalente"] == 0)]
        print(f"Falsos Positivos: {len(falsos_positivos)}")
        if len(falsos_positivos) > 0:
            print("❌ ALERTA: Falsos Positivos detectados!")
            print(falsos_positivos[["disciplina_origem", "disciplina_destino", "score_sbert", "proporcao_carga"]])
        else:
            print("✅ Zero Falsos Positivos.")
        return df_split

    avaliar(df_train, "DADOS DE TREINAMENTO")
    avaliar(df_test, "DADOS DE TESTE (HOLD-OUT CEGO)")

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base_dir, "models")
    os.makedirs(models_dir, exist_ok=True)

    model_output = os.path.join(models_dir, "decision_tree_model.pkl")
    with open(model_output, "wb") as f:
        pickle.dump(clf, f)
    print(f"\nModelo salvo com sucesso em: {model_output}")

    print("Gerando imagem da estrutura da árvore...")
    plt.figure(figsize=(16, 8))
    plot_tree(
        clf,
        feature_names=feature_cols,
        class_names=["Não-Equivalente", "Equivalente"],
        filled=True,
        rounded=True,
        fontsize=9
    )
    plt.title("Árvore de Decisão de Covalidação — Score SBERT + Proporção de Carga\n"
               "(Normas, Área e Nível já filtrados antes da árvore)")
    png_output = os.path.join(models_dir, "decision_tree_structure.png")
    plt.savefig(png_output, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Imagem salva como: {png_output}")

    report_assets = os.path.join(base_dir, "report", "assets")
    if os.path.exists(report_assets):
        import shutil
        shutil.copy(png_output, os.path.join(report_assets, "decision_tree_structure.png"))

    print("\nExecutando avaliação de complexidade e gerando curvas de validação...")
    try:
        from scripts.eval_tree_complexity import (
            run_complexity_evaluation,
            plot_single_metric,
            plot_all_curves_combined,
            print_formatted_summary
        )
        res_df, best_d = run_complexity_evaluation(df_train, min_depth=1, max_depth=10, random_state=42)
        
        # Salva métricas
        res_df.to_csv(os.path.join(models_dir, "complexity_metrics.csv"), index=False)
        if os.path.exists(report_assets):
            res_df.to_csv(os.path.join(report_assets, "complexity_metrics.csv"), index=False)
        
        # Salva os 3 gráficos separados solicitados
        for m_key, m_title, fname in [
            ("precision", "Precision", "complexity_precision.png"),
            ("recall", "Recall", "complexity_recall.png"),
            ("f1", "F1-Score", "complexity_f1.png")
        ]:
            plot_single_metric(res_df, m_key, m_title, best_d, os.path.join(models_dir, fname))
            if os.path.exists(report_assets):
                plot_single_metric(res_df, m_key, m_title, best_d, os.path.join(report_assets, fname))
        
        # Salva o gráfico combinado
        comb_fname = "complexity_curves_all.png"
        plot_all_curves_combined(res_df, best_d, os.path.join(models_dir, comb_fname))
        if os.path.exists(report_assets):
            plot_all_curves_combined(res_df, best_d, os.path.join(report_assets, comb_fname))

        print_formatted_summary(res_df, best_d)
    except Exception as e:
        print(f"Aviso ao gerar curvas de complexidade: {e}")


if __name__ == "__main__":
    main()