"""
Avaliação da Complexidade da Árvore de Decisão — Curvas de Validação (Underfitting vs Overfitting)

Gera gráficos separados e combinados de:
- Complexidade (max_depth) × Precision (Treino vs Validação)
- Complexidade (max_depth) × Recall (Treino vs Validação)
- Complexidade (max_depth) × F1-score (Treino vs Validação)

Permite identificar:
- Região de Underfitting (Subajuste)
- Ponto Ótimo de Generalização
- Região de Overfitting (Sobreajuste / Memorização de ruído)
"""

import os
import sys
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score

# Adiciona raiz do projeto ao path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from core.decision_tree import avaliar_normas, avaliar_area, avaliar_nivel


def load_or_prepare_features(
    raw_csv: str = None,
    cache_csv: str = None,
    recompute: bool = False
) -> pd.DataFrame:
    """
    Carrega o dataset com as features pré-computadas (score_sbert, proporcao_carga).
    Por padrão, carrega apenas o split de TREINO para evitar vazamento de dados.
    Se o cache não existir ou recompute=True, executa o pipeline de SBERT e salva o cache.
    """
    if raw_csv is None:
        raw_csv = os.path.join(BASE_DIR, "data", "processed", "dataset_pares_train.csv")
    if cache_csv is None:
        cache_csv = os.path.join(BASE_DIR, "data", "processed", "features_tree_train.csv")

    if not recompute and os.path.exists(cache_csv):
        print(f"✓ Carregando features do cache: {cache_csv}")
        return pd.read_csv(cache_csv)

    print(f"Calculando features a partir de {raw_csv}...")
    from scripts.train_decision_tree import prepare_features
    df_raw = pd.read_csv(raw_csv)
    df_feat = prepare_features(df_raw)
    
    os.makedirs(os.path.dirname(cache_csv), exist_ok=True)
    df_feat.to_csv(cache_csv, index=False)
    print(f"✓ Cache de features salvo em: {cache_csv}")
    return df_feat


def run_complexity_evaluation(
    df: pd.DataFrame,
    min_depth: int = 1,
    max_depth: int = 12,
    test_size: float = 0.3,
    random_state: int = 42,
    min_samples_leaf: int = 1,
    cv_folds: int = None
) -> pd.DataFrame:
    """
    Treina a árvore de decisão variando a profundidade máxima (max_depth) e
    calcula as métricas de Precision, Recall, F1-score e Accuracy para Treino e Validação.
    """
    feature_cols = ["score_sbert", "proporcao_carga"]
    X = df[feature_cols]
    y = df["equivalente"]

    # Divisão Treino e Teste Hold-Out estratificada
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    records = []
    depths = list(range(min_depth, max_depth + 1))

    for depth in depths:
        clf = DecisionTreeClassifier(
            max_depth=depth,
            min_samples_leaf=min_samples_leaf,
            random_state=random_state
        )
        clf.fit(X_train, y_train)

        # Predições
        y_train_pred = clf.predict(X_train)
        y_val_pred = clf.predict(X_val)

        # Métricas no Treino
        t_prec = precision_score(y_train, y_train_pred, zero_division=0)
        t_rec = recall_score(y_train, y_train_pred, zero_division=0)
        t_f1 = f1_score(y_train, y_train_pred, zero_division=0)
        t_acc = accuracy_score(y_train, y_train_pred)

        # Métricas na Validação (Hold-Out)
        v_prec = precision_score(y_val, y_val_pred, zero_division=0)
        v_rec = recall_score(y_val, y_val_pred, zero_division=0)
        v_f1 = f1_score(y_val, y_val_pred, zero_division=0)
        v_acc = accuracy_score(y_val, y_val_pred)

        # Complexidade estrutural da árvore
        n_leaves = clf.get_n_leaves()
        n_nodes = clf.tree_.node_count

        record = {
            "max_depth": depth,
            "n_leaves": n_leaves,
            "n_nodes": n_nodes,
            "train_precision": round(t_prec, 4),
            "val_precision": round(v_prec, 4),
            "train_recall": round(t_rec, 4),
            "val_recall": round(v_rec, 4),
            "train_f1": round(t_f1, 4),
            "val_f1": round(v_f1, 4),
            "train_accuracy": round(t_acc, 4),
            "val_accuracy": round(v_acc, 4),
            "generalization_gap_f1": round(t_f1 - v_f1, 4)
        }

        # Opcional: Cross-validation K-fold
        if cv_folds and cv_folds > 1:
            skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)
            cv_f1s = []
            for tr_idx, val_idx in skf.split(X, y):
                c_fold = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=min_samples_leaf, random_state=random_state)
                c_fold.fit(X.iloc[tr_idx], y.iloc[tr_idx])
                cv_f1s.append(f1_score(y.iloc[val_idx], c_fold.predict(X.iloc[val_idx]), zero_division=0))
            record["cv_f1_mean"] = round(float(np.mean(cv_f1s)), 4)
            record["cv_f1_std"] = round(float(np.std(cv_f1s)), 4)

        records.append(record)

    results_df = pd.DataFrame(records)

    # Identificar ponto ótimo (baseado no maior F1 de validação)
    best_idx = results_df["val_f1"].idxmax()
    best_depth = results_df.loc[best_idx, "max_depth"]

    # Classificar regiões
    def categorizar_regiao(row):
        d = row["max_depth"]
        if d < best_depth:
            return "Subajuste (Underfitting)"
        elif d == best_depth:
            return "Ponto Ótimo (Generalização)"
        else:
            return "Sobreajuste (Overfitting)"

    results_df["regiao"] = results_df.apply(categorizar_regiao, axis=1)
    return results_df, best_depth


