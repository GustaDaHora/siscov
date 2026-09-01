ENTRADA
origem = {nome, ies, ementa, carga_horaria, area, nota, ano}
destino = {nome, ementa, carga_horaria, area} (catálogo fixo
PPC CC/UNEMAT)

ETAPA 1 — PRÉ-PROCESSAMENTO (spaCy, pt_core_news_lg)
aplica em ementa_origem e ementa_destino, separadamente:

- normalização (minúsculas)
- remoção de stopwords
- lematização
  saída: ementa_origem_limpa, ementa_destino_limpa

ETAPA 2 — SIMILARIDADE SEMÂNTICA (SBERT)
modelo: rufimelo/bert-large-portuguese-cased-sts
emb_origem = model.encode(ementa_origem_limpa)
emb_destino = model.encode(ementa_destino_limpa)
score_nlp = cos_sim(emb_origem, emb_destino) → 0.0 a 1.0

ETAPA 3 — CRITÉRIOS OBJETIVOS (sem NLP, só regras/aritmética)
proporcao_carga = carga_origem / carga_destino
area_compativel = (area_origem == area_destino)
alerta_prazo = anos_desde_conclusao > 10
alerta_nota = nota_origem < 5.0
alerta_mec = credenciado_mec == 0

ETAPA 4 — ÁRVORE DE DECISÃO (core/decision_tree.py)
entrada: score_nlp, proporcao_carga, area_compativel, alertas
aplica os thresholds definidos (Anexo VII):
score ≥ 0.75 e proporcao_carga ≥ 0.75 e área ok → APROVADO
score ≥ 0.50 → ANÁLISE MANUAL
score < 0.50 ou algum alerta crítico → REPROVADO
saída: decisao (APROVADO / REPROVADO / ANÁLISE MANUAL)

ETAPA 5 — SAÍDA ESTRUTURADA
{
decisao, score_nlp, proporcao_carga, area_compativel,
alertas: [...], motivo/justificativa textual,
dados_origem: {...}, dados_destino: {...}
}
