from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = ROOT / "data" / "silver" / "resultados_provas_2026.csv"


def main():
    if not INPUT_FILE.exists():
        print(f"Arquivo não encontrado: {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)

    print("=" * 55)
    print("VALIDAÇÃO DOS DADOS - STOCK CAR ANALYTICS")
    print("=" * 55)

    print(f"\nQuantidade de registros: {len(df)}")
    print(f"Quantidade de colunas: {len(df.columns)}")
    print(f"Pilotos distintos: {df['piloto'].nunique()}")
    print(f"Cidades/circuitos distintos: {df['cidade'].nunique()}")

    print("\nValores ausentes por coluna:")
    print(df.isna().sum().to_string())

    print("\nRegistros duplicados:")
    print(df.duplicated().sum())

    print("\nResultados sem pontuação numérica:")
    print(df["pontos_prova"].isna().sum())

    print("\nStatus encontrados:")
    print(
        df["status_resultado"]
        .fillna("OK")
        .value_counts()
        .to_string()
    )

    print("\nRegistros de exemplo:")
    print(df.head(5).to_string(index=False))

    print("\nValidação concluída.")


if __name__ == "__main__":
    main()