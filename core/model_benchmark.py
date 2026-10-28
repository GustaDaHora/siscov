"""Utilitários compartilhados para o benchmark de classificadores.

As regras institucionais são aplicadas antes desta etapa. Este módulo recebe
somente os pares elegíveis e prevê ``equivalencia_conteudo``; ele nunca usa
campos que revelam o parecer humano, como ``motivo`` ou ``fonte``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.base import clone

from core.decision_tree import get_level

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
NUMERIC_COLUMNS = [
    "score_sbert",
    "proporcao_carga",
    "diferenca_carga_relativa",
    "mesma_area",
    "diferenca_nivel",
]
CATEGORICAL_COLUMNS = ["area_origem", "area_destino"]
TARGET_COLUMN = "equivalencia_conteudo"


def _load_cached_split(path: Path) -> pd.DataFrame:
    """Carrega features de uma configuração experimental específica."""
    if not path.exists():
        raise FileNotFoundError(
            f"{path} não encontrado. Gere o dataset e as features SBERT antes do benchmark."
        )
    df = pd.read_csv(path)
    required = {"score_sbert", TARGET_COLUMN, "proporcao_carga", "preprocess_version", "modo_amostragem", "carga_horaria_origem",
                "carga_horaria_destino", "area_origem", "area_destino",
                "disciplina_origem", "disciplina_destino"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Features incompletas em {path}: faltam {sorted(missing)}")
    return df


def make_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Cria atributos tabulares estáveis a partir do score semântico e metadados."""
    features = pd.DataFrame(index=df.index)
    features["score_sbert"] = pd.to_numeric(df["score_sbert"], errors="coerce")
    features["proporcao_carga"] = pd.to_numeric(df["proporcao_carga"], errors="coerce")
    carga_destino = pd.to_numeric(df["carga_horaria_destino"], errors="coerce").replace(0, np.nan)
    features["diferenca_carga_relativa"] = (
        pd.to_numeric(df["carga_horaria_origem"], errors="coerce") - carga_destino
    ) / carga_destino
    features["mesma_area"] = (df["area_origem"] == df["area_destino"]).astype(int)
    features["diferenca_nivel"] = [
        get_level(origem) - get_level(destino)
        for origem, destino in zip(df["disciplina_origem"], df["disciplina_destino"])
    ]
    features["area_origem"] = df["area_origem"].fillna("DESCONHECIDA")
    features["area_destino"] = df["area_destino"].fillna("DESCONHECIDA")
    return features[NUMERIC_COLUMNS + CATEGORICAL_COLUMNS]


def load_train_test(train_path: Path, test_path: Path) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series, pd.DataFrame, pd.DataFrame]:
    """Retorna treino e hold-out fixo, com o rótulo de conteúdo."""
    train, test = _load_cached_split(train_path), _load_cached_split(test_path)
    return (
        make_feature_frame(train), train[TARGET_COLUMN].astype(int),
        make_feature_frame(test), test[TARGET_COLUMN].astype(int),
        train, test,
    )


def make_preprocessor(scale_numeric: bool) -> ColumnTransformer:
    """Ajusta transformações apenas dentro do Pipeline de cada modelo."""
    numeric_steps = [("imputer", SimpleImputer(strategy="median"))]
    if scale_numeric:
        numeric_steps.append(("scaler", StandardScaler()))
    return ColumnTransformer(
        transformers=[
            ("numeric", Pipeline(numeric_steps), NUMERIC_COLUMNS),
            ("categorical", Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore")),
            ]), CATEGORICAL_COLUMNS),
        ]
    )


def _metrics(y_true: pd.Series, probabilities: np.ndarray) -> dict[str, float | int]:
    """Calcula métricas de classificação para uma única partição."""
    predictions = (probabilities >= 0.5).astype(int)
    return {
        "precision": precision_score(y_true, predictions, zero_division=0),
        "recall": recall_score(y_true, predictions, zero_division=0),
        "f1": f1_score(y_true, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y_true, probabilities),
        "pr_auc": average_precision_score(y_true, probabilities),
        "falsos_positivos": int(((predictions == 1) & (y_true.to_numpy() == 0)).sum()),
    }


