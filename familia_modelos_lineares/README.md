# Família 2 — Modelos lineares

Executa Regressão logística e SVM linear. Imputação, one-hot encoding e `StandardScaler` são ajustados exclusivamente no treino de cada pipeline.

Antes do treino, o script garante o cache comum de features: aplica os filtros institucionais e calcula o score SBERT com a ementa original, apenas com espaços normalizados. O mesmo cache é consumido pelas três famílias.

```powershell
python familia_modelos_lineares/train.py
```

Para treinar com todos os pares do split, inclusive os que falhariam nas regras institucionais:

```powershell
python familia_modelos_lineares/train.py --todos-os-pares
```

É possível selecionar encoders, pré-processamentos e classificadores, por exemplo:

```powershell
python familia_modelos_lineares/train.py --encoders mpnet e5 --preprocessamentos sem_spacy --modelos regressao_logistica
```
