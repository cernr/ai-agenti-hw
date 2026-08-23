from __future__ import annotations

from typing import Any


def list_mcp_tools() -> dict[str, dict[str, Any]]:
    """Přehled MCP-compatible tool interface pro skladový asistent."""
    return {
        "query_stock": {
            "description": "Vrátí aktuální stav skladu pro jeden produkt nebo pro všechny produkty.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "Název produktu nebo null pro všechny produkty"}
                },
                "required": [],
            },
        },
        "update_stock": {
            "description": "Upraví množství produktu na skladě. Kladné = příjem, záporné = výdej/prodej.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "Přesný název produktu"},
                    "quantity_change": {"type": "integer", "description": "Změna množství"},
                    "reason": {"type": "string", "description": "Důvod úpravy"},
                },
                "required": ["product_name", "quantity_change"],
            },
        },
        "search_products": {
            "description": "Vyhledá produkty podle názvu nebo SKU.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Název, část názvu nebo SKU"}
                },
                "required": ["query"],
            },
        },
        "get_product_details": {
            "description": "Vrátí detail produktu včetně SKU, ceny a zásob.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "product_name": {"type": "string", "description": "Přesný název produktu"}
                },
                "required": ["product_name"],
            },
        },
    }
