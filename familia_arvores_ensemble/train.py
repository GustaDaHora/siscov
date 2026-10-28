"""Benchmark: Árvore de decisão, Random Forest e XGBoost (sem escala numérica)."""
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from core.model_benchmark import (evaluate_models, evaluate_models_stratified_group_cv,
                                  plot_holdout_vs_cv, plot_train_test_metrics, save_cv_results, save_results)
from core.text_features import (ENCODERS, PREPROCESSAMENTOS, garantir_features_completas_cv,
                                garantir_features_processadas)


def main():
    parser = argparse.ArgumentParser(description="Treina árvores e ensembles.")
    parser.add_argument("--todos-os-pares", "--sem-filtros", dest="todos_os_pares", action="store_true",
                        help="Não exclui pares pelas regras institucionais antes do treino.")
    parser.add_argument("--encoders", nargs="+", choices=ENCODERS, default=list(ENCODERS),
                        help="Encoders a comparar (padrão: todos).")
    parser.add_argument("--preprocessamentos", nargs="+", choices=PREPROCESSAMENTOS, default=list(PREPROCESSAMENTOS),
                        help="Configurações textuais a comparar (padrão: todas).")
    parser.add_argument("--modelos", nargs="+", choices=["arvore_decisao", "random_forest", "xgboost"],
                        default=["arvore_decisao", "random_forest", "xgboost"], help="Classificadores a executar.")
    parser.add_argument("--validacao-cruzada", action="store_true",
                        help="Executa também StratifiedGroupKFold (5 folds) em cache separado do hold-out.")
    args = parser.parse_args()
    available_models = {
        "arvore_decisao": DecisionTreeClassifier(max_depth=4, min_samples_leaf=5, random_state=42, class_weight="balanced"),
        "random_forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=3, random_state=42, class_weight="balanced", n_jobs=-1),
    }
    try:
        from xgboost import XGBClassifier
        available_models["xgboost"] = XGBClassifier(
            n_estimators=150, max_depth=3, learning_rate=0.05, subsample=0.8,
            colsample_bytree=0.8, eval_metric="logloss", random_state=42,
        )
    except ImportError:
        print("XGBoost não instalado: execute 'pip install -r requirements.txt' para incluí-lo.")

    models = {name: available_models[name] for name in args.modelos if name in available_models}
    if not models:
        raise RuntimeError("Nenhum classificador selecionado está disponível.")
    for encoder in args.encoders:
        for preprocessamento in args.preprocessamentos:
            train_path, test_path, experiment = garantir_features_processadas(
                encoder, preprocessamento, aplicar_filtros=not args.todos_os_pares
            )
            results, _ = evaluate_models(models, scale_numeric=False, train_path=train_path, test_path=test_path)
            output_dir = ROOT / "familia_arvores_ensemble" / "resultados" / "experimentos" / experiment.nome
            path = save_results(results, output_dir)
            plot_train_test_metrics(results, output_dir, f"Árvores e ensemble — {experiment.nome}")
            print(results.to_string(index=False))
            print(f"\nMétricas salvas em: {path}")
            if args.validacao_cruzada:
                cv_path, _ = garantir_features_completas_cv(
                    encoder, preprocessamento, aplicar_filtros=not args.todos_os_pares
                )
                summary, folds, oof = evaluate_models_stratified_group_cv(
                    models, scale_numeric=False, dataset_path=cv_path
                )
                cv_paths = save_cv_results(summary, folds, oof, output_dir)
                chart_paths = plot_holdout_vs_cv(results, summary, folds, oof, output_dir,
                                                 f"Árvores e ensemble — {experiment.nome}")
                print("\nValidação cruzada (StratifiedGroupKFold por disciplina de destino):")
                print(summary.to_string(index=False))
                print(f"Métricas CV salvas em: {cv_paths[0]}")
                print(f"Gráficos hold-out vs. CV salvos em: {chart_paths[0].parent}")


if __name__ == "__main__":
    main()
