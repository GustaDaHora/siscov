import os
import pickle
import numpy as np
import pandas as pd

# Caminho para o modelo treinado
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decision_tree_model.pkl")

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
    """
    if not isinstance(t, str):
        return 0
        
    t = t.upper()
    if " III" in t or " 3" in t:
        return 3
    if " II" in t or " 2" in t:
        return 2
    if " I" in t or " 1" in t:
        return 1
        
    # Heurística: Disciplinas base sem número são assumidas como nível 1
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
    
    # Exceção específica documentada (IHC é transversal)
    if id_disciplina == 87:
        return True
        
    return False

def pipeline_decisao(row: dict) -> str:
    """
    Simula a Árvore de Decisão final para emitir a recomendação usando o modelo do scikit-learn.
    Recebe um dicionário (row) com os dados do par de disciplinas.
    """
    # 1. Filtros Determinísticos de Entrada (Segurança Jurídica)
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
        
    # 2. Extração de Features estruturais para a Árvore de ML
    orig_level = get_level(row.get("disciplina_origem", ""))
    dest_level = get_level(row.get("disciplina_destino", ""))
    
    carga_orig = row.get("carga_horaria_origem", 0)
    carga_dest = row.get("carga_horaria_destino", 1)
    proporcao_carga = carga_orig / carga_dest if carga_dest > 0 else 0.0
    
    proporcao_carga_ok = 1 if proporcao_carga >= 0.75 else 0
    prazo_ok = 1 if row.get("anos_desde_conclusao", 0) <= 10 else 0
    nota_ok = 1 if row.get("nota_origem", 0.0) >= 5.0 else 0
    
    mesma_area = 1 if (row.get("area_origem") == row.get("area_destino") or row.get("id") == 87) else 0
    
    compatibilidade_nivel = 1 if (orig_level >= dest_level or orig_level == 0 or dest_level == 0) else 0
    
    # Monta as colunas na ordem exata de treinamento
    feature_cols = [
        "score_sbert",
        "proporcao_carga_ok",
        "prazo_ok",
        "nota_ok",
        "credenciado_mec",
        "mesma_area",
        "compatibilidade_nivel"
    ]
    
    features = [
        row.get("score_sbert", 0.0),
        proporcao_carga_ok,
        prazo_ok,
        nota_ok,
        row.get("credenciado_mec", 1),
        mesma_area,
        compatibilidade_nivel
    ]
    
    # Cria DataFrame para evitar avisos de feature names no scikit-learn
    features_df = pd.DataFrame([features], columns=feature_cols)
    
    # 3. Classificação via Árvore de ML com scikit-learn
    clf = get_model()
    prob = clf.predict_proba(features_df)[0][1]
    
    # 4. Decisão baseada na calibração de pureza das folhas
    if prob == 1.0:
        return "APROVADO"
    elif prob == 0.0:
        return "REPROVADO"
    
    # Folha mista/impura -> Requer revisão
    return "ANÁLISE MANUAL"
