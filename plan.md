## Estrutura de diretório desejada

```
covalidacao_system/
├── data/
│   ├── raw/                    ← PDFs originais (nunca editar)
│   │   └── PDFs/                 (mover pra cá, mesmo conteúdo)
│   ├── interim/                 ← resumos/textos extraídos dos PPCs
│   │   └── PPCs/                 (mover data/processed/PPCs pra cá)
│   └── processed/               ← SÓ o dataset final pronto pro modelo
│       └── dataset_pares.csv     (a ÚNICA cópia, gerada por gerar_dataset.py)
├── core/                       ← lógica reutilizável (mantém como está)
│   ├── ementas.py
│   ├── pares.py
│   ├── decision_tree.py
│   └── __init__.py
├── scripts/                    ← scripts executáveis, um por tarefa clara
│   ├── extract_pdf.py
│   ├── gerar_dataset.py
│   ├── train_decision_tree.py
│   └── run_sbert_eval.py
├── notebooks/                  ← SÓ notebooks, sem CSV nem .py duplicado
│   ├── 02_teste_tfidf.ipynb      (mantém como baseline documentado)
│   ├── 03_teste_sbert.ipynb
│   └── assets/                   (imagens geradas: matriz de confusão, roc, etc.)
├── models/                     ← modelos treinados (mantém como está)
│   ├── decision_tree_model.pkl
│   └── decision_tree_structure.png
├── report/                     ← relatório final (mantém como está)
│   ├── index.html
│   └── assets/
├── tests/                      ← testes automatizados (mantém como está)
│   └── test_decision_tree.py
├── run_all.py                  ← pipeline unificado (raiz, ponto de entrada único)
├── requirements.txt
└── .gitignore
```

## O que fazer com cada item específico

| Item atual                                                            | Ação                                                                                                                                                               | Motivo                                                                             |
| --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| `data/PDFs/`                                                          | Renomear → `data/raw/PDFs/`                                                                                                                                        | Deixa claro que é dado bruto intocável                                             |
| `data/processed/PPCs/*.txt`                                           | Mover → `data/interim/PPCs/`                                                                                                                                       | São resumos intermediários, não o dataset final                                    |
| `data/processed/*.txt` (as 5 análises: legislação, técnicas NLP etc.) | Mover → `docs/` (você já tem essa pasta)                                                                                                                           | São documentação/pesquisa teórica, não dado processado                             |
| `data/dataset_pares.csv`                                              | **Manter, é a fonte da verdade**                                                                                                                                   | Gerado por `gerar_dataset.py`, é o mais recente                                    |
| `notebooks/dataset_pares.csv`                                         | **Deletar**                                                                                                                                                        | Cópia antiga (15/05), desatualizada e redundante                                   |
| `notebooks/.ipynb_checkpoints/`                                       | **Deletar pasta inteira**                                                                                                                                          | Lixo automático do Jupyter                                                         |
| `notebooks/02_teste_tfidf.py`, `03_teste_sbert.py`                    | **Deletar**                                                                                                                                                        | Se são só export automático do `.ipynb`, são redundantes — o notebook já é a fonte |
| `.pytest_cache/`                                                      | **Deletar**                                                                                                                                                        | Cache automático, sempre regenerável                                               |
| `__pycache__/` (todas)                                                | **Deletar**                                                                                                                                                        | Cache Python, sempre regenerável                                                   |
| `legacy/*.py` (5 arquivos)                                            | **Deletar**, mas antes: dar um `git log`/olhada rápida se tem algo não incorporado ao pipeline atual                                                               | Nomes com v2/v3/final indicam tentativas superadas                                 |
| `scripts/add_hard_negatives.py`                                       | **Manter em `scripts/`, mas com comentário claro no topo do arquivo** dizendo se já foi executado e quando, pra não rodar de novo sem querer e duplicar os 5 pares | Script de uso único, mas documenta uma decisão de dataset importante               |
| `data/tests/*.html`                                                   | **Deletar** — você já confirmou que pode regenerar                                                                                                                 | Export automático                                                                  |
| `sugest.txt`, `OUTPUT.TXT` (raiz)                                     | Preciso que você me diga o que são                                                                                                                                 | Nomes genéricos, parecem output solto de terminal                                  |
| `scratch/parse_ufr.py`                                                | **Manter em `scratch/`**                                                                                                                                           | Você mesmo definiu isso como zona de experimento, ok deixar                        |
| `docs/`                                                               | **Manter e usar** para documentação teórica (as 5 análises de `data/processed/` vão pra cá)                                                                        | Você já tem a pasta, só falta usar                                                 |

## `.gitignore` — adicionar se ainda não tiver

```
__pycache__/
.pytest_cache/
.ipynb_checkpoints/
*.pyc
venv/
```
