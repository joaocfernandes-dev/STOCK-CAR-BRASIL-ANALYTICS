
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = ROOT / "data" / "silver" / "resultados_provas_2026.csv"
OUTPUT_FILE = ROOT / "data" / "gold" / "driver_ratings_2026.csv"


def percentile_score(series, higher_is_better=True):
    """Transforma uma métrica em uma nota relativa de 0 a 100."""
    ranked = series.rank(method="average", pct=True)

    if not higher_is_better:
        ranked = 1 - ranked + (1 / len(series))

    return (ranked * 100).clip(0, 100)


def build_ratings():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {INPUT_FILE}")

    df = pd.read_csv(INPUT_FILE)

    df["pontos_prova"] = pd.to_numeric(
        df["pontos_prova"], errors="coerce"
    )

    df["temporada"] = df["temporada"].astype(str)

    records = []

    for season, season_df in df.groupby("temporada"):

        metrics = (
            season_df.groupby("piloto")
            .agg(
                provas_registradas=("pontos_prova", "size"),
                provas_com_pontuacao=("pontos_prova", "count"),
                media_pontos=("pontos_prova", "mean"),
                desvio_pontos=("pontos_prova", "std"),
                melhor_pontuacao=("pontos_prova", "max"),
            )
            .reset_index()
        )

        metrics["desvio_pontos"] = metrics["desvio_pontos"].fillna(0)

        metrics["taxa_participacao"] = (
            metrics["provas_com_pontuacao"]
            / metrics["provas_registradas"]
            * 100
        )

        metrics["coeficiente_variacao"] = (
            metrics["desvio_pontos"]
            / metrics["media_pontos"].replace(0, pd.NA)
        ).fillna(0)

        # Notas relativas dentro da mesma temporada
        metrics["nota_desempenho"] = percentile_score(
            metrics["media_pontos"]
        )

        metrics["nota_consistencia"] = percentile_score(
            metrics["coeficiente_variacao"],
            higher_is_better=False,
        )

        metrics["nota_pico"] = percentile_score(
            metrics["melhor_pontuacao"]
        )

        metrics["nota_participacao"] = percentile_score(
            metrics["taxa_participacao"]
        )

        # Driver Rating: índice composto ponderado
        metrics["driver_rating"] = (
            metrics["nota_desempenho"] * 0.45
            + metrics["nota_consistencia"] * 0.25
            + metrics["nota_pico"] * 0.15
            + metrics["nota_participacao"] * 0.15
        )

        metrics["driver_rating"] = metrics["driver_rating"].round(1)

        for column in [
            "nota_desempenho",
            "nota_consistencia",
            "nota_pico",
            "nota_participacao",
        ]:
            metrics[column] = metrics[column].round(1)

        metrics["temporada"] = season

        metrics["classificacao_rating"] = (
            metrics["driver_rating"]
            .rank(method="min", ascending=False)
            .astype(int)
        )

        records.append(metrics)

    result = pd.concat(records, ignore_index=True)

    result = result.sort_values(
        ["temporada", "driver_rating"],
        ascending=[True, False],
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    result.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nDRIVER RATING GERADO COM SUCESSO!")
    print(f"Arquivo: {OUTPUT_FILE}")

    print("\nRANKING DE PILOTOS:\n")

    print(
        result[
            [
                "classificacao_rating",
                "piloto",
                "driver_rating",
                "nota_desempenho",
                "nota_consistencia",
                "nota_pico",
                "nota_participacao",
            ]
        ].to_string(index=False)
    )

    print("\nModelo: Driver Rating estatístico relativo")
    print("Pesos: Desempenho 45% | Consistência 25%")
    print("       Pico 15% | Participação 15%")


if __name__ == "__main__":
    build_ratings()
