
from pathlib import Path
from bs4 import BeautifulSoup
import re


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"


def main():
    html_files = sorted(
        BRONZE_DIR.glob("cba_*.html"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    if not html_files:
        print("Nenhum HTML encontrado na pasta Bronze.")
        return

    html_path = html_files[0]
    print(f"Analisando: {html_path.name}")

    html = html_path.read_text(
        encoding="utf-8",
        errors="replace",
    )
    soup = BeautifulSoup(html, "lxml")

    # Localiza nomes conhecidos que aparecem na classificação.
    for name in ["Felipe Fraga", "Gaetano Di Mauro",
                 "Gabriel Casagrande"]:
        found = soup.find_all(
            string=re.compile(re.escape(name), re.IGNORECASE)
        )

        print(f"\n--- {name}: {len(found)} ocorrência(s) ---")

        for text_node in found[:2]:
            element = text_node.parent

            # Inspeciona o elemento e seus ancestrais.
            current = element

            for level in range(5):
                if current is None:
                    break

                classes = current.get("class", [])
                class_text = " ".join(classes) if classes else "(sem classe)"
                text = " ".join(current.stripped_strings)
                text = re.sub(r"\s+", " ", text)

                print(
                    f"Nível {level}: <{current.name}> "
                    f"class='{class_text}'"
                )
                print(f"  Texto: {text[:240]}")

                current = current.parent

    print("\n--- Elementos com classes relacionadas ---")

    keywords = re.compile(
        r"classif|pilot|driver|etapa|race|result|pont|"
        r"position|ranking",
        re.IGNORECASE,
    )

    candidates = []

    for element in soup.find_all(True):
        classes = " ".join(element.get("class", []))
        element_id = element.get("id", "")
        description = f"{classes} {element_id}"

        if keywords.search(description):
            text = " ".join(element.stripped_strings)
            text = re.sub(r"\s+", " ", text)

            if text:
                candidates.append(
                    (element.name, description[:120], text[:180])
                )

    for tag, description, text in candidates[:35]:
        print(f"\n<{tag}> identificador='{description}'")
        print(f"  Texto: {text}")

    print("\nDiagnóstico concluído.")


if __name__ == "__main__":
    main()
