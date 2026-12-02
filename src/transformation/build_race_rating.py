
from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURAÇÕES
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = ROOT / "data" / "silver" / "resultados_provas_2026.csv"

RACE_OUTPUT = ROOT / "data" / "gold" / "race_ratings_2026.csv"

SEASON_OUTPUT = ROOT / "data" / "gold" / "season_ratings_2026.csv"

RACE_KEYS = [
    "temporada",
    "data_prova",
    "circuito",
    "numero_prova",
]

REQUIRED_COLUMNS = [
    "temporada",
    "piloto",
    "data_prova",
    "circuito",
    "numero_prova",
    "pontos_prova",
    "status_resultado",
]


# ============================================================
# CARREGAMENTO
# ============================================================

def load_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Arquivo Silver não encontrado: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Colunas ausentes no arquivo Silver: {missing}"
        )

    df["pontos_prova"] = pd.to_numeric(
        df["pontos_prova"],
        errors="coerce",
    )

    df["temporada"] = df["temporada"].astype(str)

    return df


# ============================================================
# RACE RATING
# ============================================================

def calculate_race_rating(df):

    result = df.copy()

    result["race_rating"] = float("nan")
    result["classificacao_corrida"] = pd.Series(
        pd.NA,
        index=result.index,
        dtype="Int64",
    )

    valid = result.dropna(
        subset=RACE_KEYS + ["piloto", "pontos_prova"]
    ).copy()

    # Cada piloto deve aparecer apenas uma vez por prova.
    duplicate_mask = valid.duplicated(
        subset=RACE_KEYS + ["piloto"],
        keep=False,
    )

    if duplicate_mask.any():
        duplicated = valid.loc[
            duplicate_mask,
            RACE_KEYS + ["piloto"],
        ]

        raise ValueError(
            "Existem pilotos duplicados na mesma prova. "
            "Corrija a Silver antes de calcular o rating.\n"
            f"{duplicated.to_string(index=False)}"
        )

    # Quantidade de pilotos com pontuação numérica em cada prova.
    valid["participantes_avaliados"] = (
        valid.groupby(RACE_KEYS)["piloto"]
        .transform("count")
    )

    # Ranking relativo: maior pontuação recebe melhor posição.
    valid["classificacao_corrida"] = (
        valid.groupby(RACE_KEYS)["pontos_prova"]
        .rank(method="min", ascending=False)
        .astype("Int64")
    )

    # Percentil de desempenho entre os pilotos da mesma prova.
    ranks = (
        valid.groupby(RACE_KEYS)["pontos_prova"]
        .rank(method="average", ascending=True)
    )

    counts = valid["participantes_avaliados"]

    valid["race_rating"] = (
        ((ranks - 1) / (counts - 1).replace(0, 1)) * 10
    )

    # Se todos pontuaram exatamente igual, todos recebem 5.0.
    all_equal = (
        valid.groupby(RACE_KEYS)["pontos_prova"]
        .transform("nunique") == 1
    )

    valid.loc[all_equal, "race_rating"] = 5.0

    # Uma prova com apenas um piloto avaliável não permite comparação.
    valid.loc[counts < 2, "race_rating"] = float("nan")

    valid["race_rating"] = valid["race_rating"].round(2)

    # Atualiza apenas os registros com pontuação numérica.
    result.loc[valid.index, "race_rating"] = valid["race_rating"]

    result.loc[
        valid.index,
        "classificacao_corrida",
    ] = valid["classificacao_corrida"]

    return result


# ============================================================
# SEASON RATING
# ============================================================

def calculate_season_rating(race_data):

    valid = race_data.dropna(
        subset=["race_rating"]
    ).copy()

    season = (
        valid.groupby(
            ["temporada", "piloto"],
            as_index=False,
        )
        .agg(
            season_rating=("race_rating", "mean"),
            corridas_avaliadas=("race_rating", "count"),
            melhor_race_rating=("race_rating", "max"),
            pior_race_rating=("race_rating", "min"),
            pontos_somados=("pontos_prova", "sum"),
        )
    )

    season["season_rating"] = season[
        "season_rating"
    ].round(2)

    season["melhor_race_rating"] = season[
        "melhor_race_rating"
    ].round(2)

    season["pior_race_rating"] = season[
        "pior_race_rating"
    ].round(2)

    season = season.sort_values(
        ["temporada", "season_rating"],
        ascending=[True, False],
    )

    season["classificacao_season"] = (
        season.groupby("temporada")["season_rating"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    return season


# ============================================================
# EXECUÇÃO
# ============================================================

def main():

    print("\nSTOCK CAR ANALYTICS")
    print("GERAÇÃO DE RACE RATING E SEASON RATING")
    print("-" * 55)

    df = load_data()

    print(f"Registros Silver: {len(df)}")
    print(f"Pilotos encontrados: {df['piloto'].nunique()}")

    race_data = calculate_race_rating(df)

    season_data = calculate_season_rating(race_data)

    RACE_OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    race_data.to_csv(
        RACE_OUTPUT,
        index=False,
        encoding="utf-8-sig",
    )

    season_data.to_csv(
        SEASON_OUTPUT,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nRACE RATING GERADO!")
    print(f"Arquivo: {RACE_OUTPUT}")

    print("\nSEASON RATING GERADO!")
    print(f"Arquivo: {SEASON_OUTPUT}")

    print("\nRANKING DA TEMPORADA:")

    print(
        season_data[
            [
                "classificacao_season",
                "piloto",
                "season_rating",
                "corridas_avaliadas",
                "melhor_race_rating",
                "pior_race_rating",
            ]
        ].to_string(index=False)
    )

    print("\nRESUMO:")

    print(
        f"Corridas avaliadas: "
        f"{race_data.dropna(subset=['race_rating'])[RACE_KEYS].drop_duplicates().shape[0]}"
    )

    print(
        f"Registros com Race Rating: "
        f"{race_data['race_rating'].notna().sum()}"
    )

    print(
        f"Registros sem avaliação numérica: "
        f"{race_data['race_rating'].isna().sum()}"
    )

    print("\nPROCESSO CONCLUÍDO!")


if __name__ == "__main__":
    main()
