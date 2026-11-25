import subprocess
import sys
import os
import argparse

from core.text_features import ENCODERS, PREPROCESSAMENTOS


def run_command(command, log_file, cwd=None):
    """Executa um comando e grava a saída no log_file."""
    print(f"Running: {' '.join(command)}")
    log_file.write(f"\n{'=' * 60}\n")
    log_file.write(f"Executing: {' '.join(command)}\n")
    log_file.write(f"{'=' * 60}\n")
    log_file.flush()

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=cwd
    )

    log_file.write(result.stdout)
    log_file.write("\n")

    if result.returncode != 0:
        print(f"Command failed with exit code {result.returncode}. Check OUTPUT.TXT for details.")
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="Executa o pipeline completo de treinamento.")
    parser.add_argument("--todos-os-pares", "--sem-filtros", dest="todos_os_pares", action="store_true",
                        help="Treina todas as famílias sem excluir pares por regras institucionais.")
    parser.add_argument("--validacao-cruzada", action="store_true",
                        help="Executa também StratifiedGroupKFold nas três famílias, preservando o hold-out.")
    parser.add_argument("--encoders", nargs="+", choices=ENCODERS, default=list(ENCODERS),
                        help="Encoders a comparar (padrão: todos).")
    parser.add_argument("--preprocessamentos", nargs="+", choices=PREPROCESSAMENTOS, default=list(PREPROCESSAMENTOS),
                        help="Pré-processamentos a comparar (padrão: todos).")
    parser.add_argument("--modelos-arvores", nargs="+", choices=["arvore_decisao", "random_forest", "xgboost"],
                        help="Classificadores da família de árvores a executar.")
    parser.add_argument("--modelos-lineares", nargs="+", choices=["regressao_logistica", "svm_linear"],
                        help="Classificadores lineares a executar.")
    parser.add_argument("--modelos-distancia", nargs="+", choices=["svm_rbf", "knn"],
                        help="Classificadores por distância a executar.")
    args = parser.parse_args()
    train_args = ["--encoders", *args.encoders, "--preprocessamentos", *args.preprocessamentos]
    if args.todos_os_pares:
        train_args.append("--todos-os-pares")
    if args.validacao_cruzada:
        train_args.append("--validacao-cruzada")
    output_filename = "OUTPUT.TXT"
    print(f"Iniciando pipeline. Toda a saída será salva em {output_filename}")

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write("=== COVALIDACAO SYSTEM: TEST PIPELINE OUTPUT ===\n")

        # Etapa 1: Geração do dataset com isolamento de grupos
        print("\n[1/6] Gerando dataset e splits de treino/teste (GroupShuffleSplit)...")
        dataset_script = "scripts/gerar_dataset.py"
        if os.path.exists(dataset_script):
            success = run_command([sys.executable, dataset_script], f)
            if not success:
                print("Aviso: erro na geração do dataset.")
        else:
            print(f"{dataset_script} não encontrado.")

        # As features são geradas de modo padronizado pelo primeiro train.py.
        train_scripts = [
            ("Árvores e ensemble", "familia_arvores_ensemble/train.py", args.modelos_arvores),
            ("Modelos lineares", "familia_modelos_lineares/train.py", args.modelos_lineares),
            ("Modelos por distância", "familia_modelos_distancia/train.py", args.modelos_distancia),
        ]
        for step, (name, train_script, modelos) in enumerate(train_scripts, start=2):
            print(f"\n[{step}/6] Treinando {name}...")
            model_args = ["--modelos", *modelos] if modelos else []
            success = run_command([sys.executable, train_script, *train_args, *model_args], f)
            if not success:
                print(f"Aviso: o treino de {name} teve erros.")

        # Etapa 5: Testes automatizados
        print("\n[5/6] Rodando testes unitários...")
        success = run_command([sys.executable, "-m", "pytest", "tests/test_decision_tree.py", "-v"], f)
        if not success:
            print("Alguns testes falharam.")
        else:
            print("Todos os testes passaram.")

        # Etapa 6: Ranking consolidado de todos os modelos treinados.
        print("\n[6/6] Consolidando ranking dos modelos...")
        rank_args = ["--validacao-cruzada"] if args.validacao_cruzada else []
        success = run_command([sys.executable, "scripts/rank_models.py", *rank_args], f)
        if not success:
            print("Aviso: não foi possível gerar o ranking dos modelos.")

    print(f"\nPipeline finalizado! Verifique {output_filename} para o log completo.")


if __name__ == "__main__":
    main()
