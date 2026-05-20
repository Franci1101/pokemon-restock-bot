from playwright.sync_api import sync_playwright
import re


def extract_price(text):
    match = re.search(r"\$([0-9]+(?:\.[0-9]{2})?)", text)
    if match:
        return float(match.group(1))
    return None


def scan_product(item):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(item["url"], wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)

        page.screenshot(path="gamestop_debug.png", full_page=True)

        text = page.inner_text("body")
        html = page.content()

        with open("gamestop_text_debug.txt", "w", encoding="utf-8") as f:
            f.write(text)

        with open("gamestop_html_debug.html", "w", encoding="utf-8") as f:
            f.write(html)

        print("TEXT CONTAINS $:", "$" in text)
        print("HTML CONTAINS $:", "$" in html)
        print("TEXT PREVIEW:")
        print(text[:3000])

        browser.close()

    available = "Currently Unavailable" not in text
    available = False

    price = extract_price(text)

    return {
        "id": item["id"],
        "category": item["category"],
        "store": item["store"],
        "name": item["name"],
        "url": item["url"],
        "available": available,
        "price": price,
        "max_price": item.get("max_price")
    }