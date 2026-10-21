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
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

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


def save_results(results: pd.DataFrame, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "metricas_holdout.csv"
    results.to_csv(path, index=False)
    return path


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
