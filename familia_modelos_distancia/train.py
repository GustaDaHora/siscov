"""Benchmark: SVM RBF e KNN (com padronização obrigatória)."""
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from core.model_benchmark import evaluate_models, plot_train_test_metrics, save_results
from core.text_features import garantir_features_processadas


def main():
    parser = argparse.ArgumentParser(description="Treina modelos por distância.")
    parser.add_argument("--todos-os-pares", "--sem-filtros", dest="todos_os_pares", action="store_true",
                        help="Não exclui pares pelas regras institucionais antes do treino.")
    args = parser.parse_args()
    garantir_features_processadas(aplicar_filtros=not args.todos_os_pares)
    models = {
        "svm_rbf": SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, class_weight="balanced", random_state=42),
        "knn": KNeighborsClassifier(n_neighbors=5, weights="distance", metric="minkowski", p=2),
    }
    results, _ = evaluate_models(models, scale_numeric=True)
    output_dir = ROOT / "familia_modelos_distancia" / "resultados"
    path = save_results(results, output_dir)
    plot_train_test_metrics(results, output_dir, "Modelos por distância")
    print(results.to_string(index=False))
    print(f"\nMétricas salvas em: {path}")


if __name__ == "__main__":
    main()
