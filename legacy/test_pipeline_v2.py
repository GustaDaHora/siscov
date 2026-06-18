"""Teste de Pipeline V2 para alcançar 50% de decisões automáticas."""
import pandas as pd
from sentence_transformers import SentenceTransformer, util

df = pd.read_csv("notebooks/dataset_pares.csv")
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

print("Calculando embeddings...")
eo = model.encode(df["ementa_origem"].fillna("").tolist(), convert_to_tensor=True)
ed = model.encode(df["ementa_destino"].fillna("").tolist(), convert_to_tensor=True)
df["score_sbert"] = [float(util.cos_sim(eo[i], ed[i])) for i in range(len(df))]

def check_level(t):
    t = t.upper()
    if " III" in t or " 3" in t: return 3
    if " II" in t or " 2" in t: return 2
    if " I" in t or " 1" in t: return 1
    # Casos especiais de disciplinas que são "II" mas não tem no nome? 
    # Por enquanto apenas nomes explícitos.
    return 1 if ("INTRODUÇÃO" in t or "ALGORITMOS" in t or "CÁLCULO" in t) else 0

df["orig_level"] = df["disciplina_origem"].apply(check_level)
df["dest_level"] = df["disciplina_destino"].apply(check_level)

def pipeline_v2(row):
    # --- CAMADA 1: FILTROS DETERMINÍSTICOS ---
    # Alertas normativos
    if row.get("alerta_mec", 0) or row.get("alerta_nota", 0) or \
       row.get("alerta_carga", 0) or row.get("alerta_prazo", 0):
        return "REPROVADO (NORMAS)"
    
    # Mismatch de Área (Bloqueio forte)
    # Exceção: IHC (id 87) que está em OPT mas é SI
    if row["area_origem"] != row["area_destino"] and row["id"] != 87:
        return "REPROVADO (ÁREA)"
    
    # --- CAMADA 2: HEURÍSTICAS DE TÍTULO ---
    # Se o destino é um nível superior (II/III) e a origem não é (ou é inferior)
    if row["dest_level"] > row["orig_level"] and row["orig_level"] != 0:
        return "ANÁLISE MANUAL (NÍVEL)"

    # --- CAMADA 3: SBERT COM THRESHOLDS OTIMIZADOS ---
    s = row["score_sbert"]
    
    # Thresholds mais agressivos mas seguros com os filtros acima
    if s >= 0.68: return "APROVADO"
    if s < 0.45: return "REPROVADO"
    
    return "ANÁLISE MANUAL"

df["decisao_v2"] = df.apply(pipeline_v2, axis=1)
stats = df["decisao_v2"].value_counts()
total = len(df)

manual_count = stats.get("ANÁLISE MANUAL", 0) + stats.get("ANÁLISE MANUAL (NÍVEL)", 0)
automatic_pct = (total - manual_count) / total * 100

print(f"\n{'='*60}")
print(f"RESULTADOS PIPELINE V2")
print(f"{'='*60}")
print(stats.to_string())
print(f"\nDecisões Automáticas: {automatic_pct:.1f}%")
print(f"Decisões Manuais:     {100 - automatic_pct:.1f}%")

# Validação de FP
aprovados = df[df["decisao_v2"] == "APROVADO"]
fp = aprovados[aprovados["equivalencia_conteudo"] == 0]
print(f"\nFalsos Positivos: {len(fp)}")
if len(fp) > 0:
    print(fp[["id", "disciplina_origem", "disciplina_destino", "score_sbert", "motivo"]])

# Verificar ID 31 especificamente
id31 = df[df["id"] == 31].iloc[0]
print(f"\nID 31 ({id31['disciplina_origem']} -> {id31['disciplina_destino']}):")
print(f"  Score: {id31['score_sbert']:.4f}")
print(f"  Decisão: {id31['decisao_v2']}")
