# Família 1 — Árvores e ensemble

Executa Árvore de decisão, Random Forest e XGBoost. As variáveis numéricas não são padronizadas, pois modelos baseados em árvores não dependem de distância.

Antes do treino, o script garante o cache comum de features: aplica os filtros institucionais e calcula o score SBERT com a ementa original, apenas com espaços normalizados. O mesmo cache é consumido pelas três famílias.

```powershell
python familia_arvores_ensemble/train.py
```

Para treinar com todos os pares do split, inclusive os que falhariam nas regras institucionais:

```powershell
python familia_arvores_ensemble/train.py --todos-os-pares
```

Para selecionar uma combinação experimental:

```powershell
python familia_arvores_ensemble/train.py --encoders minilm bge_m3 --preprocessamentos sem_spacy com_spacy --modelos random_forest
```

Para acrescentar a validação cruzada independente ao hold-out atual:

```powershell
python familia_arvores_ensemble/train.py --validacao-cruzada
```

Ela usa 5 folds `StratifiedGroupKFold` por disciplina de destino e grava os
arquivos de CV separadamente, mantendo `metricas_holdout.csv` para comparação.
