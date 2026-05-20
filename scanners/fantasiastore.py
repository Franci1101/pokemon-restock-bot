import requests
from bs4 import BeautifulSoup
import re

BASE_URL = "https://fantasiastore.it"


def parse_price(text):
    match = re.search(r"(\d+[,.]\d{2})\s*€", text)
    if match:
        return float(match.group(1).replace(",", "."))
    return None


def normalize_url(href):
    if not href.startswith("http"):
        return BASE_URL + href
    return href


def normalize_image_url(src):
    if src.startswith("//"):
        return "https:" + src

    if src.startswith("/"):
        return BASE_URL + src

    return src


def is_product_url(url):
    if not url.endswith(".html"):
        return False

    if not re.search(r"/\d{4,}-", url):
        return False

    if "pokemon" not in url.lower():
        return False

    excluded = [
        "magic-the-gathering",
        "lorcana",
        "official-card-game",
        "yu-gi-oh",
        "yugioh",
    ]

    return not any(word in url.lower() for word in excluded)


def detect_availability(text):
    lower = text.lower()

    if "prodotto disponibile" in lower:
        return True

    if "aggiungi al carrello" in lower:
        return True

    if "prodotto non disponibile" in lower:
        return False

    if "avvisami quando disponibile" in lower:
        return False

    if "esaurito" in lower:
        return False

    return False


def extract_product_image(soup):
    og_image = soup.find("meta", property="og:image")
    if og_image and og_image.get("content"):
        return normalize_image_url(og_image["content"])

    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")

        if not src:
            continue

        src_lower = src.lower()

        if "logo" in src_lower:
            continue

        if "fantasia" in src_lower and "products" not in src_lower:
            continue

        if "/p/" in src_lower or "products" in src_lower:
            return normalize_image_url(src)

    return None


def scan_product_page(url, item):
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(url, headers=headers, timeout=20)
    soup = BeautifulSoup(response.text, "html.parser")
    text = soup.get_text(" ", strip=True)

    h1 = soup.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else url.split("/")[-1]

    price = parse_price(text)
    available = detect_availability(text)
    image = extract_product_image(soup)

    return {
        "id": url,
        "category": item.get("category", "pokemon"),
        "store": "FantasiaStore",
        "name": title,
        "url": url,
        "available": available,
        "image_url": image,
        "price": price,
        "max_price": item.get("max_price")
    }


def build_page_url(base_url, page_number):
    if page_number == 1:
        return base_url

    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}page={page_number}"


def scan_category(item):
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    pages = item.get("pages", 1)
    product_urls = set()

    for page_number in range(1, pages + 1):
        page_url = build_page_url(item["url"], page_number)

        print(f"Scansiono pagina: {page_url}")

        response = requests.get(page_url, headers=headers, timeout=20)
        soup = BeautifulSoup(response.text, "html.parser")

        for link in soup.find_all("a", href=True):
            url = normalize_url(link["href"])

            if is_product_url(url):
                product_urls.add(url)

    products = []

    for url in product_urls:
        try:
            product = scan_product_page(url, item)

            if product["price"] is not None:
                products.append(product)

        except Exception as e:
            print("Errore prodotto:", url, e)

    return products