"""Consolida os resultados das famílias em um ranking orientado à segurança."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {
    "Árvores e ensemble": ROOT / "familia_arvores_ensemble" / "resultados",
    "Modelos lineares": ROOT / "familia_modelos_lineares" / "resultados",
    "Modelos por distância": ROOT / "familia_modelos_distancia" / "resultados",
}


def main() -> None:
    frames = []
    for family, results_dir in FAMILIES.items():
        paths = sorted((results_dir / "experimentos").glob("*/metricas_holdout.csv"))
        if not paths and (results_dir / "metricas_holdout.csv").exists():
            paths = [results_dir / "metricas_holdout.csv"]
        if not paths:
            print(f"Resultado não encontrado: {results_dir}")
            continue
        for path in paths:
            frame = pd.read_csv(path)
            for column in ["modo_amostragem", "encoder", "preprocessamento"]:
                if column not in frame.columns:
                    frame[column] = "não informado"
            frame.insert(0, "familia", family)
            frames.append(frame)

    if not frames:
        raise FileNotFoundError("Nenhuma métrica encontrada. Execute os scripts train.py primeiro.")

    ranking = pd.concat(frames, ignore_index=True)
    # Em covalidação, uma aprovação incorreta é o maior risco. Os demais
    # critérios só desempatarão modelos com a mesma quantidade de falsos positivos.
    ranking = ranking.sort_values(
        ["teste_falsos_positivos", "teste_precision", "teste_pr_auc", "teste_f1"],
        ascending=[True, False, False, False],
    ).reset_index(drop=True)
    ranking.insert(0, "posicao", ranking.index + 1)

    xgboost_executado = (ranking["modelo"] == "xgboost").any()
    if not xgboost_executado:
        print("Observação: XGBoost não entrou no ranking porque não está instalado/executado.")

    columns = [
        "posicao", "modelo", "familia", "encoder", "preprocessamento", "modo_amostragem", "teste_falsos_positivos",
        "teste_precision", "teste_recall", "teste_f1", "teste_roc_auc", "teste_pr_auc",
    ]
    display = ranking[columns].copy()
    for column in ["teste_precision", "teste_recall", "teste_f1", "teste_roc_auc", "teste_pr_auc"]:
        display[column] = display[column].map(lambda value: f"{value:.3f}")
    print("\nRANKING — hold-out de teste (segurança primeiro)\n")
    print(display.to_string(index=False))

    output = ROOT / "models" / "ranking_modelos.csv"
    ranking.to_csv(output, index=False)
    print(f"\nRanking salvo em: {output}")


if __name__ == "__main__":
    main()
