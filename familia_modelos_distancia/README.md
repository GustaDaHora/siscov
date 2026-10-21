# Família 3 — Modelos por distância

Executa SVM com kernel RBF e KNN. A padronização numérica é obrigatória para manter as distâncias comparáveis.

Antes do treino, o script garante o cache comum de features: aplica os filtros institucionais e calcula o score SBERT com a ementa original, apenas com espaços normalizados. O mesmo cache é consumido pelas três famílias.

```powershell
python familia_modelos_distancia/train.py
```

Para treinar com todos os pares do split, inclusive os que falhariam nas regras institucionais:

```powershell
python familia_modelos_distancia/train.py --todos-os-pares
```

É possível selecionar encoders, pré-processamentos e classificadores, por exemplo:

```powershell
python familia_modelos_distancia/train.py --encoders bert_sts minilm --preprocessamentos com_spacy --modelos svm_rbf
```
