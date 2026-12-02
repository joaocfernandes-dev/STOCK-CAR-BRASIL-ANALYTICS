from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    ROOT / "data" / "silver" / "resultados_provas_2026.csv"
)

GOLD_DIR = ROOT / "data" / "gold"


def main():
    if not INPUT_FILE.exists():
        print(f"Arquivo não encontrado: {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)

    # Converte pontos para números e ignora status sem pontuação.
    df["pontos_prova"] = pd.to_numeric(
        df["pontos_prova"],
        errors="coerce",
    )

    # Somente provas com pontuação numérica entram na soma.
    valid = df.dropna(subset=["pontos_prova"]).copy()

    if valid.empty:
        print("Nenhuma pontuação numérica encontrada.")
        return

    # Indicadores consolidados por piloto.
    summary = (
        valid.groupby(
            ["temporada", "piloto"],
            as_index=False,
        )
        .agg(
            provas_com_pontuacao=("pontos_prova", "count"),
            pontos_somados_provas=("pontos_prova", "sum"),
            media_pontos_prova=("pontos_prova", "mean"),
            maior_pontuacao_prova=("pontos_prova", "max"),
            menor_pontuacao_prova=("pontos_prova", "min"),
            etapas_disputadas=("cidade", "nunique"),
        )
    )

    summary["pontos_somados_provas"] = (
        summary["pontos_somados_provas"].round(2)
    )
    summary["media_pontos_prova"] = (
        summary["media_pontos_prova"].round(2)
    )

    # Ordenação analítica, não classificação oficial do campeonato.
    summary = summary.sort_values(
        "pontos_somados_provas",
        ascending=False,
    )

    GOLD_DIR.mkdir(parents=True, exist_ok=True)

    output = GOLD_DIR / "indicadores_pilotos_2026.csv"
    summary.to_csv(output, index=False, encoding="utf-8-sig")

    print("=" * 55)
    print("CAMADA GOLD GERADA")
    print("=" * 55)
    print(f"Pilotos analisados: {len(summary)}")
    print(f"Arquivo: {output}")
    print("\nTop 5 por soma dos pontos das provas extraídas:")
    print(summary.head(5).to_string(index=False))

    print(
        "\nAtenção: a soma é um indicador analítico calculado "
        "a partir das provas extraídas, não necessariamente "
        "a pontuação oficial do campeonato."
    )


if __name__ == "__main__":
    main()