def evaluate_models(models: dict[str, object], scale_numeric: bool, train_path: Path, test_path: Path) -> tuple[pd.DataFrame, dict[str, Pipeline]]:
    """Treina no split de treino e mede treino e hold-out sem misturá-los."""
    x_train, y_train, x_test, y_test, train, test = load_train_test(train_path, test_path)
    metadata_columns = ["modo_amostragem", "encoder", "preprocessamento"]
    metadata_values = {column: set(train[column]) | set(test[column]) for column in metadata_columns}
    if any(len(values) != 1 for values in metadata_values.values()):
        raise ValueError("Os caches de treino e teste pertencem a experimentos diferentes.")
    metadata = {column: next(iter(values)) for column, values in metadata_values.items()}
    records, fitted = [], {}
    for name, estimator in models.items():
        pipeline = Pipeline([
            ("preprocess", make_preprocessor(scale_numeric)),
            ("model", estimator),
        ])
        pipeline.fit(x_train, y_train)
        train_metrics = _metrics(y_train, pipeline.predict_proba(x_train)[:, 1])
        test_metrics = _metrics(y_test, pipeline.predict_proba(x_test)[:, 1])
        record = {
            "modelo": name,
            **metadata,
            "amostras_treino": len(y_train),
            "amostras_teste": len(y_test),
        }
        record.update({f"treino_{key}": value for key, value in train_metrics.items()})
        record.update({f"teste_{key}": value for key, value in test_metrics.items()})
        records.append(record)
        fitted[name] = pipeline
    return pd.DataFrame(records).sort_values(
        ["teste_falsos_positivos", "teste_precision", "teste_f1"],
        ascending=[True, False, False],
    ), fitted


