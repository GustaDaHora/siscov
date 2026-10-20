import subprocess
import sys
import os
import argparse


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
    args = parser.parse_args()
    train_args = ["--todos-os-pares"] if args.todos_os_pares else []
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
            ("Árvores e ensemble", "familia_arvores_ensemble/train.py"),
            ("Modelos lineares", "familia_modelos_lineares/train.py"),
            ("Modelos por distância", "familia_modelos_distancia/train.py"),
        ]
        for step, (name, train_script) in enumerate(train_scripts, start=2):
            print(f"\n[{step}/6] Treinando {name}...")
            success = run_command([sys.executable, train_script, *train_args], f)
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
        success = run_command([sys.executable, "scripts/rank_models.py"], f)
        if not success:
            print("Aviso: não foi possível gerar o ranking dos modelos.")

    print(f"\nPipeline finalizado! Verifique {output_filename} para o log completo.")


if __name__ == "__main__":
    main()