def style_plot(ax, title: str, ylabel: str, best_depth: int, max_depth: int):
    """Aplica estética moderna, grid, legendas e sombreamento de regiões aos gráficos."""
    # Estilização de fundo e bordas
    ax.set_facecolor("#f8fafc")
    ax.grid(True, linestyle="--", alpha=0.5, color="#cbd5e1")
    for spine in ax.spines.values():
        spine.set_color("#94a3b8")
        spine.set_linewidth(1)

    # Sombra de regiões: Underfitting (laranja/amarelo suave), Ótimo (verde suave), Overfitting (vermelho/roxo suave)
    if best_depth > 1:
        ax.axvspan(0.5, best_depth - 0.5, color="#fef3c7", alpha=0.45, label="Região de Subajuste (Underfitting)")
    
    ax.axvspan(best_depth - 0.5, best_depth + 0.5, color="#dcfce7", alpha=0.6, label="Faixa Ideal (Melhor Generalização)")
    
    if best_depth < max_depth:
        ax.axvspan(best_depth + 0.5, max_depth + 0.5, color="#fee2e2", alpha=0.45, label="Região de Sobreajuste (Overfitting)")

    # Linha vertical no ponto ótimo
    ax.axvline(best_depth, color="#16a34a", linestyle=":", linewidth=2, alpha=0.85)

    ax.set_xlabel("Complexidade da Árvore (max_depth)", fontsize=11, fontweight="bold", color="#1e293b", labelpad=8)
    ax.set_ylabel(ylabel, fontsize=11, fontweight="bold", color="#1e293b", labelpad=8)
    ax.set_title(title, fontsize=13, fontweight="bold", color="#0f172a", pad=12)
    ax.set_ylim(0.55, 1.05)
    ax.set_xlim(0.5, max_depth + 0.5)
    ax.set_xticks(range(1, max_depth + 1))


def plot_single_metric(
    results_df: pd.DataFrame,
    metric_name: str,
    metric_display: str,
    best_depth: int,
    output_path: str
):
    """
    Gera um gráfico individual de Complexidade × Métrica com curvas de Treinamento e Validação.
    """
    fig, ax = plt.subplots(figsize=(8.5, 5.5), dpi=300)

    depths = results_df["max_depth"]
    train_vals = results_df[f"train_{metric_name}"]
    val_vals = results_df[f"val_{metric_name}"]
    max_d = int(depths.max())

    # Curva de Treinamento (Azul Royal)
    line_train = ax.plot(
        depths, train_vals,
        marker="o", markersize=7, linewidth=2.5,
        color="#2563eb", label="Dados de Treinamento",
        zorder=5
    )

    # Curva de Validação (Coral / Vermelho Carmim)
    line_val = ax.plot(
        depths, val_vals,
        marker="s", markersize=7, linewidth=2.5,
        color="#dc2626", label="Dados de Validação (Hold-Out)",
        zorder=5
    )

    # Destaque no ponto ótimo de validação
    best_val = results_df.loc[results_df["max_depth"] == best_depth, f"val_{metric_name}"].values[0]
    best_train = results_df.loc[results_df["max_depth"] == best_depth, f"train_{metric_name}"].values[0]

    ax.scatter(
        [best_depth], [best_val],
        color="#16a34a", s=130, zorder=6, edgecolor="#ffffff", linewidth=2,
        label=f"Ponto Ótimo (depth={best_depth}, Val={best_val:.3f})"
    )

    # Anotações dos valores sobre os pontos do melhor depth
    ax.annotate(
        f"Val: {best_val:.3f}",
        (best_depth, best_val),
        textcoords="offset points", xytext=(0, -18),
        ha="center", fontsize=9, fontweight="bold", color="#dc2626",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#dc2626", lw=1, alpha=0.9)
    )
    ax.annotate(
        f"Treino: {best_train:.3f}",
        (best_depth, best_train),
        textcoords="offset points", xytext=(0, 10),
        ha="center", fontsize=9, fontweight="bold", color="#2563eb",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#2563eb", lw=1, alpha=0.9)
    )

    title = f"Curva de Complexidade × {metric_display}\nIdentificação de Subajuste e Sobreajuste na Árvore de Decisão"
    ylabel = f"{metric_display} (0.0 a 1.0)"
    style_plot(ax, title, ylabel, best_depth, max_d)

    # Legenda organizada
    ax.legend(loc="lower right", framealpha=0.95, facecolor="white", edgecolor="#cbd5e1", fontsize=9)

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"  → Gráfico salvo: {output_path}")