def evaluate_models_stratified_group_cv(
    models: dict[str, object], scale_numeric: bool, dataset_path: Path, n_splits: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Avalia modelos por StratifiedGroupKFold sem tocar no hold-out.

    Cada disciplina de destino pertence a um único fold de validação. Como o
    pré-processador fica dentro do Pipeline, imputação, escala e codificação
    categórica são aprendidas apenas com a partição de treino de cada fold.
    """
    dataset = _load_cached_split(dataset_path)
    metadata_columns = ["modo_amostragem", "encoder", "preprocessamento"]
    metadata_values = {column: set(dataset[column]) for column in metadata_columns}
    if any(len(values) != 1 for values in metadata_values.values()):
        raise ValueError("O cache de CV contém mais de uma configuração experimental.")
    metadata = {column: next(iter(values)) for column, values in metadata_values.items()}

    x = make_feature_frame(dataset)
    y = dataset[TARGET_COLUMN].astype(int)
    groups = dataset["disciplina_destino"].astype(str)
    if groups.nunique() < n_splits:
        raise ValueError(f"Há apenas {groups.nunique()} disciplinas de destino para {n_splits} folds.")
    if y.value_counts().min() < n_splits:
        raise ValueError("A classe minoritária não possui exemplos suficientes para o número de folds solicitado.")

    splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=42)
    splits = list(splitter.split(x, y, groups))
    records, oof_records = [], []
    for name, estimator in models.items():
        for fold, (train_idx, valid_idx) in enumerate(splits, start=1):
            train_groups = set(groups.iloc[train_idx])
            valid_groups = set(groups.iloc[valid_idx])
            if not train_groups.isdisjoint(valid_groups):
                raise RuntimeError("Vazamento de disciplina_destino entre treino e validação.")
            if y.iloc[valid_idx].nunique() < 2:
                raise ValueError(
                    f"Fold {fold} não contém as duas classes; reduza n_splits ou revise os grupos."
                )
            pipeline = Pipeline([
                ("preprocess", make_preprocessor(scale_numeric)),
                ("model", clone(estimator)),
            ])
            pipeline.fit(x.iloc[train_idx], y.iloc[train_idx])
            probabilities = pipeline.predict_proba(x.iloc[valid_idx])[:, 1]
            metrics = _metrics(y.iloc[valid_idx], probabilities)
            records.append({
                "modelo": name, "fold": fold, "amostras_treino": len(train_idx),
                "amostras_validacao": len(valid_idx), "grupos_treino": len(train_groups),
                "grupos_validacao": len(valid_groups), **metadata, **metrics,
            })
            oof_records.extend({
                "modelo": name, "fold": fold, "id": dataset.iloc[index]["id"],
                "grupo_disciplina_destino": groups.iloc[index], "y_true": int(y.iloc[index]),
                "probabilidade": probability, "predicao": int(probability >= 0.5),
            } for index, probability in zip(valid_idx, probabilities))

    fold_results = pd.DataFrame(records)
    oof_results = pd.DataFrame(oof_records)
    summary_records = []
    metric_columns = ["precision", "recall", "f1", "roc_auc", "pr_auc", "falsos_positivos"]
    for name in models:
        folds = fold_results.loc[fold_results["modelo"] == name]
        oof = oof_results.loc[oof_results["modelo"] == name]
        overall = _metrics(oof["y_true"], oof["probabilidade"].to_numpy())
        record = {"modelo": name, "n_splits": n_splits, "amostras": len(oof), "grupos": groups.nunique(), **metadata}
        record.update({f"media_{metric}": folds[metric].mean() for metric in metric_columns})
        record.update({f"desvio_padrao_{metric}": folds[metric].std(ddof=1) for metric in metric_columns})
        record.update({f"oof_{metric}": value for metric, value in overall.items()})
        summary_records.append(record)
    return pd.DataFrame(summary_records), fold_results, oof_results


def save_results(results: pd.DataFrame, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "metricas_holdout.csv"
    results.to_csv(path, index=False)
    return path


def save_cv_results(summary: pd.DataFrame, folds: pd.DataFrame, oof: pd.DataFrame, output_dir: Path) -> tuple[Path, Path, Path]:
    """Salva a CV em arquivos próprios, preservando ``metricas_holdout.csv``."""
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "metricas_cv_resumo.csv"
    folds_path = output_dir / "metricas_cv_folds.csv"
    oof_path = output_dir / "predicoes_cv_oof.csv"
    summary.to_csv(summary_path, index=False)
    folds.to_csv(folds_path, index=False)
    oof.to_csv(oof_path, index=False)
    return summary_path, folds_path, oof_path


def plot_holdout_vs_cv(
    holdout: pd.DataFrame, cv_summary: pd.DataFrame, cv_folds: pd.DataFrame,
    oof: pd.DataFrame, output_dir: Path, family_name: str,
) -> list[Path]:
    """Gera gráficos para interpretar e confrontar hold-out e CV agrupada."""
    chart_dir = output_dir / "graficos"
    chart_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    display_names = lambda values: [value.replace("_", " ").title() for value in values]
    metric_specs = [
        ("precision", "Precisão"), ("recall", "Recall"), ("f1", "F1-score"),
        ("roc_auc", "ROC-AUC"), ("pr_auc", "PR-AUC"),
    ]
    common_models = [name for name in holdout["modelo"] if name in set(cv_summary["modelo"])]
    holdout_indexed = holdout.set_index("modelo")
    summary_indexed = cv_summary.set_index("modelo")

    # 1. Comparação direta: teste hold-out contra predições OOF de todos os folds.
    fig, axes = plt.subplots(2, 3, figsize=(16, 8), dpi=160)
    positions = np.arange(len(common_models))
    width = 0.36
    for ax, (key, title) in zip(axes.flat, metric_specs):
        holdout_values = [holdout_indexed.loc[name, f"teste_{key}"] for name in common_models]
        cv_values = [summary_indexed.loc[name, f"oof_{key}"] for name in common_models]
        bars_holdout = ax.bar(positions - width / 2, holdout_values, width, label="Teste hold-out", color="#dc2626")
        bars_cv = ax.bar(positions + width / 2, cv_values, width, label="CV: predições OOF", color="#2563eb")
        ax.bar_label(bars_holdout, fmt="%.2f", padding=2, fontsize=8)
        ax.bar_label(bars_cv, fmt="%.2f", padding=2, fontsize=8)
        ax.set_title(title)
        ax.set_ylim(0, 1.12)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.set_xticks(positions, display_names(common_models), rotation=12, ha="right", fontsize=8)
    fp_holdout = [holdout_indexed.loc[name, "teste_falsos_positivos"] for name in common_models]
    fp_cv = [summary_indexed.loc[name, "oof_falsos_positivos"] for name in common_models]
    ax = axes.flat[-1]
    bars_holdout = ax.bar(positions - width / 2, fp_holdout, width, label="Teste hold-out", color="#dc2626")
    bars_cv = ax.bar(positions + width / 2, fp_cv, width, label="CV: predições OOF", color="#2563eb")
    ax.bar_label(bars_holdout, fmt="%.0f", padding=2, fontsize=8)
    ax.bar_label(bars_cv, fmt="%.0f", padding=2, fontsize=8)
    ax.set_title("Falsos positivos")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.set_xticks(positions, display_names(common_models), rotation=12, ha="right", fontsize=8)
    axes.flat[0].legend(loc="lower left")
    fig.suptitle(f"{family_name} — teste hold-out vs. validação cruzada", fontsize=14, fontweight="bold")
    fig.tight_layout()
    path = chart_dir / "comparacao_holdout_vs_cv.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    saved.append(path)

    # 2. Variação entre os folds: evidencia estabilidade, além da média da CV.
    fig, axes = plt.subplots(2, 3, figsize=(16, 8), dpi=160)
    for ax, (key, title) in zip(axes.flat, metric_specs):
        for name in common_models:
            values = cv_folds.loc[cv_folds["modelo"] == name].sort_values("fold")
            ax.plot(values["fold"], values[key], marker="o", linewidth=1.8, label=name.replace("_", " ").title())
        ax.set_title(title)
        ax.set_xlabel("Fold")
        ax.set_ylim(0, 1.08)
        ax.set_xticks(sorted(cv_folds["fold"].unique()))
        ax.grid(linestyle=":", alpha=0.5)
    ax = axes.flat[-1]
    for name in common_models:
        values = cv_folds.loc[cv_folds["modelo"] == name].sort_values("fold")
        ax.plot(values["fold"], values["falsos_positivos"], marker="o", linewidth=1.8, label=name.replace("_", " ").title())
    ax.set_title("Falsos positivos")
    ax.set_xlabel("Fold")
    ax.set_xticks(sorted(cv_folds["fold"].unique()))
    ax.grid(linestyle=":", alpha=0.5)
    axes.flat[0].legend(loc="best", fontsize=8)
    fig.suptitle(f"{family_name} — estabilidade entre folds da CV", fontsize=14, fontweight="bold")
    fig.tight_layout()
    path = chart_dir / "metricas_cv_por_fold.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    saved.append(path)

    # 3. Matrizes de confusão construídas com todas as predições OOF.
    fig, axes = plt.subplots(1, len(common_models), figsize=(5 * len(common_models), 4.5), dpi=160, squeeze=False)
    for ax, name in zip(axes.flat, common_models):
        values = oof.loc[oof["modelo"] == name]
        matrix = confusion_matrix(values["y_true"], values["predicao"], labels=[0, 1])
        image = ax.imshow(matrix, cmap="Blues")
        for row in range(2):
            for column in range(2):
                ax.text(column, row, str(matrix[row, column]), ha="center", va="center", fontsize=13,
                        color="white" if matrix[row, column] > matrix.max() / 2 else "black")
        ax.set_xticks([0, 1], ["Não equivalente", "Equivalente"], rotation=18, ha="right")
        ax.set_yticks([0, 1], ["Não equivalente", "Equivalente"])
        ax.set_xlabel("Predição")
        ax.set_ylabel("Classe real")
        ax.set_title(name.replace("_", " ").title())
        fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    fig.suptitle(f"{family_name} — matrizes de confusão das predições OOF", fontsize=14, fontweight="bold")
    fig.tight_layout()
    path = chart_dir / "matrizes_confusao_cv_oof.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    saved.append(path)

    # 4. Separação das probabilidades OOF entre as classes reais.
    fig, axes = plt.subplots(1, len(common_models), figsize=(5 * len(common_models), 4), dpi=160, squeeze=False)
    bins = np.linspace(0, 1, 16)
    for ax, name in zip(axes.flat, common_models):
        values = oof.loc[oof["modelo"] == name]
        ax.hist(values.loc[values["y_true"] == 0, "probabilidade"], bins=bins, alpha=0.7, color="#dc2626", label="Não equivalente")
        ax.hist(values.loc[values["y_true"] == 1, "probabilidade"], bins=bins, alpha=0.7, color="#2563eb", label="Equivalente")
        ax.axvline(0.5, color="black", linestyle="--", linewidth=1, label="Limiar 0,50")
        ax.set_xlim(0, 1)
        ax.set_xlabel("Probabilidade prevista")
        ax.set_ylabel("Quantidade de pares")
        ax.set_title(name.replace("_", " ").title())
        ax.legend(fontsize=8)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
    fig.suptitle(f"{family_name} — distribuição das probabilidades OOF", fontsize=14, fontweight="bold")
    fig.tight_layout()
    path = chart_dir / "distribuicao_probabilidades_cv_oof.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    saved.append(path)
    return saved


def plot_train_test_metrics(results: pd.DataFrame, output_dir: Path, family_name: str) -> list[Path]:
    """Gera barras comparativas de treino/teste para cada métrica do benchmark."""
    chart_dir = output_dir / "graficos"
    chart_dir.mkdir(parents=True, exist_ok=True)
    metrics = [
        ("precision", "Precisão", "0 a 1"),
        ("recall", "Recall", "0 a 1"),
        ("f1", "F1-score", "0 a 1"),
        ("roc_auc", "ROC-AUC", "0 a 1"),
        ("pr_auc", "PR-AUC", "0 a 1"),
        ("falsos_positivos", "Falsos positivos", "quantidade"),
    ]
    labels = results["modelo"].str.replace("_", " ").str.title().tolist()
    positions = np.arange(len(labels))
    width = 0.36
    saved = []

    for key, title, unit in metrics:
        fig, ax = plt.subplots(figsize=(9, 5), dpi=160)
        train_values = results[f"treino_{key}"].to_numpy()
        test_values = results[f"teste_{key}"].to_numpy()
        bars_train = ax.bar(positions - width / 2, train_values, width, label="Treinamento", color="#2563eb")
        bars_test = ax.bar(positions + width / 2, test_values, width, label="Teste hold-out", color="#dc2626")
        ax.bar_label(bars_train, fmt="%.2f" if key != "falsos_positivos" else "%.0f", padding=3, fontsize=8)
        ax.bar_label(bars_test, fmt="%.2f" if key != "falsos_positivos" else "%.0f", padding=3, fontsize=8)
        ax.set_xticks(positions, labels, rotation=12, ha="right")
        ax.set_ylabel(unit)
        ax.set_title(f"{family_name} — {title}: treinamento vs. teste")
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        if key != "falsos_positivos":
            ax.set_ylim(0, 1.12)
        ax.legend()
        fig.tight_layout()
        path = chart_dir / f"{key}_treino_vs_teste.png"
        fig.savefig(path, bbox_inches="tight")
        plt.close(fig)
        saved.append(path)

    fig, axes = plt.subplots(2, 3, figsize=(15, 8), dpi=160)
    for ax, (key, title, unit) in zip(axes.flat, metrics):
        ax.bar(positions - width / 2, results[f"treino_{key}"], width, label="Treinamento", color="#2563eb")
        ax.bar(positions + width / 2, results[f"teste_{key}"], width, label="Teste", color="#dc2626")
        ax.set_title(title)
        ax.set_xticks(positions, labels, rotation=12, ha="right", fontsize=8)
        ax.set_ylabel(unit)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        if key != "falsos_positivos":
            ax.set_ylim(0, 1.12)
    axes[0, 0].legend(loc="lower left")
    fig.suptitle(f"{family_name} — comparação geral: treinamento vs. teste", fontsize=14, fontweight="bold")
    fig.tight_layout()
    combined_path = chart_dir / "comparacao_geral_treino_vs_teste.png"
    fig.savefig(combined_path, bbox_inches="tight")
    plt.close(fig)
    saved.append(combined_path)
    return saved
