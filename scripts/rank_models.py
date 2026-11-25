"""Consolida os resultados das famílias em um ranking orientado à segurança."""

from pathlib import Path
import argparse

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {
    "Árvores e ensemble": ROOT / "familia_arvores_ensemble" / "resultados",
    "Modelos lineares": ROOT / "familia_modelos_lineares" / "resultados",
    "Modelos por distância": ROOT / "familia_modelos_distancia" / "resultados",
}


def _load_results(metric_filename: str) -> pd.DataFrame:
    frames = []
    for family, results_dir in FAMILIES.items():
        paths = sorted((results_dir / "experimentos").glob(f"*/{metric_filename}"))
        if not paths and (results_dir / metric_filename).exists():
            paths = [results_dir / metric_filename]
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
        raise FileNotFoundError(f"Nenhuma métrica {metric_filename} encontrada.")
    return pd.concat(frames, ignore_index=True)


def _print_cv_ranking() -> None:
    try:
        ranking = _load_results("metricas_cv_resumo.csv")
    except FileNotFoundError as exc:
        print(f"\nRanking CV não gerado: {exc}")
        return

    # Usa métricas OOF calculadas sobre todas as validações, com a mesma
    # prioridade de segurança do ranking hold-out.
    ranking = ranking.sort_values(
        ["oof_falsos_positivos", "oof_precision", "oof_pr_auc", "oof_f1"],
        ascending=[True, False, False, False],
    ).reset_index(drop=True)
    ranking.insert(0, "posicao", ranking.index + 1)
    columns = [
        "posicao", "modelo", "familia", "encoder", "preprocessamento", "modo_amostragem",
        "oof_falsos_positivos", "oof_precision", "oof_recall", "oof_f1", "oof_roc_auc", "oof_pr_auc",
    ]
    display = ranking[columns].copy()
    for column in ["oof_precision", "oof_recall", "oof_f1", "oof_roc_auc", "oof_pr_auc"]:
        display[column] = display[column].map(lambda value: f"{value:.3f}")
    print("\nRANKING — validação cruzada (OOF, segurança primeiro)\n")
    print(display.to_string(index=False))

    output = ROOT / "models" / "ranking_modelos_cv.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    ranking.to_csv(output, index=False)
    print(f"\nRanking CV salvo em: {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Consolida rankings hold-out e validação cruzada.")
    parser.add_argument("--validacao-cruzada", action="store_true",
                        help="Gera também o ranking com as métricas OOF da validação cruzada.")
    args = parser.parse_args()

    ranking = _load_results("metricas_holdout.csv")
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
    if args.validacao_cruzada:
        _print_cv_ranking()


if __name__ == "__main__":
    main()