def plot_all_curves_combined(
    results_df: pd.DataFrame,
    best_depth: int,
    output_path: str
):
    """
    Gera uma figura combinada com os três gráficos lado a lado (3x1).
    """
    fig, axes = plt.subplots(1, 3, figsize=(20, 5.8), dpi=300)
    metrics = [
        ("precision", "Precision", axes[0]),
        ("recall", "Recall", axes[1]),
        ("f1", "F1-Score", axes[2])
    ]
    depths = results_df["max_depth"]
    max_d = int(depths.max())

    for metric_name, metric_display, ax in metrics:
        train_vals = results_df[f"train_{metric_name}"]
        val_vals = results_df[f"val_{metric_name}"]

        ax.plot(
            depths, train_vals,
            marker="o", markersize=6, linewidth=2.2,
            color="#2563eb", label="Treinamento", zorder=5
        )
        ax.plot(
            depths, val_vals,
            marker="s", markersize=6, linewidth=2.2,
            color="#dc2626", label="Validação", zorder=5
        )

        best_val = results_df.loc[results_df["max_depth"] == best_depth, f"val_{metric_name}"].values[0]
        ax.scatter(
            [best_depth], [best_val],
            color="#16a34a", s=110, zorder=6, edgecolor="#ffffff", linewidth=1.5,
            label=f"Ótimo (d={best_depth})"
        )

        style_plot(ax, f"Complexidade × {metric_display}", f"{metric_display}", best_depth, max_d)
        ax.legend(loc="lower right", framealpha=0.92, facecolor="white", edgecolor="#cbd5e1", fontsize=8.5)

    fig.suptitle(
        "Diagnóstico de Complexidade da Árvore de Decisão: Curvas de Validação (Treino vs. Validação)",
        fontsize=15, fontweight="bold", color="#0f172a", y=1.03
    )

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"  → Gráfico combinado salvo: {output_path}")


