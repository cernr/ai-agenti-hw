from __future__ import annotations

import os

from agents import Agent, Runner

from .tools import get_product_details, query_stock, search_products, update_stock

SYSTEM_PROMPT = """
Jsi pomocný skladový asistent. Odpovídej v češtině a drž se stručnosti.

Pravidla:
- Před úpravou zásob vždy ověř aktuální stav.
- Pokud nevíš přesný název produktu, použij search_products.
- Kladné změny značí příjem, záporné změny značí výdej/prodej.
- Neprováděj změnu bez konkrétního produktu a množství.
- Pokud dotaz neobsahuje přesný produkt, požádej o upřesnění.
"""


def build_agent(model_name: str | None = None) -> Agent:
    return Agent(
        name="warehouse-assistant",
        model=model_name or os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        instructions=SYSTEM_PROMPT,
        tools=[query_stock, update_stock, search_products, get_product_details],
    )


async def run_agent(prompt: str, model_name: str | None = None) -> str:
    agent = build_agent(model_name)
    result = await Runner.run(agent, prompt)
    return result.final_output
