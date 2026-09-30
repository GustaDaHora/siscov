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


def resolve_sbert_script(notebooks_dir="notebooks"):
    """
    Resolve qual script rodar para a etapa de NLP:
    - se existir notebooks/sbert.py, roda direto (sem conversão);
    - senão, se existir notebooks/sbert.ipynb, converte via nbconvert;
    - senão, avisa e pula a etapa.
    Retorna (nome_do_script, precisa_limpar_depois).
    """
    py_path = os.path.join(notebooks_dir, "sbert.py")
    ipynb_path = os.path.join(notebooks_dir, "sbert.ipynb")

    if os.path.exists(py_path):
        return "sbert.py", False

    if os.path.exists(ipynb_path):
        print("Convertendo notebooks/sbert.ipynb para script...")
        res = subprocess.run(
            ["jupyter", "nbconvert", "--to", "script", ipynb_path],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        if res.returncode == 0:
            return "sbert.py", True
        print(f"Falha ao converter notebook. Erro: {res.stderr}")
        return None, False

    print("Nenhum sbert.py ou sbert.ipynb encontrado em notebooks/. Etapa de NLP será pulada.")
    return None, False


def main():
    output_filename = "OUTPUT.TXT"
    print(f"Iniciando pipeline. Toda a saída será salva em {output_filename}")

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write("=== COVALIDACAO SYSTEM: TEST PIPELINE OUTPUT ===\n")

        # Etapa 1: NLP (SBERT)
        print("\n[1/3] Executando etapa de NLP (SBERT)...")
        script_name, precisa_limpar = resolve_sbert_script()
        if script_name:
            success = run_command([sys.executable, script_name], f, cwd="notebooks")
            if not success:
                print("Aviso: a etapa de NLP teve erros.")
            if precisa_limpar:
                script_path = os.path.join("notebooks", script_name)
                if os.path.exists(script_path):
                    try:
                        os.remove(script_path)
                    except Exception:
                        pass

        # Etapa 2: Treino da árvore de decisão
        print("\n[2/3] Treinando árvore de decisão...")
        train_script = "scripts/train_decision_tree.py"
        if os.path.exists(train_script):
            success = run_command([sys.executable, train_script], f)
            if not success:
                print("O treino da árvore teve erros.")
        else:
            print(f"{train_script} não encontrado.")

        # Etapa 3: Testes automatizados
        print("\n[3/3] Rodando testes unitários...")
        success = run_command([sys.executable, "-m", "pytest", "tests/test_decision_tree.py", "-v"], f)
        if not success:
            print("Alguns testes falharam.")
        else:
            print("Todos os testes passaram.")

    print(f"\nPipeline finalizado! Verifique {output_filename} para o log completo.")


if __name__ == "__main__":
    main()