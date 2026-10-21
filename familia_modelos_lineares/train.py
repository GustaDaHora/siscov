"""Benchmark: Regressão logística e SVM linear (com padronização)."""
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from core.model_benchmark import evaluate_models, plot_train_test_metrics, save_results
from core.text_features import ENCODERS, PREPROCESSAMENTOS, garantir_features_processadas


def main():
    parser = argparse.ArgumentParser(description="Treina modelos lineares.")
    parser.add_argument("--todos-os-pares", "--sem-filtros", dest="todos_os_pares", action="store_true",
                        help="Não exclui pares pelas regras institucionais antes do treino.")
    parser.add_argument("--encoders", nargs="+", choices=ENCODERS, default=list(ENCODERS))
    parser.add_argument("--preprocessamentos", nargs="+", choices=PREPROCESSAMENTOS, default=list(PREPROCESSAMENTOS))
    parser.add_argument("--modelos", nargs="+", choices=["regressao_logistica", "svm_linear"], default=["regressao_logistica", "svm_linear"])
    args = parser.parse_args()
    available_models = {
        "regressao_logistica": LogisticRegression(max_iter=3000, class_weight="balanced", random_state=42),
        "svm_linear": SVC(kernel="linear", probability=True, class_weight="balanced", random_state=42),
    }
    models = {name: available_models[name] for name in args.modelos}
    for encoder in args.encoders:
        for preprocessamento in args.preprocessamentos:
            train_path, test_path, experiment = garantir_features_processadas(encoder, preprocessamento, aplicar_filtros=not args.todos_os_pares)
            results, _ = evaluate_models(models, scale_numeric=True, train_path=train_path, test_path=test_path)
            output_dir = ROOT / "familia_modelos_lineares" / "resultados" / "experimentos" / experiment.nome
            path = save_results(results, output_dir)
            plot_train_test_metrics(results, output_dir, f"Modelos lineares — {experiment.nome}")
            print(results.to_string(index=False))
            print(f"\nMétricas salvas em: {path}")


if __name__ == "__main__":
    main()
