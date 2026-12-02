
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent


def main():
    print("=" * 55)
    print("STOCK CAR ANALYTICS")
    print("=" * 55)
    print(f"Diretório do projeto: {PROJECT_ROOT}")
    print("Ambiente inicializado com sucesso.")
    print("Próxima etapa: ingestão de dados reais.")


if __name__ == "__main__":
    main()
