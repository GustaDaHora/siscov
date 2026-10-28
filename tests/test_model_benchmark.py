import pandas as pd
from sklearn.linear_model import LogisticRegression

from core.model_benchmark import evaluate_models_stratified_group_cv, plot_holdout_vs_cv


def test_stratified_group_cv_keeps_destination_groups_isolated(tmp_path):
    rows = []
    for group in range(5):
        for target in (0, 1):
            rows.append({
                "id": len(rows) + 1,
                "disciplina_origem": f"Origem {group} {target}",
                "disciplina_destino": f"Destino {group}",
                "carga_horaria_origem": 60 + target * 10,
                "carga_horaria_destino": 60,
                "area_origem": "PROG",
                "area_destino": "PROG",
                "score_sbert": 0.2 + target * 0.6,
                "proporcao_carga": 1 + target * 0.2,
                "equivalencia_conteudo": target,
                "preprocess_version": "teste",
                "modo_amostragem": "elegiveis",
                "encoder": "teste",
                "preprocessamento": "sem_spacy",
            })
    path = tmp_path / "completo_cv.csv"
    pd.DataFrame(rows).to_csv(path, index=False)

    summary, folds, oof = evaluate_models_stratified_group_cv(
        {"logistica": LogisticRegression()}, scale_numeric=True, dataset_path=path, n_splits=5
    )

    assert len(folds) == 5
    assert summary.loc[0, "amostras"] == 10
    assert oof["id"].nunique() == 10
    assert oof.groupby("grupo_disciplina_destino")["fold"].nunique().eq(1).all()
    assert set(folds["grupos_validacao"]) == {1}

    holdout = pd.DataFrame([{
        "modelo": "logistica", **{f"teste_{metric}": summary.loc[0, f"oof_{metric}"]
        for metric in ("precision", "recall", "f1", "roc_auc", "pr_auc", "falsos_positivos")},
    }])
    charts = plot_holdout_vs_cv(holdout, summary, folds, oof, tmp_path, "Teste")
    assert len(charts) == 4
    assert all(chart.exists() for chart in charts)
