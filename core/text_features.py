"""Geração única e reprodutível das features textuais dos classificadores.

Este módulo não é um ponto de entrada: ele é chamado exclusivamente pelos
scripts ``train.py`` das famílias de modelos. Manter a transformação aqui
garante que todos os classificadores sejam treinados com o mesmo score SBERT.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import torch
from sentence_transformers import SentenceTransformer, util

from core.decision_tree import avaliar_area, avaliar_nivel, avaliar_normas

SBERT_MODEL_NAME = "rufimelo/bert-large-portuguese-cased-sts"
PREPROCESS_VERSION = "sbert-raw-whitespace-v1"
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REQUIRED_COLUMNS = {
    "score_sbert", "proporcao_carga", "passa_filtros", "preprocess_version",
    "modo_amostragem",
}


def normalizar_ementa(texto: object) -> str:
    """Conserva a redação da ementa e normaliza somente espaços em branco.

    O modelo SBERT é *cased* e foi treinado para textos naturais; por isso não
    aplicamos lowercase, remoção de stopwords nem lematização.
    """
    if not isinstance(texto, str):
        return ""
    return re.sub(r"\s+", " ", texto).strip()


def _passa_filtros(row: pd.Series) -> bool:
    return (
        avaliar_normas(
            carga_horaria_origem=row["carga_horaria_origem"],
            carga_horaria_destino=row["carga_horaria_destino"],
            nota=row["nota_origem"],
            anos_desde_conclusao=row["anos_desde_conclusao"],
            credenciado_mec=row["credenciado_mec"],
        )
        and avaliar_area(row["area_origem"], row["area_destino"], row.get("id"))
        and avaliar_nivel(row["disciplina_origem"], row["disciplina_destino"])
    )


def preparar_features(
    df: pd.DataFrame, model: SentenceTransformer, aplicar_filtros: bool = True
) -> pd.DataFrame:
    """Calcula o score SBERT, opcionalmente após os filtros institucionais."""
    features = df.copy()
    features["passa_filtros"] = features.apply(_passa_filtros, axis=1)
    if aplicar_filtros:
        features = features.loc[features["passa_filtros"]].copy()
    features["proporcao_carga"] = (
        features["carga_horaria_origem"] / features["carga_horaria_destino"]
    ).round(4)
    features["ementa_origem_normalizada"] = features["ementa_origem"].map(normalizar_ementa)
    features["ementa_destino_normalizada"] = features["ementa_destino"].map(normalizar_ementa)

    origem = model.encode(
        features["ementa_origem_normalizada"].tolist(),
        convert_to_tensor=True,
        batch_size=32,
    )
    destino = model.encode(
        features["ementa_destino_normalizada"].tolist(),
        convert_to_tensor=True,
        batch_size=32,
    )
    features["score_sbert"] = [
        float(util.cos_sim(origem[index], destino[index]))
        for index in range(len(features))
    ]
    features["preprocess_version"] = PREPROCESS_VERSION
    features["modo_amostragem"] = "elegiveis" if aplicar_filtros else "todos_os_pares"
    return features


def _cache_atual(path: Path, raw_path: Path, modo_amostragem: str) -> bool:
    if not path.exists():
        return False
    if path.stat().st_mtime < raw_path.stat().st_mtime:
        return False
    columns = set(pd.read_csv(path, nrows=1).columns)
    if not REQUIRED_COLUMNS.issubset(columns):
        return False
    version = pd.read_csv(path, usecols=["preprocess_version"])["preprocess_version"]
    mode = pd.read_csv(path, usecols=["modo_amostragem"])["modo_amostragem"]
    return (
        not version.empty
        and version.eq(PREPROCESS_VERSION).all()
        and mode.eq(modo_amostragem).all()
    )


def garantir_features_processadas(
    force: bool = False, aplicar_filtros: bool = True
) -> tuple[Path, Path]:
    """Cria ou valida os caches das três famílias no modo de amostragem pedido."""
    raw_paths = {
        "train": DATA_DIR / "dataset_pares_train.csv",
        "test": DATA_DIR / "dataset_pares_test.csv",
    }
    cache_paths = {
        name: DATA_DIR / f"features_tree_{name}.csv" for name in raw_paths
    }
    absent = [str(path) for path in raw_paths.values() if not path.exists()]
    if absent:
        raise FileNotFoundError("Splits não encontrados. Execute scripts/gerar_dataset.py: " + ", ".join(absent))
    modo_amostragem = "elegiveis" if aplicar_filtros else "todos_os_pares"
    if not force and all(
        _cache_atual(cache_paths[name], raw_paths[name], modo_amostragem) for name in raw_paths
    ):
        return cache_paths["train"], cache_paths["test"]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(
        f"Gerando features SBERT padronizadas ({SBERT_MODEL_NAME}, dispositivo: {device}, "
        f"modo: {modo_amostragem})..."
    )
    model = SentenceTransformer(SBERT_MODEL_NAME, device=device)
    for name, raw_path in raw_paths.items():
        features = preparar_features(
            pd.read_csv(raw_path), model, aplicar_filtros=aplicar_filtros
        )
        features.to_csv(cache_paths[name], index=False)
        print(f"  {name}: {len(features)} pares elegíveis salvos em {cache_paths[name]}")
    return cache_paths["train"], cache_paths["test"]
