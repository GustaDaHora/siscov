import re
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import sys
import os

# Importar o pipeline e regras recém criadas
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from core.decision_tree import pipeline_decisao
from core.text_features import SBERT_MODEL_NAME, normalizar_ementa

def parse_ucb_ppc(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    blocks = re.split(r'\[\d+\]\s+', text)
    disciplines = []
    
    area_map = {
        "Algoritmos e Programação": "PROG",
        "Matemática": "MAT",
        "Banco de Dados": "BD",
        "Engenharia de Software": "ENG",
        "Inteligência Artificial": "IA",
        "Computação e Sociedade / IHC": "HUM",
        "Infraestrutura / Hardware": "HW",
        "Infraestrutura / Redes": "HW",
        "Gestão e Negócios": "OPT",
        "Formação Geral (PPV/UCB)": "HUM",
        "Formação Geral": "HUM",
        "Extensão Universitária": "OPT"
    }

    for block in blocks[1:]:
        lines = block.strip().split('\n')
        name = lines[0].strip()
        
        ch_line = next((l for l in lines if l.strip().startswith('CH_Total')), '')
        ch_match = re.search(r'(\d+)h', ch_line)
        ch = int(ch_match.group(1)) if ch_match else 0
        
        area_line = next((l for l in lines if l.strip().startswith('Área')), '')
        area_raw = area_line.split(':', 1)[1].strip() if ':' in area_line else ''
        area = area_map.get(area_raw, 'OPT')
        
        ementa_line = next((l for l in lines if l.strip().startswith('EMENTA')), '')
        ementa = ementa_line.split(':', 1)[1].strip() if ':' in ementa_line else ''
        
        disciplines.append({
            'disciplina_origem': name,
            'carga_horaria_origem': ch,
            'area_origem': area,
            'ementa_origem': ementa,
            'ies_origem': 'UCB',
            'area_raw': area_raw
        })
    return disciplines

def main():
    print("1. Fazendo parse do arquivo UCB...")
    ucb_path = "data/interim/PPCs/PPC_Ciencia_da_Computacao_UCB_Resumo.txt"
    if not os.path.exists(ucb_path):
        ucb_path = "../data/interim/PPCs/PPC_Ciencia_da_Computacao_UCB_Resumo.txt"
    ucb_courses = parse_ucb_ppc(ucb_path)
    print(f"Foram encontradas {len(ucb_courses)} disciplinas na UCB.")

    print("2. Carregando catálogo de destinos (UNEMAT)...")
    # Usa o CSV já gerado para pegar as disciplinas de destino únicas
    csv_path = "data/processed/dataset_pares.csv"
    if not os.path.exists(csv_path):
        csv_path = "../data/processed/dataset_pares.csv"
    df_pares = pd.read_csv(csv_path)
    df_dest = df_pares[df_pares['ies_destino'] == 'UNEMAT'].drop_duplicates('disciplina_destino')
    dest_courses = df_dest.to_dict('records')
    print(f"Foram encontradas {len(dest_courses)} disciplinas destino únicas da UNEMAT.")

    print("3. Carregando SBERT e calculando embeddings...")
    model = SentenceTransformer(SBERT_MODEL_NAME)
    
    ucb_ementas = [normalizar_ementa(c['ementa_origem']) for c in ucb_courses]
    dest_ementas = [normalizar_ementa(c['ementa_destino']) for c in dest_courses]
    
    emb_ucb = model.encode(ucb_ementas, convert_to_tensor=True)
    emb_dest = model.encode(dest_ementas, convert_to_tensor=True)
    
    print("4. Simulando a Covalidação (Hold-out Test)...")
    resultados = []
    
    for i, ucb in enumerate(ucb_courses):
        # Encontrar a melhor correspondência no destino
        scores = util.cos_sim(emb_ucb[i], emb_dest)[0]
        best_idx = scores.argmax().item()
        best_score = scores[best_idx].item()
        best_dest = dest_courses[best_idx]
        
        # Montar a linha para o pipeline
        row = {
            'carga_horaria_origem': ucb['carga_horaria_origem'],
            'carga_horaria_destino': best_dest['carga_horaria_destino'],
            'nota_origem': 8.0, # Simulando nota de aprovação
            'anos_desde_conclusao': 1, # Simulando tempo recente
            'credenciado_mec': 1, # UCB é credenciada
            'area_origem': ucb['area_origem'],
            'area_destino': best_dest['area_destino'],
            'disciplina_origem': ucb['disciplina_origem'],
            'disciplina_destino': best_dest['disciplina_destino'],
            'score_sbert': best_score,
            'id': best_dest['id']
        }
        
        decisao = pipeline_decisao(row)
        
        resultados.append({
            'Origem (UCB)': ucb['disciplina_origem'],
            'Destino (UNEMAT) (Melhor match)': best_dest['disciplina_destino'],
            'Score NLP': round(best_score, 4),
            'Decisão da Árvore': decisao
        })

    df_res = pd.DataFrame(resultados)
    
    print("\n" + "="*80)
    print("RESULTADO DO TESTE HOLD-OUT (UCB -> UNEMAT)")
    print("="*80)
    print(df_res['Decisão da Árvore'].value_counts().to_string())
    
    print("\n-> LISTA DE APROVAÇÕES AUTOMÁTICAS:")
    aprovados = df_res[df_res['Decisão da Árvore'] == 'APROVADO']
    if aprovados.empty:
        print("Nenhuma aprovação automática.")
    else:
        for idx, r in aprovados.iterrows():
            print(f" [✓] {r['Origem (UCB)']}  -->  {r['Destino (UNEMAT) (Melhor match)']} (Score: {r['Score NLP']})")
            
    print("\n-> VERIFICAÇÃO MANUAL DE FALSOS POSITIVOS:")
    print("As aprovações acima parecem corretas? Se sim, o sistema manteve a promessa de ZERO falsos positivos!")

if __name__ == "__main__":
    main()
