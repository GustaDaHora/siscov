import subprocess
import sys
import os

def run_command(command, log_file, cwd=None):
    """Run a command and append its output to log_file"""
    print(f"Running: {' '.join(command)}")
    log_file.write(f"\n{'='*60}\n")
    log_file.write(f"Executing: {' '.join(command)}\n")
    log_file.write(f"{'='*60}\n")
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
    output_filename = "OUTPUT.TXT"
    print(f"Starting pipeline. All outputs will be saved to {output_filename}")
    
    # Notebooks to convert and run
    notebooks = [
        "notebooks/02_teste_tfidf.ipynb",
        "notebooks/03_teste_sbert.ipynb"
    ]
    
    scripts = []
    
    # Step 1: Convert notebooks to python scripts
    print("\n[1/4] Converting notebooks to Python scripts...")
    for nb in notebooks:
        if not os.path.exists(nb):
            print(f"Notebook {nb} not found. Skipping.")
            continue
            
        print(f"Converting {nb}...")
        res = subprocess.run(["jupyter", "nbconvert", "--to", "script", nb], 
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if res.returncode == 0:
            script_path = nb.replace(".ipynb", ".py")
            scripts.append(script_path)
            print(f"Successfully converted to {script_path}")
        else:
            print(f"Failed to convert {nb}. Error: {res.stderr}")

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write("=== COVALIDACAO SYSTEM: TEST PIPELINE OUTPUT ===\n")
        
        # Step 2: Run the converted notebook scripts
        print("\n[2/4] Running NLP Notebook Scripts...")
        for script in scripts:
            success = run_command([sys.executable, os.path.basename(script)], f, cwd="notebooks")
            if not success:
                print(f"Warning: Script {script} had errors.")
            # Limpar o script .py convertido para manter a pasta notebooks/ limpa
            if os.path.exists(script):
                try:
                    os.remove(script)
                except Exception:
                    pass
                
        # Step 3: Run Decision Tree Training
        print("\n[3/4] Running Decision Tree Training...")
        train_script = "scripts/train_decision_tree.py"
        if os.path.exists(train_script):
            success = run_command([sys.executable, train_script], f)
            if not success:
                print("Decision tree training had errors.")
        else:
            print(f"{train_script} not found.")

        # Step 4: Run Pytest
        print("\n[4/4] Running Unit Tests...")
        success = run_command([sys.executable, "-m", "pytest", "tests/test_decision_tree.py", "-v"], f)
        if not success:
            print("Some tests failed.")
        else:
            print("All tests passed successfully.")

    print(f"\nPipeline finished! Check {output_filename} for full logs.")

if __name__ == "__main__":
    main()
