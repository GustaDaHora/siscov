import os
import re
import pickle
import pandas as pd

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decision_tree_model.pkl")

# Piso determinístico: mesmo que a árvore aprenda uma fronteira mais frouxa
# a partir dos dados de treino, nunca aprovamos automaticamente abaixo deste
# limiar conceitual (documentado no Anexo VII). Protege contra casos como
# "Desenvolvimento Front-End" x "Programação Web I": vocabulário técnico
# sobreposto (ambos são "web"), mas conteúdo real distinto (front x back-end).
SCORE_MINIMO_APROVACAO = 0.75
SCORE_MAXIMO_REPROVACAO = 0.50

_clf = None


def get_model():
    """Carrega o modelo do classificador de forma preguiçosa (lazy loading)."""
    global _clf
    if _clf is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_dir, "models", "decision_tree_model.pkl")
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}. Please run train_decision_tree.py first.")
        with open(model_path, "rb") as f:
            _clf = pickle.load(f)
    return _clf


def get_level(t: str) -> int:
    """
    Identifica o nível de complexidade de uma disciplina baseado no título.
    Retorna 1 (básica), 2 (intermediária), 3 (avançada) ou 0 (indefinida).
    Usa \\b (borda de palavra) para evitar falso-positivo em substrings.
    """
    if not isinstance(t, str):
        return 0

    t = t.upper()
    if re.search(r'\bIII\b', t) or re.search(r'\b3\b', t):
        return 3
    if re.search(r'\bII\b', t) or re.search(r'\b2\b', t):
        return 2
    if re.search(r'\bI\b', t) or re.search(r'\b1\b', t):
        return 1

    base_keywords = ["INTRODUÇÃO", "FUNDAMENTOS", "ALGORITMO", "CÁLCULO",
                     "BÁSICO", "ENGENHARIA DE SOFTWARE", "BANCO DE DADOS"]
    if any(k in t for k in base_keywords):
        return 1

    return 0


def avaliar_normas(carga_horaria_origem: float, carga_horaria_destino: float,
                    nota: float, anos_desde_conclusao: int, credenciado_mec: int,
                    min_carga_proporcao: float = 0.75, min_nota: float = 5.0,
                    max_anos: int = 10) -> bool:
    """
    Avalia se a disciplina atende às normas institucionais (MEC, Nota, Carga, Prazo).
    Retorna True se aprovada nas normas, False se reprovada.
    """
    if credenciado_mec == 0:
        return False
    if nota < min_nota:
        return False
    if anos_desde_conclusao > max_anos:
        return False

    proporcao_carga = carga_horaria_origem / carga_horaria_destino if carga_horaria_destino > 0 else 0
    if proporcao_carga < min_carga_proporcao:
        return False

    return True


def avaliar_area(area_origem: str, area_destino: str, id_disciplina: int = None) -> bool:
    """
    Avalia se as áreas de conhecimento são compatíveis.
    Exceções transversais (como IHC que é SI mas pode estar em OPT) são aceitas.
    """
    if area_origem == area_destino:
        return True

    if id_disciplina == 87:
        return True

    return False


def avaliar_nivel(disciplina_origem: str, disciplina_destino: str) -> bool:
    """
    Avalia se o nível de profundidade da disciplina de origem é suficiente
    para cobrir o nível exigido pela disciplina de destino.
    """
    orig_level = get_level(disciplina_origem)
    dest_level = get_level(disciplina_destino)
    return orig_level >= dest_level or orig_level == 0 or dest_level == 0


def pipeline_decisao(row: dict) -> str:
    """
    Aplica os filtros determinísticos (normas, área, nível) e, se o par
    passar por todos, usa a árvore de ML treinada para decidir entre
    APROVADO / REPROVADO / ANÁLISE MANUAL com base no score de NLP e na
    proporção de carga horária.

    Um piso determinístico de score (SCORE_MINIMO_APROVACAO) impede que a
    árvore aprove automaticamente pares com similaridade semântica abaixo
    do limiar conceitual documentado, mesmo que a folha treinada seja pura.
    """
    # 1. Filtros determinísticos de entrada (Segurança Jurídica / Regras de Negócio)
    normas_ok = avaliar_normas(
        carga_horaria_origem=row.get("carga_horaria_origem", 0),
        carga_horaria_destino=row.get("carga_horaria_destino", 1),
        nota=row.get("nota_origem", 0),
        anos_desde_conclusao=row.get("anos_desde_conclusao", 0),
        credenciado_mec=row.get("credenciado_mec", 1)
    )
    if not normas_ok:
        return "REPROVADO (NORMAS)"

    area_ok = avaliar_area(row.get("area_origem"), row.get("area_destino"), row.get("id"))
    if not area_ok:
        return "REPROVADO (ÁREA)"

    nivel_ok = avaliar_nivel(row.get("disciplina_origem", ""), row.get("disciplina_destino", ""))
    if not nivel_ok:
        return "REPROVADO (NÍVEL)"

    # 2. Features para a árvore de ML: score de similaridade + proporção de carga
    carga_orig = row.get("carga_horaria_origem", 0)
    carga_dest = row.get("carga_horaria_destino", 1)
    proporcao_carga = carga_orig / carga_dest if carga_dest > 0 else 0.0
    score_sbert = row.get("score_sbert", 0.0)

    feature_cols = ["score_sbert", "proporcao_carga"]
    features_df = pd.DataFrame([[score_sbert, proporcao_carga]], columns=feature_cols)

    # 3. Classificação via Árvore de ML com scikit-learn
    clf = get_model()
    prob = clf.predict_proba(features_df)[0][1]

    # 4. Decisão baseada na calibração de pureza das folhas,
    #    com piso determinístico de score para aprovação automática
    #    e teto para reprovação automática (Anexo VII / plan.md).
    if prob == 1.0:
        if score_sbert < SCORE_MINIMO_APROVACAO:
            return "ANÁLISE MANUAL"
        return "APROVADO"
    elif prob == 0.0 or score_sbert < SCORE_MAXIMO_REPROVACAO:
        return "REPROVADO"

    # Folha mista/impura -> Requer revisão humana
    return "ANÁLISE MANUAL"