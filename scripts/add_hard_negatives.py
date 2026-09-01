"""
NOTA DE USO / HISTÓRICO:
Este script foi executado em 14/05/2026 para adicionar os 5 pares sintéticos
de 'hard negatives' ao arquivo core/pares.py (borda de decisão).
NÃO execute novamente para evitar duplicação dos pares em core/pares.py.
"""
import re

hard_negatives = """
    # --- HARD NEGATIVES (Sintéticos / Borda de Decisão) ---
    {
        "disciplina_origem": "Cálculo I EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "carga_horaria_origem": 64,
        "nota_origem": 8.0,
        "ano_conclusao": 2024,
        "area_origem": "MAT",
        "disciplina_destino": "Cálculo Diferencial e Integral II",
        "ies_destino": "UNEMAT",
        "carga_horaria_destino": 60,
        "area_destino": "MAT",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Nomes parecidos (Cálculo), mas conteúdos de Cálculo I (derivadas/integrais simples) não cobrem Cálculo II (várias variáveis).",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Algoritmos I",
        "ies_origem": "UFMT",
        "credenciado_mec": 1,
        "carga_horaria_origem": 60,
        "nota_origem": 7.5,
        "ano_conclusao": 2023,
        "area_origem": "PROG",
        "disciplina_destino": "Estrutura de Dados I",
        "ies_destino": "UNEMAT",
        "carga_horaria_destino": 60,
        "area_destino": "PROG",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Ambas de programação, mas Algoritmos I (básico) não cobre Estrutura de Dados (pilhas, filas, listas).",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Banco de Dados II EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "carga_horaria_origem": 64,
        "nota_origem": 8.5,
        "ano_conclusao": 2025,
        "area_origem": "BD",
        "disciplina_destino": "Introdução a Banco de Dados",
        "ies_destino": "UNEMAT",
        "carga_horaria_destino": 60,
        "area_destino": "BD",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Nomes idênticos no domínio, mas BD II é avançado (físico/tuning) e não substitui a base teórica (modelagem conceitual/relacional) de Introdução a BD.",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Sistemas Digitais EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "carga_horaria_origem": 64,
        "nota_origem": 9.0,
        "ano_conclusao": 2025,
        "area_origem": "HW",
        "disciplina_destino": "Sistemas Operacionais",
        "ies_destino": "UNEMAT",
        "carga_horaria_destino": 60,
        "area_destino": "SI",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: Ambas com 'Sistemas' no nome, mas domínios completamente diferentes (Hardware/Portas Lógicas vs Software/Gerenciamento de SO).",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    },
    {
        "disciplina_origem": "Engenharia de Software EC",
        "ies_origem": "UFMT-EC",
        "credenciado_mec": 1,
        "carga_horaria_origem": 64,
        "nota_origem": 7.0,
        "ano_conclusao": 2024,
        "area_origem": "ENG",
        "disciplina_destino": "Engenharia de Software II",
        "ies_destino": "UNEMAT",
        "carga_horaria_destino": 60,
        "area_destino": "ENG",
        "equivalente": 0,
        "motivo": "HARD NEGATIVE: ES EC cobre introdução e metodologias, não cobre tópicos avançados de gerência, CMMI e evolução cobrados em ES II.",
        "fonte": "N/A",
        "data_coleta": "2026-05-14"
    }
]"""

with open("pares.py", "r", encoding="utf-8") as f:
    content = f.read()

# Substituir o final da lista ] por vírgula + hard_negatives
if content.strip().endswith("]"):
    # Remove the last ]
    content = content[:content.rfind("]")]
    # Append a comma if there isn't one after the last dict
    content = content.rstrip()
    if not content.endswith(","):
        content += ","
    content += "\n" + hard_negatives

    with open("pares.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("Hard negatives adicionados com sucesso!")
else:
    print("Erro: Não foi possível encontrar o fim da lista em pares.py")
