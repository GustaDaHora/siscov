"""Benchmark: Árvore de decisão, Random Forest e XGBoost (sem escala numérica)."""
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from core.model_benchmark import evaluate_models, plot_train_test_metrics, save_results
from core.text_features import garantir_features_processadas


def main():
    parser = argparse.ArgumentParser(description="Treina árvores e ensembles.")
    parser.add_argument("--todos-os-pares", "--sem-filtros", dest="todos_os_pares", action="store_true",
                        help="Não exclui pares pelas regras institucionais antes do treino.")
    args = parser.parse_args()
    garantir_features_processadas(aplicar_filtros=not args.todos_os_pares)
    models = {
        "arvore_decisao": DecisionTreeClassifier(max_depth=4, min_samples_leaf=5, random_state=42, class_weight="balanced"),
        "random_forest": RandomForestClassifier(n_estimators=300, min_samples_leaf=3, random_state=42, class_weight="balanced", n_jobs=-1),
    }
    try:
        from xgboost import XGBClassifier
        models["xgboost"] = XGBClassifier(
            n_estimators=150, max_depth=3, learning_rate=0.05, subsample=0.8,
            colsample_bytree=0.8, eval_metric="logloss", random_state=42,
        )
    except ImportError:
        print("XGBoost não instalado: execute 'pip install -r requirements.txt' para incluí-lo.")

    results, _ = evaluate_models(models, scale_numeric=False)
    output_dir = ROOT / "familia_arvores_ensemble" / "resultados"
    path = save_results(results, output_dir)
    plot_train_test_metrics(results, output_dir, "Árvores e ensemble")
    print(results.to_string(index=False))
    print(f"\nMétricas salvas em: {path}")


if __name__ == "__main__":
    main()
