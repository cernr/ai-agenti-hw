from __future__ import annotations

from agents import function_tool

from .db import find_products_by_name, get_product_details, query_stock_db, update_stock_db


@function_tool
def query_stock(product_name: str | None = None) -> str:
    """Vrátí aktuální stav skladu pro jeden produkt nebo pro všechny produkty."""
    rows = query_stock_db(product_name)
    if not rows:
        if product_name:
            return f"Produkt '{product_name}' nebyl nalezen."
        return "Na skladě nejsou žádné produkty."

    if product_name:
        product = rows[0]
        return (
            f"Produkt '{product['name']}' má na skladě {product['stock']} ks. "
            f"(SKU: {product['sku']}, kategorie: {product['category']}, cena: {product['unit_price']} Kč)"
        )

    lines = [
        f"{product['name']}: {product['stock']} ks ({product['category']})"
        for product in rows
    ]
    return "\n".join(lines)


@function_tool
def update_stock(product_name: str, quantity_change: int, reason: str = "manual_change") -> str:
    """Upraví množství produktu na skladě. Kladné číslo znamená příjem, záporné výdej/prodej."""
    result = update_stock_db(product_name, quantity_change, reason)
    return (
        f"Množství produktu '{result['product']}' bylo upraveno o {result['quantity_change']} ks. "
        f"Před změnou: {result['old_stock']} ks, po změně: {result['new_stock']} ks."
    )


@function_tool
def search_products(query: str) -> str:
    """Najde produkty podle názvu nebo SKU. Vrací seznam relevantních položek."""
    rows = find_products_by_name(query)
    if not rows:
        return f"Pro hledaný výraz '{query}' nebyl nalezen žádný produkt."

    lines = [
        f"- {product['name']} ({product['sku']}): {product['stock']} ks, {product['category']}"
        for product in rows
    ]
    return "\n".join(lines)


@function_tool
def get_product_details(product_name: str) -> str:
    """Vrátí detail produktu včetně SKU, kategorie, ceny a aktuálního množství."""
    product = get_product_details(product_name)
    if not product:
        return f"Produkt '{product_name}' nebyl nalezen."

    return (
        f"Produkt: {product['name']}\n"
        f"SKU: {product['sku']}\n"
        f"Kategorie: {product['category']}\n"
        f"Cena: {product['unit_price']} Kč\n"
        f"Na skladě: {product['stock']} ks"
    )


def offline_demo_response(prompt: str) -> str:
    """Fallback logic used when no OpenAI API key is configured."""
    user_text = prompt.lower().strip()

    if "kolik" in user_text and "sklad" in user_text:
        for product in find_products_by_name(""):
            if "laptop" in user_text and product["name"].lower().startswith("laptop"):
                return f"Laptop Pro 14 má na skladě {product['stock']} ks."
        return "Na skladě je několik produktů. Zadejte přesný název produktu."

    if "přidej" in user_text or "pridej" in user_text:
        for name in ["Laptop Pro 14", "Mechanická klávesnice", "Myš bezdrátová", "Monitor 27", "USB-C kabel"]:
            if name.lower() in user_text:
                amount = 10
                result = update_stock_db(name, amount, "offline_demo")
                return (
                    f"Přidal jsem {amount} ks produktu '{name}'. "
                    f"Nový stav: {result['new_stock']} ks."
                )

    if "vyhledej" in user_text or "hledat" in user_text or "produkt" in user_text:
        search_term = user_text.replace("vyhledej", "").replace("hledat", "").replace("produkt", "").strip()
        if not search_term:
            search_term = ""
        rows = find_products_by_name(search_term)
        if not rows:
            return "Nebyly nalezeny žádné produkty."
        return "\n".join(f"- {row['name']} ({row['stock']} ks)" for row in rows[:5])

    if "laptop" in user_text:
        product = get_product_details("Laptop Pro 14")
        if product:
            return f"Laptop Pro 14 má na skladě {product['stock']} ks."

    return "Jsem offline demo mód. Zadejte konkrétní produkt a požadovanou akci."
