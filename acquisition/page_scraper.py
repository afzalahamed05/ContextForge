import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


HEADERS = {
    "User-Agent": "ContextForge Compliance Research Bot"
}


def extract_pdf_links(page_url):

    try:
        r = requests.get(page_url, headers=HEADERS, timeout=15)
        r.raise_for_status()
    except Exception as e:
        print(f"[SCRAPER ERROR] {page_url} -> {e}")
        return []

    soup = BeautifulSoup(r.text, "lxml")

    links = set()

    for a in soup.find_all("a", href=True):
        href = a["href"]

        if ".pdf" in href.lower():
            absolute_url = urljoin(page_url, href)
            links.add(absolute_url)

    return list(links)
