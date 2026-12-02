
import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup


PROJECT_ROOT = Path(__file__).resolve().parents[2]

BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"
LOG_DIR = PROJECT_ROOT / "logs"

SOURCE_URL = (
    "https://www.cba.org.br/campeonato/"
    "classificacao/212/261/stock-car-pro-series"
)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 Chrome/130.0.0.0 Safari/537.36"
)


def configure_logging():
    """Configura logs no terminal e em arquivo."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(
                LOG_DIR / "pipeline.log",
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
        force=True,
    )


def fetch_source():
    """Baixa a página da fonte oficial."""
    logging.info("Acessando a página da CBA...")

    response = requests.get(
        SOURCE_URL,
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )

    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")

    if "html" not in content_type.lower():
        raise ValueError(
            f"Conteúdo inesperado recebido: {content_type}"
        )

    logging.info("Página recebida. HTTP %s", response.status_code)

    return response


def save_bronze(response):
    """Preserva o HTML original e seus metadados."""
    BRONZE_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%SZ"
    )

    html_path = BRONZE_DIR / f"cba_{timestamp}.html"
    metadata_path = BRONZE_DIR / f"cba_{timestamp}.json"

    html_bytes = response.content
    html_path.write_bytes(html_bytes)

    metadata = {
        "source_url": SOURCE_URL,
        "collected_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "http_status": response.status_code,
        "content_type": response.headers.get("Content-Type"),
        "html_bytes": len(html_bytes),
        "sha256": hashlib.sha256(html_bytes).hexdigest(),
        "html_file": html_path.name,
    }

    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    logging.info("HTML salvo em: %s", html_path)
    logging.info("Metadados salvos em: %s", metadata_path)

    return html_path


def inspect_html(html_path):
    """Inspeciona o HTML salvo sem presumir que existam tabelas."""
    html = html_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "lxml")

    for element in soup(["script", "style", "noscript"]):
        element.decompose()

    visible_text = " ".join(soup.stripped_strings)

    report = {
        "page_title": (
            soup.title.get_text(strip=True)
            if soup.title
            else None
        ),
        "table_count": len(soup.find_all("table")),
        "script_count": len(soup.find_all("script")),
        "html_characters": len(html),
        "visible_text_characters": len(visible_text),
        "contains_stock_car": "stock car" in visible_text.lower(),
        "contains_classification": (
            "classificação" in visible_text.lower()
            or "classificacao" in visible_text.lower()
        ),
        "text_preview": visible_text[:2000],
    }

    return report


def run_ingestion():
    configure_logging()

    logging.info("=== STOCK CAR ANALYTICS ===")
    logging.info("Iniciando ingestão da fonte.")

    try:
        response = fetch_source()
        html_path = save_bronze(response)
        report = inspect_html(html_path)

        report_path = html_path.with_suffix(".report.json")
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        logging.info("Inspeção concluída.")
        logging.info(
            "Quantidade de tabelas HTML: %s",
            report["table_count"],
        )
        logging.info(
            "Texto contém Stock Car: %s",
            report["contains_stock_car"],
        )
        logging.info("Relatório salvo em: %s", report_path)

        print("\n=== RELATÓRIO DA INGESTÃO ===")
        print(json.dumps(report, ensure_ascii=False, indent=2))

        return report

    except requests.RequestException as error:
        logging.exception("Falha ao acessar a fonte: %s", error)
        raise

    except Exception as error:
        logging.exception("Falha na ingestão: %s", error)
        raise


if __name__ == "__main__":
    run_ingestion()
