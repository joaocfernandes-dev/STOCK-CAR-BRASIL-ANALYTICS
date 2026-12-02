from pathlib import Path
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"


def main():
    files = sorted(
        BRONZE_DIR.glob("cba_*.html"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    if not files:
        print("Nenhum HTML encontrado.")
        return

    html_path = files[0]
    soup = BeautifulSoup(
        html_path.read_text(encoding="utf-8", errors="replace"),
        "lxml",
    )

    # Bloco que contém o cabeçalho e a classificação.
    container = soup.select_one("div.tableClass.novalinha")

    if container is None:
        print("Bloco div.tableClass.novalinha não encontrado.")
        return

    print(f"Arquivo: {html_path.name}")
    print(f"Elemento principal: {container.name}")
    print(f"Classes: {container.get('class')}")

    # Mostra a estrutura dos primeiros elementos do bloco.
    for child_index, child in enumerate(
        container.find_all(recursive=False),
        start=1,
    ):
        print("\n" + "=" * 70)
        print(f"FILHO DIRETO {child_index}: <{child.name}>")
        print(f"Classes: {child.get('class', [])}")
        print(f"ID: {child.get('id', '')}")
        print(f"Texto: {child.get_text(' ', strip=True)[:500]}")
        print("HTML:")
        print(child.prettify()[:3000])

    # Procura todos os elementos que têm a classe resultado.
    results = container.select(".resultado")
    print("\n" + "=" * 70)
    print(f"TOTAL DE ELEMENTOS .resultado: {len(results)}")

    for index, result in enumerate(results[:15], start=1):
        print(f"{index}: {result.get_text(' ', strip=True)}")
        print(f"   HTML: {result}")

    print("\nInspeção concluída.")


if __name__ == "__main__":
    main()