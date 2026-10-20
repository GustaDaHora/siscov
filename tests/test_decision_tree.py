# pyrefly: ignore [missing-import]
import pytest
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.decision_tree import get_level, avaliar_normas, avaliar_area, pipeline_decisao
from core.text_features import normalizar_ementa


def test_normalizar_ementa_preserva_texto_e_normaliza_espacos():
    assert normalizar_ementa("  Programação\n Orientada\t a Objetos  ") == "Programação Orientada a Objetos"
    assert normalizar_ementa(None) == ""

def test_get_level():
    # Testes para Nível 1 (Básico)
    assert get_level("Cálculo I") == 1
    assert get_level("Introdução à Programação") == 1
    assert get_level("Fundamentos de Banco de Dados") == 1
    assert get_level("Algoritmos e Estrutura de Dados 1") == 1
    
    # Testes para Nível 2 (Intermediário)
    assert get_level("Cálculo II") == 2
    assert get_level("Programação Orientada a Objetos 2") == 2
    
    # Testes para Nível 3 (Avançado)
    assert get_level("Cálculo III") == 3
    assert get_level("Engenharia de Software 3") == 3
    
    # Testes Indefinido (0)
    assert get_level("Computação Gráfica") == 0
    assert get_level("Inteligência Artificial") == 0

def test_avaliar_normas():
    # Passa em tudo
    assert avaliar_normas(carga_horaria_origem=60, carga_horaria_destino=60, 
                          nota=7.5, anos_desde_conclusao=2, credenciado_mec=1) is True
    
    # Carga inferior a 75%
    # Destino = 80, Origem = 50 -> 50/80 = 0.625 (Reprovado)
    assert avaliar_normas(carga_horaria_origem=50, carga_horaria_destino=80, 
                          nota=7.5, anos_desde_conclusao=2, credenciado_mec=1) is False
                          
    # Carga de 75% exatos
    # Destino = 80, Origem = 60 -> 60/80 = 0.75 (Aprovado)
    assert avaliar_normas(carga_horaria_origem=60, carga_horaria_destino=80, 
                          nota=7.5, anos_desde_conclusao=2, credenciado_mec=1) is True
                          
    # Nota insuficiente
    assert avaliar_normas(carga_horaria_origem=60, carga_horaria_destino=60, 
                          nota=4.5, anos_desde_conclusao=2, credenciado_mec=1) is False
                          
    # Prazo estourado (> 10 anos)
    assert avaliar_normas(carga_horaria_origem=60, carga_horaria_destino=60, 
                          nota=7.5, anos_desde_conclusao=11, credenciado_mec=1) is False
                          
    # IES Não credenciada no MEC
    assert avaliar_normas(carga_horaria_origem=60, carga_horaria_destino=60, 
                          nota=7.5, anos_desde_conclusao=2, credenciado_mec=0) is False

def test_avaliar_area():
    assert avaliar_area("PROG", "PROG") is True
    assert avaliar_area("PROG", "MAT") is False
    assert avaliar_area("OPT", "SI", id_disciplina=87) is True # Caso de exceção IHC
    assert avaliar_area("OPT", "SI", id_disciplina=99) is False

def test_pipeline_decisao():
    # Caso 1: Bloqueio Normativo
    row_bloqueado = {
        "carga_horaria_origem": 40, "carga_horaria_destino": 80, # 50%
        "nota_origem": 8.0, "anos_desde_conclusao": 2, "credenciado_mec": 1,
        "area_origem": "PROG", "area_destino": "PROG",
        "disciplina_origem": "Algoritmos I", "disciplina_destino": "Algoritmos I",
        "score_sbert": 0.90
    }
    assert pipeline_decisao(row_bloqueado) == "REPROVADO (NORMAS)"
    
    # Caso 2: Bloqueio de Área
    row_area = {
        "carga_horaria_origem": 80, "carga_horaria_destino": 80,
        "nota_origem": 8.0, "anos_desde_conclusao": 2, "credenciado_mec": 1,
        "area_origem": "MAT", "area_destino": "PROG",
        "disciplina_origem": "Cálculo I", "disciplina_destino": "Algoritmos I",
        "score_sbert": 0.80
    }
    assert pipeline_decisao(row_area) == "REPROVADO (ÁREA)"
    
    # Caso 3: Bloqueio de Nível (Ex: Tentar validar Cálculo I em Cálculo II)
    row_nivel = {
        "carga_horaria_origem": 80, "carga_horaria_destino": 80,
        "nota_origem": 8.0, "anos_desde_conclusao": 2, "credenciado_mec": 1,
        "area_origem": "MAT", "area_destino": "MAT",
        "disciplina_origem": "Cálculo I", "disciplina_destino": "Cálculo II",
        "score_sbert": 0.85
    }
    assert pipeline_decisao(row_nivel) == "REPROVADO (NÍVEL)"
    
    # Caso 4: Aprovado Automático (Tudo certo, Score 0.80)
    row_aprovado = {
        "carga_horaria_origem": 80, "carga_horaria_destino": 80,
        "nota_origem": 8.0, "anos_desde_conclusao": 2, "credenciado_mec": 1,
        "area_origem": "PROG", "area_destino": "PROG",
        "disciplina_origem": "Algoritmos 1", "disciplina_destino": "Algoritmo e Lógica",
        "score_sbert": 0.80
    }
    assert pipeline_decisao(row_aprovado) == "APROVADO"
    
    # Caso 5: Reprovado Automático (Score Baixo)
    row_reprovado = {
        "carga_horaria_origem": 80, "carga_horaria_destino": 80,
        "nota_origem": 8.0, "anos_desde_conclusao": 2, "credenciado_mec": 1,
        "area_origem": "PROG", "area_destino": "PROG",
        "disciplina_origem": "Inteligência Artificial", "disciplina_destino": "Algoritmos de IA",
        "score_sbert": 0.40
    }
    assert pipeline_decisao(row_reprovado) == "REPROVADO"
    
    # Caso 6: Análise Manual (Zona de Incerteza NLP 0.45 ~ 0.72)
    row_manual = {
        "carga_horaria_origem": 80, "carga_horaria_destino": 80,
        "nota_origem": 8.0, "anos_desde_conclusao": 2, "credenciado_mec": 1,
        "area_origem": "PROG", "area_destino": "PROG",
        "disciplina_origem": "Programação Web", "disciplina_destino": "Desenvolvimento Web",
        "score_sbert": 0.60
    }
    assert pipeline_decisao(row_manual) == "ANÁLISE MANUAL"
