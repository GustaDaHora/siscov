"""Features semânticas reproduzíveis para experimentos de covalidação."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import torch
from sentence_transformers import SentenceTransformer, util

from core.decision_tree import avaliar_area, avaliar_nivel, avaliar_normas

ENCODERS = {
    "bert_sts": "rufimelo/bert-large-portuguese-cased-sts",
    "minilm": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    "mpnet": "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
    "e5": "intfloat/multilingual-e5-base",
    "bge_m3": "BAAI/bge-m3",
}
SBERT_MODEL_NAME = ENCODERS["bert_sts"]  # compatibilidade com scripts diagnósticos legados
PREPROCESSAMENTOS = ("sem_spacy", "com_spacy")
PREPROCESS_VERSION = "experimentos-encoders-v1"
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
FEATURES_DIR = DATA_DIR / "features_experimentos"
REQUIRED_COLUMNS = {
    "score_sbert", "proporcao_carga", "passa_filtros", "preprocess_version",
    "modo_amostragem", "encoder", "preprocessamento",
}


@dataclass(frozen=True)
class Experimento:
    encoder: str
    preprocessamento: str
    modo_amostragem: str

    @property
    def nome(self) -> str:
        return f"{self.encoder}__{self.preprocessamento}__{self.modo_amostragem}"


def normalizar_ementa(texto: object) -> str:
    """Normaliza somente espaços, preservando o texto natural do encoder."""
    if not isinstance(texto, str):
        return ""
    return re.sub(r"\s+", " ", texto).strip()


_spacy_model = None


def _get_spacy_model(spacy_module):
    global _spacy_model
    if _spacy_model is None:
        _spacy_model = spacy_module.load("pt_core_news_lg", disable=["ner", "parser"])
    return _spacy_model


def preprocessar_com_spacy(texto: object) -> str:
    """Lematiza e remove stopwords/pontuação para o braço experimental spaCy."""
    texto_normalizado = normalizar_ementa(texto)
    if not texto_normalizado:
        return ""
    try:
        import spacy
        nlp = _get_spacy_model(spacy)
    except OSError as error:
        raise RuntimeError(
            "O experimento com_spacy requer pt_core_news_lg instalado."
        ) from error
    doc = nlp(texto_normalizado.lower())
    return " ".join(
        token.lemma_ for token in doc
        if not token.is_stop and not token.is_punct and not token.is_space
    )


def preprocessar_ementa(texto: object, preprocessamento: str) -> str:
    if preprocessamento == "sem_spacy":
        return normalizar_ementa(texto)
    if preprocessamento == "com_spacy":
        return preprocessar_com_spacy(texto)
    raise ValueError(f"Pré-processamento desconhecido: {preprocessamento}")


def _formatar_entrada_encoder(textos: pd.Series, encoder: str, origem: bool) -> list[str]:
    """Aplica o protocolo de entrada exigido por encoders específicos."""
    valores = textos.tolist()
    if encoder == "e5":
        prefixo = "query: " if origem else "passage: "
        return [prefixo + texto for texto in valores]
    return valores


def _passa_filtros(row: pd.Series) -> bool:
    return (
        avaliar_normas(row["carga_horaria_origem"], row["carga_horaria_destino"], row["nota_origem"], row["anos_desde_conclusao"], row["credenciado_mec"])
        and avaliar_area(row["area_origem"], row["area_destino"], row.get("id"))
        and avaliar_nivel(row["disciplina_origem"], row["disciplina_destino"])
    )


def preparar_features(df: pd.DataFrame, model: SentenceTransformer, experimento: Experimento, aplicar_filtros: bool) -> pd.DataFrame:
    """Aplica uma configuração e calcula scores para um único split fixo."""
    features = df.copy()
    features["passa_filtros"] = features.apply(_passa_filtros, axis=1)
    if aplicar_filtros:
        features = features.loc[features["passa_filtros"]].copy()
    features["proporcao_carga"] = (features["carga_horaria_origem"] / features["carga_horaria_destino"]).round(4)
    features["ementa_origem_processada"] = features["ementa_origem"].map(lambda value: preprocessar_ementa(value, experimento.preprocessamento))
    features["ementa_destino_processada"] = features["ementa_destino"].map(lambda value: preprocessar_ementa(value, experimento.preprocessamento))
    origem = model.encode(_formatar_entrada_encoder(features["ementa_origem_processada"], experimento.encoder, origem=True), convert_to_tensor=True, batch_size=32)
    destino = model.encode(_formatar_entrada_encoder(features["ementa_destino_processada"], experimento.encoder, origem=False), convert_to_tensor=True, batch_size=32)
    features["score_sbert"] = [float(util.cos_sim(origem[index], destino[index])) for index in range(len(features))]
    features["preprocess_version"] = PREPROCESS_VERSION
    features["modo_amostragem"] = experimento.modo_amostragem
    features["encoder"] = experimento.encoder
    features["preprocessamento"] = experimento.preprocessamento
    return features


def _cache_paths(experimento: Experimento) -> dict[str, Path]:
    directory = FEATURES_DIR / experimento.nome
    return {"train": directory / "train.csv", "test": directory / "test.csv"}


def _cache_path_completo(experimento: Experimento) -> Path:
    """Cache exclusivo da validação cruzada, sem reutilizar o hold-out."""
    return FEATURES_DIR / experimento.nome / "completo_cv.csv"


def _cache_atual(path: Path, raw_path: Path, experimento: Experimento) -> bool:
    if not path.exists() or path.stat().st_mtime < raw_path.stat().st_mtime:
        return False
    columns = set(pd.read_csv(path, nrows=1).columns)
    if not REQUIRED_COLUMNS.issubset(columns):
        return False
    metadata = pd.read_csv(path, usecols=["preprocess_version", "modo_amostragem", "encoder", "preprocessamento"])
    return not metadata.empty and (
        metadata["preprocess_version"].eq(PREPROCESS_VERSION).all()
        and metadata["modo_amostragem"].eq(experimento.modo_amostragem).all()
        and metadata["encoder"].eq(experimento.encoder).all()
        and metadata["preprocessamento"].eq(experimento.preprocessamento).all()
    )


def garantir_features_processadas(encoder: str, preprocessamento: str, force: bool = False, aplicar_filtros: bool = True) -> tuple[Path, Path, Experimento]:
    """Gera/recupera features isoladas por encoder, pré-processamento e amostra."""
    if encoder not in ENCODERS:
        raise ValueError(f"Encoder desconhecido: {encoder}. Opções: {', '.join(ENCODERS)}")
    if preprocessamento not in PREPROCESSAMENTOS:
        raise ValueError(f"Pré-processamento desconhecido: {preprocessamento}")
    mode = "elegiveis" if aplicar_filtros else "todos_os_pares"
    experimento = Experimento(encoder, preprocessamento, mode)
    raw_paths = {"train": DATA_DIR / "dataset_pares_train.csv", "test": DATA_DIR / "dataset_pares_test.csv"}
    absent = [str(path) for path in raw_paths.values() if not path.exists()]
    if absent:
        raise FileNotFoundError("Splits não encontrados. Execute scripts/gerar_dataset.py: " + ", ".join(absent))
    cache_paths = _cache_paths(experimento)
    if not force and all(_cache_atual(cache_paths[name], raw_paths[name], experimento) for name in raw_paths):
        return cache_paths["train"], cache_paths["test"], experimento

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Gerando features: {experimento.nome} ({ENCODERS[encoder]}, {device})")
    model = SentenceTransformer(ENCODERS[encoder], device=device)
    for name, raw_path in raw_paths.items():
        features = preparar_features(pd.read_csv(raw_path), model, experimento, aplicar_filtros)
        cache_paths[name].parent.mkdir(parents=True, exist_ok=True)
        features.to_csv(cache_paths[name], index=False)
        print(f"  {name}: {len(features)} pares em {cache_paths[name]}")
    return cache_paths["train"], cache_paths["test"], experimento


def garantir_features_completas_cv(encoder: str, preprocessamento: str, force: bool = False,
                                   aplicar_filtros: bool = True) -> tuple[Path, Experimento]:
    """Gera/recupera features de todos os pares para validação cruzada.

    Este caminho não lê nem altera os caches ``train.csv`` e ``test.csv`` do
    hold-out. Os encoders são pré-treinados e congelados; somente as etapas
    que aprendem com dados (imputação, escala, one-hot e classificador) são
    ajustadas dentro de cada fold no benchmark.
    """
    if encoder not in ENCODERS:
        raise ValueError(f"Encoder desconhecido: {encoder}. Opções: {', '.join(ENCODERS)}")
    if preprocessamento not in PREPROCESSAMENTOS:
        raise ValueError(f"Pré-processamento desconhecido: {preprocessamento}")

    mode = "elegiveis" if aplicar_filtros else "todos_os_pares"
    experimento = Experimento(encoder, preprocessamento, mode)
    raw_path = DATA_DIR / "dataset_pares.csv"
    if not raw_path.exists():
        raise FileNotFoundError(f"Dataset completo não encontrado: {raw_path}")
    cache_path = _cache_path_completo(experimento)
    if not force and _cache_atual(cache_path, raw_path, experimento):
        return cache_path, experimento

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Gerando features CV: {experimento.nome} ({ENCODERS[encoder]}, {device})")
    model = SentenceTransformer(ENCODERS[encoder], device=device)
    features = preparar_features(pd.read_csv(raw_path), model, experimento, aplicar_filtros)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(cache_path, index=False)
    print(f"  completo_cv: {len(features)} pares em {cache_path}")
    return cache_path, experimento
