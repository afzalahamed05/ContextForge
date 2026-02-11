import yaml
from acquisition.downloader import download_file
from acquisition.page_scraper import extract_pdf_links


SOURCES_FILE = "acquisition/sources.yaml"


def load_sources():
    with open(SOURCES_FILE, "r") as f:
        return yaml.safe_load(f)["sources"]


def handle_static_links(source):

    links = source.get("pdf_links", [])
    source_name = source["name"]

    for url in links:
        download_file(url, source_name)


def handle_page_scrape(source):

    listing_page = source.get("listing_page")
    source_name = source["name"]

    scraped_links = extract_pdf_links(listing_page)

    static_links = source.get("pdf_links", [])

    all_links = list(set(scraped_links + static_links))

    for url in all_links:
        download_file(url, source_name)


def handle_api_source(source):

    # Placeholder for future API integration
    # data.gov API requires auth and dataset filtering
    print(f"[API SOURCE REGISTERED] {source['name']} — Implement later.")


def run_scheduler():

    sources = load_sources()

    for source in sources:

        try:
            print(f"\n=== Processing Source: {source['name']} ===")

            if source["type"] == "static_links":
                handle_static_links(source)

            elif source["type"] == "page_scrape":
                handle_page_scrape(source)

            elif source["type"] == "api":
                handle_api_source(source)

            else:
                print(f"[UNKNOWN TYPE] {source['name']}")

        except Exception as e:
            print(f"[SOURCE FAILURE] {source['name']} -> {e}")
