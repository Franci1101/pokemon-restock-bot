import json
import time
import asyncio


from database import (
    init_db,
    get_product_state,
    save_product_state,
    save_alert,
    save_price_history,
    get_average_price
)

from notifier import send_alert
from scanners.fantasiastore import scan_category as scan_fantasiastore_category


CHECK_INTERVAL_SECONDS = 300

async def send_alerts(products_to_alert):
    for product in products_to_alert:

        try:
            await send_alert(product)
            save_alert(product)
            await asyncio.sleep(1)

        except Exception as e:
            print("Errore invio alert:", e)

def load_watchlist():
    with open("watchlist.json", "r", encoding="utf-8") as file:
        return json.load(file)


def should_send_alert(product, old_state):

    if not product["available"]:
        return False

    price = product.get("price")

    if price is None:
        return False
    
    avg_price = get_average_price(product["id"])

    min_average_price = product.get("min_average_price")

    if min_average_price is not None:

        # Se non abbiamo ancora storico,
        # usiamo temporaneamente il prezzo attuale
        reference_price = avg_price if avg_price is not None else price

        if reference_price < min_average_price:
            return False

    if is_price_anomaly(product):
        return True

    if old_state is None:
        return True

    if old_state["available"] is False and product["available"] is True:
        return True

    old_price = old_state.get("last_price")
    new_price = product.get("price")

    if old_price and new_price and new_price < old_price:
        return True

    return False

def is_price_anomaly(product):
    price = product.get("price")

    if price is None:
        return False

    avg_price = get_average_price(product["id"])

    if avg_price is None:
        return False

    if price <= avg_price * 0.70:
        product["price_anomaly"] = True
        product["average_price"] = round(avg_price, 2)
        product["discount_percent"] = round((1 - price / avg_price) * 100)

        return True

    return False

def passes_keyword_filters(product, item):

    title = product["name"].lower()

    exclude_keywords = item.get("exclude_keywords", [])
    keep_keywords = item.get("keep_keywords", [])

    # PRIORITÀ: escludi subito roba inutile
    if any(keyword.lower() in title for keyword in exclude_keywords):
        return False

    # Deve contenere almeno una keyword interessante
    if keep_keywords:
        if not any(keyword.lower() in title for keyword in keep_keywords):
            return False

    return True

def scan_item(item):
    if item["store"] == "fantasiastore":
        return scan_fantasiastore_category(item)

    raise ValueError(f"Store non supportato: {item['store']}")


def run_monitor():
    watchlist = load_watchlist()
    products_to_alert = []

    for item in watchlist:
        print(f"\nControllo sorgente: {item['store']}")

        products = scan_item(item)

        print(f"Prodotti trovati: {len(products)}")

        for product in products:
            if not passes_keyword_filters(product, item):
                print("Prodotto filtrato.")
                continue

            print(f"\nProdotto: {product['name']}")
            print(f"Disponibile: {product['available']}")
            print(f"Prezzo: {product.get('price')}")
            

            old_state = get_product_state(product["id"])

            print(f"Stato precedente: {old_state}")

            if should_send_alert(product, old_state):
                print("Alert da inviare!")
                products_to_alert.append(product)
            else:
                print("Nessun alert.")

            save_price_history(
                product["id"],
                product.get("price")
            )

            save_product_state(
                product["id"],
                product["available"],
                product.get("price")
            )

    if products_to_alert:
        asyncio.run(send_alerts(products_to_alert))


init_db()

while True:
    try:
        run_monitor()
    except Exception as e:
        print("Errore generale:", e)

    print(f"\nAttendo {CHECK_INTERVAL_SECONDS} secondi...\n")
    time.sleep(CHECK_INTERVAL_SECONDS)