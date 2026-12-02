from pathlib import Path
import csv
import re

from bs4 import BeautifulSoup


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"
SILVER_DIR = PROJECT_ROOT / "data" / "silver"

SEASON = 2026


def find_number(value):
    """Converte um valor numérico em texto para formato decimal."""
    if not value:
        return ""

    match = re.search(r"-?\d+(?:[.,]\d+)?", value)

    if not match:
        return ""

    return match.group(0).replace(",", ".")


def main():
    files = sorted(
        BRONZE_DIR.glob("cba_*.html"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    if not files:
        print("ERRO: nenhum HTML encontrado na camada Bronze.")
        return

    html_path = files[0]

    html = html_path.read_text(
        encoding="utf-8",
        errors="replace",
    )

    soup = BeautifulSoup(html, "lxml")
    container = soup.select_one("div.tableClass.novalinha")

    if container is None:
        print("ERRO: bloco da classificação não encontrado.")
        return

    records = []
    drivers_found = set()
    events_found = set()

    # Cada UL direto representa uma linha da classificação.
    rows = container.find_all("ul", recursive=False)

    for row in rows:
        name_element = row.select_one("li.piloto h4")

        # Ignora o cabeçalho e linhas sem nome de piloto.
        if name_element is None:
            continue

        driver = name_element.get_text(" ", strip=True)

        position_element = row.select_one("li.pos")
        position_text = (
            position_element.get_text(" ", strip=True)
            if position_element
            else ""
        )

        position_number = find_number(position_text)

        drivers_found.add(driver)

        # Cada li.temporada representa uma etapa.
        events = row.find_all(
            "li",
            class_="temporada",
            recursive=False,
        )

        for event in events:
            circuit_element = event.select_one(".circuito")
            city_element = event.select_one(".cidade")
            event_points_element = event.select_one(".pts")

            circuit = (
                circuit_element.get_text(" ", strip=True)
                if circuit_element
                else ""
            )

            city = (
                city_element.get_text(" ", strip=True)
                if city_element
                else ""
            )

            event_points = find_number(
                event_points_element.get_text(" ", strip=True)
                if event_points_element
                else ""
            )

            events_found.add(city or circuit)

            # Cada LI dentro desta lista representa uma prova.
            races = event.select(".moreInfo > ul > li")

            for race in races:
                race_element = race.select_one(".prova")
                date_element = race.select_one(".local")
                result_element = race.select_one(".resultado")

                if result_element is None:
                    continue

                race_name = (
                    race_element.get_text(" ", strip=True)
                    if race_element
                    else ""
                )

                race_number = find_number(race_name)

                race_date = (
                    date_element.get_text(" ", strip=True)
                    if date_element
                    else ""
                )

                raw_result = result_element.get_text(
                    " ",
                    strip=True,
                )

                numeric_points = find_number(raw_result)

                # Preserva status como NC, NP, ED e ET.
                result_status = (
                    ""
                    if numeric_points != ""
                    else raw_result
                )

                records.append({
                    "temporada": SEASON,
                    "posicao_geral": position_number,
                    "piloto": driver,
                    "circuito": circuit,
                    "cidade": city,
                    "data_prova": race_date,
                    "numero_prova": race_number,
                    "pontos_prova": numeric_points,
                    "status_resultado": result_status,
                    "pontos_etapa": event_points,
                })

    if not records:
        print("Nenhum resultado foi extraído.")
        print("Precisamos revisar a estrutura do HTML.")
        return

    SILVER_DIR.mkdir(parents=True, exist_ok=True)

    output_path = (
        SILVER_DIR / f"resultados_provas_{SEASON}.csv"
    )

    fields = [
        "temporada",
        "posicao_geral",
        "piloto",
        "circuito",
        "cidade",
        "data_prova",
        "numero_prova",
        "pontos_prova",
        "status_resultado",
        "pontos_etapa",
    ]

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(records)

    print("=" * 55)
    print("EXTRAÇÃO DA CLASSIFICAÇÃO CONCLUÍDA")
    print("=" * 55)
    print(f"Arquivo de origem: {html_path.name}")
    print(f"Pilotos encontrados: {len(drivers_found)}")
    print(f"Etapas encontradas: {len(events_found)}")
    print(f"Resultados extraídos: {len(records)}")
    print(f"CSV gerado: {output_path}")
    print("\nPrimeiros 5 registros:")

    for record in records[:5]:
        print(
            f"{record['piloto']} | "
            f"{record['cidade']} | "
            f"Prova {record['numero_prova']} | "
            f"Pontos: {record['pontos_prova']} | "
            f"Status: {record['status_resultado'] or 'OK'}"
        )


if __name__ == "__main__":
    main()