def print_formatted_summary(results_df: pd.DataFrame, best_depth: int):
    """Exibe um resumo tabular formatado no terminal."""
    print("\n" + "=" * 95)
    print("  RESULTADOS DO TREINAMENTO POR COMPLEXIDADE (max_depth)")
    print("=" * 95)
    header = (
        f"{'Depth':<6} | {'Nós':<5} {'Folhas':<6} | "
        f"{'Prec(Tr)':<8} {'Prec(Val)':<9} | "
        f"{'Rec(Tr)':<8} {'Rec(Val)':<9} | "
        f"{'F1(Tr)':<8} {'F1(Val)':<8} | {'Gap F1':<7} | {'Diagnóstico':<24}"
    )
    print(header)
    print("-" * 95)

    for _, r in results_df.iterrows():
        d = int(r["max_depth"])
        is_best = "★ " if d == best_depth else "  "
        nodes = int(r["n_nodes"])
        leaves = int(r["n_leaves"])
        p_tr, p_vl = r["train_precision"], r["val_precision"]
        r_tr, r_vl = r["train_recall"], r["val_recall"]
        f1_tr, f1_vl = r["train_f1"], r["val_f1"]
        gap = r["generalization_gap_f1"]
        regiao = r["regiao"]

        print(
            f"{is_best}{d:<4} | {nodes:<5} {leaves:<6} | "
            f"{p_tr:<8.3f} {p_vl:<9.3f} | "
            f"{r_tr:<8.3f} {r_vl:<9.3f} | "
            f"{f1_tr:<8.3f} {f1_vl:<8.3f} | {gap:>+6.3f} | {regiao:<24}"
        )
    print("=" * 95)
    print(f"★ Ponto Ótimo de Generalização identificado: max_depth = {best_depth}")
    print(
        f"  - No Treino:    F1 = {results_df.loc[results_df['max_depth']==best_depth, 'train_f1'].values[0]:.3f} "
        f"(Precision: {results_df.loc[results_df['max_depth']==best_depth, 'train_precision'].values[0]:.3f}, "
        f"Recall: {results_df.loc[results_df['max_depth']==best_depth, 'train_recall'].values[0]:.3f})"
    )
    print(
        f"  - Na Validação: F1 = {results_df.loc[results_df['max_depth']==best_depth, 'val_f1'].values[0]:.3f} "
        f"(Precision: {results_df.loc[results_df['max_depth']==best_depth, 'val_precision'].values[0]:.3f}, "
        f"Recall: {results_df.loc[results_df['max_depth']==best_depth, 'val_recall'].values[0]:.3f})"
    )
    overfit_df = results_df[results_df["max_depth"] > best_depth]
    if not overfit_df.empty:
        max_d = overfit_df.iloc[-1]
        print(f"\n⚠️  Evidência de Overfitting a partir de max_depth > {best_depth}:")
        print(f"  - No depth={int(max_d['max_depth'])}, o Treino atinge F1 = {max_d['train_f1']:.3f} (memorização),")
        print(f"    enquanto a Validação cai para F1 = {max_d['val_f1']:.3f} (degradação da generalização).")
    print("=" * 95 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Curvas de Validação e Complexidade para Árvore de Decisão")
    parser.add_argument("--min-depth", type=int, default=1, help="Profundidade mínima a testar (padrão: 1)")
    parser.add_argument("--max-depth", type=int, default=10, help="Profundidade máxima a testar (padrão: 10)")
    parser.add_argument("--test-size", type=float, default=0.3, help="Proporção de teste/validação (padrão: 0.3)")
    parser.add_argument("--random-state", type=int, default=42, help="Seed pseudo-aleatória (padrão: 42)")
    parser.add_argument("--min-samples-leaf", type=int, default=1, help="Mínimo de amostras por folha (padrão: 1)")
    parser.add_argument("--cv", type=int, default=None, help="Número de folds para validação cruzada (opcional)")
    parser.add_argument("--recompute-features", action="store_true", help="Força recálculo dos embeddings SBERT")
    parser.add_argument("--output-dir", type=str, default=None, help="Diretório de saída para os gráficos e CSV")
    args = parser.parse_args()

    # Determinar caminhos de saída
    out_dir = args.output_dir or os.path.join(BASE_DIR, "models")
    os.makedirs(out_dir, exist_ok=True)
    report_assets = os.path.join(BASE_DIR, "report", "assets")

    # 1. Carregar dados (somente TREINO para seleção de hiperparâmetros)
    df = load_or_prepare_features(recompute=args.recompute_features)

    # 2. Executar avaliação de complexidade
    print(f"\nExecutando treino iterativo para max_depth de {args.min_depth} até {args.max_depth}...")
    results_df, best_depth = run_complexity_evaluation(
        df=df,
        min_depth=args.min_depth,
        max_depth=args.max_depth,
        test_size=args.test_size,
        random_state=args.random_state,
        min_samples_leaf=args.min_samples_leaf,
        cv_folds=args.cv
    )

    # 3. Salvar métricas em CSV
    csv_report_path = os.path.join(out_dir, "complexity_metrics.csv")
    results_df.to_csv(csv_report_path, index=False)
    if os.path.exists(report_assets):
        results_df.to_csv(os.path.join(report_assets, "complexity_metrics.csv"), index=False)
    print(f"✓ Tabela de métricas salva em: {csv_report_path}")

    # 4. Gerar os 3 gráficos separados solicitados
    print("\nGerando gráficos separados...")
    metrics_to_plot = [
        ("precision", "Precision", "complexity_precision.png"),
        ("recall", "Recall", "complexity_recall.png"),
        ("f1", "F1-Score", "complexity_f1.png")
    ]

    for metric_key, metric_title, filename in metrics_to_plot:
        dest_path = os.path.join(out_dir, filename)
        plot_single_metric(results_df, metric_key, metric_title, best_depth, dest_path)
        if os.path.exists(report_assets):
            import shutil
            shutil.copy(dest_path, os.path.join(report_assets, filename))

    # 5. Gerar gráfico combinado (3 em 1)
    combined_filename = "complexity_curves_all.png"
    dest_combined = os.path.join(out_dir, combined_filename)
    plot_all_curves_combined(results_df, best_depth, dest_combined)
    if os.path.exists(report_assets):
        import shutil
        shutil.copy(dest_combined, os.path.join(report_assets, combined_filename))

    # 6. Exibir resumo textual
    print_formatted_summary(results_df, best_depth)


if __name__ == "__main__":
    main()
