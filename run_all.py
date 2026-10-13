import subprocess
import sys
import os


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


def resolve_sbert_script():
    """
    Resolve qual script rodar para a etapa de NLP:
    - se existir scripts/sbert.py, roda direto (recomendado);
    - se existir notebooks/sbert.py, roda direto;
    - senão, se existir notebooks/sbert.ipynb, converte via nbconvert;
    - senão, avisa e pula a etapa.
    Retorna (comando_ou_caminho, cwd_opcional, precisa_limpar_depois).
    """
    script_path = os.path.join("scripts", "sbert.py")
    if os.path.exists(script_path):
        return script_path, None, False

    nb_py_path = os.path.join("notebooks", "sbert.py")
    if os.path.exists(nb_py_path):
        return "sbert.py", "notebooks", False

    ipynb_path = os.path.join("notebooks", "sbert.ipynb")
    if os.path.exists(ipynb_path):
        print("Convertendo notebooks/sbert.ipynb para script...")
        res = subprocess.run(
            ["jupyter", "nbconvert", "--to", "script", ipynb_path],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if res.returncode == 0:
            return "sbert.py", "notebooks", True
        print(f"Falha ao converter notebook. Erro: {res.stderr}")
        return None, None, False

    print("Nenhum sbert.py encontrado em scripts/ ou notebooks/. Etapa de NLP será pulada.")
    return None, None, False


def main():
    output_filename = "OUTPUT.TXT"
    print(f"Iniciando pipeline. Toda a saída será salva em {output_filename}")

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write("=== COVALIDACAO SYSTEM: TEST PIPELINE OUTPUT ===\n")

        # Etapa 1: Geração do dataset com isolamento de grupos
        print("\n[1/4] Gerando dataset e splits de treino/teste (GroupShuffleSplit)...")
        dataset_script = "scripts/gerar_dataset.py"
        if os.path.exists(dataset_script):
            success = run_command([sys.executable, dataset_script], f)
            if not success:
                print("Aviso: erro na geração do dataset.")
        else:
            print(f"{dataset_script} não encontrado.")

        # Etapa 2: NLP (SBERT)
        print("\n[2/4] Executando etapa de NLP (SBERT)...")
        script_target, cwd, precisa_limpar = resolve_sbert_script()
        if script_target:
            success = run_command([sys.executable, script_target], f, cwd=cwd)
            if not success:
                print("Aviso: a etapa de NLP teve erros.")
            if precisa_limpar and cwd:
                cleanup_path = os.path.join(cwd, script_target)
                if os.path.exists(cleanup_path):
                    try:
                        os.remove(cleanup_path)
                    except Exception:
                        pass

        # Etapa 3: Treino da árvore de decisão
        print("\n[3/4] Treinando árvore de decisão...")
        train_script = "scripts/train_decision_tree.py"
        if os.path.exists(train_script):
            success = run_command([sys.executable, train_script], f)
            if not success:
                print("O treino da árvore teve erros.")
        else:
            print(f"{train_script} não encontrado.")

        # Etapa 4: Testes automatizados
        print("\n[4/4] Rodando testes unitários...")
        success = run_command([sys.executable, "-m", "pytest", "tests/test_decision_tree.py", "-v"], f)
        if not success:
            print("Alguns testes falharam.")
        else:
            print("Todos os testes passaram.")

    print(f"\nPipeline finalizado! Verifique {output_filename} para o log completo.")


if __name__ == "__main__":
    main()