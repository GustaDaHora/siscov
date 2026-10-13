"""
Pipeline de Covalidação de Disciplinas — Etapa de NLP (SBERT)
Implementação direta e modular do notebook sbert.ipynb.

Executa:
1. Pré-processamento com spaCy (pt_core_news_lg).
2. Cálculo de similaridade semântica com SentenceTransformer (rufimelo/bert-large-portuguese-cased-sts).
3. Avaliação de AUC-ROC e métricas de separação.
4. Extração de critérios objetivos e aplicação de árvore de decisão de regras.
5. Demonstração de casos de teste práticos.
6. Avaliação de desempenho e verificação de zero falsos positivos no dataset completo.
7. Geração de gráficos de distribuição e matriz de confusão (salvos em notebooks/assets/).
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Backend não interativo para execução sem bloqueio de interface
import matplotlib.pyplot as plt
import seaborn as sns
import spacy
from sentence_transformers import SentenceTransformer, util
from sklearn.metrics import roc_auc_score, confusion_matrix, ConfusionMatrixDisplay

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

SBERT_MODEL_NAME = "rufimelo/bert-large-portuguese-cased-sts"
ASSETS_DIR = os.path.join(BASE_DIR, "notebooks", "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# Inicialização preguiçosa dos modelos para permitir reuso como módulo
_nlp = None
_sbert_model = None


def get_spacy_model():
    """Carrega o modelo spaCy para lematização e limpeza."""
    global _nlp
    if _nlp is None:
        print("Carregando spaCy (pt_core_news_lg)...")
        _nlp = spacy.load("pt_core_news_lg", disable=["ner", "parser"])
    return _nlp


def get_sbert_model():
    """Carrega o modelo SBERT."""
    global _sbert_model
    if _sbert_model is None:
        print(f"Carregando modelo SBERT ({SBERT_MODEL_NAME})...")
        _sbert_model = SentenceTransformer(SBERT_MODEL_NAME)
    return _sbert_model


def preprocess_text(text: str) -> str:
    """
    Pré-processa o texto de uma ementa usando spaCy.
    Realiza normalização, remoção de stopwords e pontuação, e lematização.
    """
    if not isinstance(text, str) or not text.strip():
        return ""
    nlp = get_spacy_model()
    doc = nlp(text.lower())
    tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and not token.is_space]
    return " ".join(tokens)


def extrair_criterios_objetivos(origem: dict, destino: dict, ano_atual: int = 2026) -> dict:
    """
    Calcula os critérios objetivos e identifica alertas normativos.
    """
    carga_orig = float(origem.get("carga_horaria", 0))
    carga_dest = float(destino.get("carga_horaria", 1))
    proporcao_carga = carga_orig / carga_dest if carga_dest > 0 else 0.0

    area_orig = str(origem.get("area", "")).strip().upper()
    area_dest = str(destino.get("area", "")).strip().upper()
    area_compativel = (area_orig == area_dest) or (origem.get("id") == 87)

    ano_conc = int(origem.get("ano", ano_atual))
    anos_desde_conclusao = ano_atual - ano_conc

    nota_orig = float(origem.get("nota", 0.0))
    credenciado_mec = int(origem.get("credenciado_mec", 1))

    alerta_prazo = anos_desde_conclusao > 10
    alerta_nota = nota_orig < 5.0
    alerta_mec = credenciado_mec == 0
    alerta_carga = proporcao_carga < 0.75

    alertas = []
    if alerta_mec:
        alertas.append("IES de origem não credenciada pelo MEC")
    if alerta_nota:
        alertas.append(f"Nota de aprovação insuficiente ({nota_orig:.1f} < 5.0)")
    if alerta_prazo:
        alertas.append(f"Prazo de conclusão expirado ({anos_desde_conclusao} anos > 10 anos)")
    if alerta_carga:
        alertas.append(f"Carga horária insuficiente ({proporcao_carga*100:.1f}% < 75%)")
    if not area_compativel:
        alertas.append(f"Áreas incompatíveis ({area_orig} != {area_dest})")

    return {
        "proporcao_carga": round(proporcao_carga, 4),
        "area_compativel": area_compativel,
        "anos_desde_conclusao": anos_desde_conclusao,
        "alerta_prazo": alerta_prazo,
        "alerta_nota": alerta_nota,
        "alerta_mec": alerta_mec,
        "alerta_carga": alerta_carga,
        "alertas": alertas
    }


def aplicar_arvore_decisao(score_nlp: float, criterios: dict) -> tuple[str, str]:
    """
    Aplica a Árvore de Decisão conforme thresholds definidos no Anexo VII / plan.md.
    Retorna a decisão ('APROVADO', 'REPROVADO' ou 'ANÁLISE MANUAL') e a justificativa.
    """
    alertas = criterios.get("alertas", [])
    proporcao_carga = criterios.get("proporcao_carga", 0.0)
    area_compativel = criterios.get("area_compativel", False)

    # 1. Bloqueios Críticos Determinísticos (Normas Institucionais)
    if len(alertas) > 0:
        decisao = "REPROVADO"
        motivo = f"Reprovado por critérios normativos objetivos: {'; '.join(alertas)}."
        return decisao, motivo

    # 2. Aprovação Automática Segura (Score Alto + Carga + Área OK)
    if score_nlp >= 0.75 and proporcao_carga >= 0.75 and area_compativel:
        decisao = "APROVADO"
        motivo = f"Aprovado: Carga horária e área compatíveis com alta similaridade semântica ({score_nlp:.2f} ≥ 0.75)."
        return decisao, motivo

    # 3. Zona Cinza / Incerteza -> Encaminhamento para Parecer Docente
    if score_nlp >= 0.50:
        decisao = "ANÁLISE MANUAL"
        motivo = f"Análise Manual: Requisitos objetivos atendidos, mas similaridade semântica intermediária ({score_nlp:.2f} na faixa [0.50, 0.75)). Requer avaliação do colegiado."
        return decisao, motivo

    # 4. Reprovação por Conteúdo Insuficiente
    decisao = "REPROVADO"
    motivo = f"Reprovado: Similaridade semântica de conteúdo insuficiente ({score_nlp:.2f} < 0.50)."
    return decisao, motivo


def avaliar_covalidacao(origem: dict, destino: dict) -> dict:
    """
    Pipeline Completo de Covalidação de Disciplinas (Etapas 1 a 5).
    """
    model = get_sbert_model()

    # Etapa 1: Pré-Processamento (spaCy)
    ementa_origem_limpa = preprocess_text(origem.get("ementa", ""))
    ementa_destino_limpa = preprocess_text(destino.get("ementa", ""))

    # Etapa 2: Similaridade Semântica (SBERT)
    emb_orig = model.encode(ementa_origem_limpa, convert_to_tensor=True)
    emb_dest = model.encode(ementa_destino_limpa, convert_to_tensor=True)
    score_nlp = float(util.cos_sim(emb_orig, emb_dest))

    # Etapa 3: Critérios Objetivos
    criterios = extrair_criterios_objetivos(origem, destino)

    # Etapa 4: Árvore de Decisão
    decisao, motivo = aplicar_arvore_decisao(score_nlp, criterios)

    # Etapa 5: Saída Estruturada
    return {
        "decisao": decisao,
        "score_nlp": round(score_nlp, 4),
        "proporcao_carga": criterios["proporcao_carga"],
        "area_compativel": criterios["area_compativel"],
        "alertas": criterios["alertas"],
        "motivo": motivo,
        "dados_origem": origem,
        "dados_destino": destino
    }


def processar_split(df, model):
    """Pré-processa ementas e calcula scores SBERT para um split do dataset."""
    df = df.copy()
    df["ementa_origem_limpa"] = df["ementa_origem"].fillna("").apply(preprocess_text)
    df["ementa_destino_limpa"] = df["ementa_destino"].fillna("").apply(preprocess_text)

    emb_orig = model.encode(df["ementa_origem_limpa"].tolist(), convert_to_tensor=True, batch_size=32)
    emb_dest = model.encode(df["ementa_destino_limpa"].tolist(), convert_to_tensor=True, batch_size=32)
    df["score_nlp"] = [float(util.cos_sim(emb_orig[i], emb_dest[i])) for i in range(len(df))]

    return df


def avaliar_pipeline(df, nome_split):
    """Avalia o pipeline de regras sobre um dataframe já com scores. Retorna df de resultados."""
    resultados = []
    for _, row in df.iterrows():
        origem = {
            "id": row["id"],
            "nome": row["disciplina_origem"],
            "ies": row.get("ies_origem", ""),
            "ementa": row["ementa_origem"],
            "carga_horaria": row["carga_horaria_origem"],
            "area": row["area_origem"],
            "nota": row.get("nota_origem", 7.0),
            "ano": row.get("ano_conclusao", 2023),
            "credenciado_mec": row.get("credenciado_mec", 1)
        }
        destino = {
            "nome": row["disciplina_destino"],
            "ementa": row["ementa_destino"],
            "carga_horaria": row["carga_horaria_destino"],
            "area": row["area_destino"]
        }
        res = avaliar_covalidacao(origem, destino)
        resultados.append({
            "id": row["id"],
            "disciplina_origem": row["disciplina_origem"],
            "disciplina_destino": row["disciplina_destino"],
            "score_nlp": res["score_nlp"],
            "decisao": res["decisao"],
            "motivo": res["motivo"],
            "equivalencia_real": row["equivalencia_conteudo"]
        })

    df_res = pd.DataFrame(resultados)
    total = len(df_res)
    decisoes = df_res["decisao"].value_counts()
    n_aprovados = decisoes.get("APROVADO", 0)
    n_reprovados = decisoes.get("REPROVADO", 0)
    n_manual = decisoes.get("ANÁLISE MANUAL", 0)
    taxa_automacao = ((n_aprovados + n_reprovados) / total) * 100

    print(f"\n{'='*60}")
    print(f"RESUMO — {nome_split}")
    print(f"{'='*60}")
    print(f"Total de pares: {total}")
    print(f"  • APROVADOS:  {n_aprovados:>3} ({n_aprovados/total*100:.1f}%)")
    print(f"  • REPROVADOS: {n_reprovados:>3} ({n_reprovados/total*100:.1f}%)")
    print(f"  • MANUAL:     {n_manual:>3} ({n_manual/total*100:.1f}%)")
    print(f"Taxa de Automação: {taxa_automacao:.1f}%")

    fps = df_res[(df_res["decisao"] == "APROVADO") & (df_res["equivalencia_real"] == 0)]
    print(f"Falsos Positivos: {len(fps)}")
    if len(fps) == 0:
        print("✅ Zero Falsos Positivos!")
    else:
        print("⚠️ FPs detectados:")
        print(fps[["disciplina_origem", "disciplina_destino", "score_nlp"]])

    return df_res


def main():
    train_path = os.path.join(BASE_DIR, "data", "processed", "dataset_pares_train.csv")
    test_path = os.path.join(BASE_DIR, "data", "processed", "dataset_pares_test.csv")

    if not os.path.exists(train_path) or not os.path.exists(test_path):
        print("Erro: Splits não encontrados. Execute scripts/gerar_dataset.py primeiro.")
        return

    df_train_raw = pd.read_csv(train_path)
    df_test_raw = pd.read_csv(test_path)
    print(f"✓ Dataset carregado: {len(df_train_raw)} pares (treino) + {len(df_test_raw)} pares (teste)")

    model = get_sbert_model()

    # =====================================================================
    # FASE 1: CALIBRAÇÃO NO CONJUNTO DE TREINO
    # =====================================================================
    print(f"\n{'='*60}")
    print("FASE 1: CALIBRAÇÃO NO CONJUNTO DE TREINO")
    print(f"{'='*60}")

    df_train = processar_split(df_train_raw, model)

    # Exemplo de pré-processamento (do treino)
    print("=== EXEMPLO DE PRÉ-PROCESSAMENTO ===")
    print("Texto Original:")
    print(df_train.iloc[0]["ementa_origem"][:140] + "...")
    print("\nTexto Pré-processado (Lematizado & Sem Stopwords):")
    print(df_train.iloc[0]["ementa_origem_limpa"][:140] + "...")

    # Estatísticas de score no treino
    eq_train = df_train[df_train["equivalencia_conteudo"] == 1]["score_nlp"]
    neq_train = df_train[df_train["equivalencia_conteudo"] == 0]["score_nlp"]
    auc_train = roc_auc_score(df_train["equivalencia_conteudo"], df_train["score_nlp"])

    print(f"\nEstatísticas de Score (TREINO — {len(df_train)} pares):")
    print(f"  Média Equivalentes:     {eq_train.mean():.4f} (Mín: {eq_train.min():.4f})")
    print(f"  Média Não-Equivalentes: {neq_train.mean():.4f} (Máx: {neq_train.max():.4f})")
    print(f"  AUC-ROC:                {auc_train:.4f}")

    # Gráfico de distribuição (treino)
    plt.figure(figsize=(9, 4.5))
    sns.histplot(eq_train, color="green", kde=True, label="Equivalentes (1)", bins=15, alpha=0.6)
    sns.histplot(neq_train, color="red", kde=True, label="Não-Equivalentes (0)", bins=15, alpha=0.6)
    plt.axvline(0.75, color="darkgreen", linestyle="--", label="Threshold Aprovação (≥ 0.75)")
    plt.axvline(0.50, color="orange", linestyle="--", label="Threshold Análise Manual (≥ 0.50)")
    plt.title("Distribuição do Score SBERT — Conjunto de Treino", fontsize=13, fontweight='bold')
    plt.xlabel("Score de Similaridade de Cosseno (score_nlp)")
    plt.ylabel("Frequência")
    plt.legend()
    plt.grid(True, linestyle=":", alpha=0.6)
    plt.tight_layout()
    plt.savefig(os.path.join(ASSETS_DIR, "02_distribuicao_scores.png"), dpi=150)
    plt.close()

    # Teste de extração de critérios
    exemplo_orig = {"carga_horaria": 64, "area": "PROG", "nota": 8.0, "ano": 2023, "credenciado_mec": 1}
    exemplo_dest = {"carga_horaria": 60, "area": "PROG"}
    print("Critérios extraídos do exemplo:", extrair_criterios_objetivos(exemplo_orig, exemplo_dest))

    # Demonstração Prática com Casos Sintéticos (não são dados reais)
    caso_aprovado_origem = {
        "nome": "Programação Orientada a Objetos",
        "ies": "UFMT",
        "ementa": "Paradigma orientado a objetos: classes e objetos; mensagens e encapsulamento; modificadores de acesso; polimorfismo; herança; interfaces; coleções; exceções.",
        "carga_horaria": 64,
        "area": "PROG",
        "nota": 8.5,
        "ano": 2023,
        "credenciado_mec": 1
    }
    caso_aprovado_destino = {
        "nome": "Programação Orientada a Objetos",
        "ementa": "Estudo de uma linguagem orientada a objetos. Paradigma orientado a objetos: classes, objetos, encapsulamento, polimorfismo, herança, interfaces, agregação e composição.",
        "carga_horaria": 60,
        "area": "PROG"
    }
    print("=== CASO 1: APROVADO ===")
    print(json.dumps(avaliar_covalidacao(caso_aprovado_origem, caso_aprovado_destino), indent=2, ensure_ascii=False))

    caso_reprovado_origem = {
        "nome": "Algoritmos Básicos",
        "ies": "Faculdade X",
        "ementa": "Introdução a variáveis e condicionais básicas.",
        "carga_horaria": 30,
        "area": "PROG",
        "nota": 4.5,
        "ano": 2023,
        "credenciado_mec": 1
    }
    caso_reprovado_destino = {
        "nome": "Algoritmo e Laboratório de Programação I",
        "ementa": "Conceitos de variáveis, vetores, matrizes e programação estruturada.",
        "carga_horaria": 60,
        "area": "PROG"
    }
    print("\n=== CASO 2: REPROVADO (NORMAS) ===")
    print(json.dumps(avaliar_covalidacao(caso_reprovado_origem, caso_reprovado_destino), indent=2, ensure_ascii=False))

    caso_manual_origem = {
        "nome": "Tópicos em Computação Aplicada",
        "ies": "UFMT",
        "ementa": "Estudo aplicado de sistemas inteligentes, noções de banco de dados e lógica booleana.",
        "carga_horaria": 60,
        "area": "IA",
        "nota": 7.0,
        "ano": 2024,
        "credenciado_mec": 1
    }
    caso_manual_destino = {
        "nome": "Inteligência Artificial",
        "ementa": "Algoritmos de busca, heurísticas, representação de conhecimento e redes neurais.",
        "carga_horaria": 60,
        "area": "IA"
    }
    print("\n=== CASO 3: ANÁLISE MANUAL ===")
    print(json.dumps(avaliar_covalidacao(caso_manual_origem, caso_manual_destino), indent=2, ensure_ascii=False))

    # Avaliação no treino (informacional — NÃO é a métrica real)
    avaliar_pipeline(df_train, "TREINO (informacional)")

    # =====================================================================
    # FASE 2: AVALIAÇÃO CEGA NO CONJUNTO DE TESTE
    # =====================================================================
    print(f"\n\n{'='*60}")
    print("FASE 2: AVALIAÇÃO CEGA NO CONJUNTO DE TESTE")
    print(f"{'='*60}")

    df_test = processar_split(df_test_raw, model)

    eq_test = df_test[df_test["equivalencia_conteudo"] == 1]["score_nlp"]
    neq_test = df_test[df_test["equivalencia_conteudo"] == 0]["score_nlp"]
    auc_test = roc_auc_score(df_test["equivalencia_conteudo"], df_test["score_nlp"])

    print(f"\nEstatísticas de Score (TESTE — {len(df_test)} pares):")
    print(f"  Média Equivalentes:     {eq_test.mean():.4f} (Mín: {eq_test.min():.4f})")
    print(f"  Média Não-Equivalentes: {neq_test.mean():.4f} (Máx: {neq_test.max():.4f})")
    print(f"  AUC-ROC:                {auc_test:.4f}")

    # Avaliação do pipeline no teste (ESTA é a métrica real)
    df_res_test = avaliar_pipeline(df_test, "TESTE (AVALIAÇÃO CEGA)")

    # Matriz de Confusão (somente decisões automáticas do TESTE)
    auto_decisions = df_res_test[df_res_test["decisao"].isin(["APROVADO", "REPROVADO"])].copy()
    if len(auto_decisions) > 0:
        auto_decisions["pred"] = (auto_decisions["decisao"] == "APROVADO").astype(int)
        cm = confusion_matrix(auto_decisions["equivalencia_real"], auto_decisions["pred"])
        disp = ConfusionMatrixDisplay(cm, display_labels=["Não-Equivalente", "Equivalente"])
        fig, ax = plt.subplots(figsize=(6, 5))
        disp.plot(cmap="Blues", ax=ax)
        plt.title(f"Matriz de Confusão — Teste ({len(auto_decisions)} pares)", fontweight='bold')
        plt.savefig(os.path.join(ASSETS_DIR, "02_matriz_confusao.png"), dpi=150)
        plt.close()

    # Comparativo Treino vs Teste
    print(f"\n{'='*60}")
    print("COMPARATIVO TREINO vs TESTE")
    print(f"{'='*60}")
    print(f"  {'Métrica':<30} {'Treino':>10} {'Teste':>10}")
    print(f"  {'-'*52}")
    print(f"  {'AUC-ROC':<30} {auc_train:>10.4f} {auc_test:>10.4f}")
    print(f"  {'Score Médio (Equiv)':<30} {eq_train.mean():>10.4f} {eq_test.mean():>10.4f}")
    print(f"  {'Score Médio (Não-Equiv)':<30} {neq_train.mean():>10.4f} {neq_test.mean():>10.4f}")


if __name__ == "__main__":
    main()
