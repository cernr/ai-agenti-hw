"""Ukazka tool callingu pro aktualni kurz libovolne podporovane meny."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_exchange_rate",
            "description": "Vrati aktualni kurz jedne meny vuci jine mene.",
            "parameters": {
                "type": "object",
                "properties": {
                    "base_currency": {
                        "type": "string",
                        "description": "Zakladni mena jako ISO 4217 kod, napr. EUR nebo USD.",
                    },
                    "target_currency": {
                        "type": "string",
                        "description": "Cilova mena jako ISO 4217 kod, napr. CZK nebo EUR.",
                    }
                },
                "required": ["base_currency", "target_currency"],
                "additionalProperties": False,
            },
        },
    }
]


def get_exchange_rate(base_currency: str, target_currency: str) -> dict[str, Any]:
    """Nacte kurz zakladni meny vuci cilove mene z Frankfurter API."""
    base = base_currency.upper()
    target = target_currency.upper()
    query = urllib.parse.urlencode({"base": base, "symbols": target})
    url = f"https://api.frankfurter.app/latest?{query}"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ai-agenti-hw/1.0"},
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        data = json.load(response)

    rate = data.get("rates", {}).get(target)
    if rate is None:
        raise ValueError(f"Kurz {base}/{target} nebyl nalezen.")

    return {
        "base_currency": base,
        "target_currency": target,
        "rate": rate,
        "date": data.get("date"),
        "source": "Frankfurter API",
    }


def run_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Dispatcher mezi nazvem toolu z LLM a lokalni implementaci."""
    if name == "get_exchange_rate":
        return get_exchange_rate(
            arguments["base_currency"],
            arguments["target_currency"],
        )
    raise ValueError(f"Neznamy nastroj: {name}")


def main() -> None:
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "Jsi uzitecny asistent. Kdyz uzivatel potrebuje aktualni kurz, "
                "vzdy pouzij dostupny nastroj a ve vysledku uved datum a zdroj. "
                "Nastroj podporuje napr. EUR, USD a CZK."
            ),
        },
        {
            "role": "user",
            "content": "Kolik dnes stoji 1 EUR v CZK? Odpovez cesky.",
        },
    ]

    first_response = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )
    assistant_message = first_response.choices[0].message
    messages.append(assistant_message.model_dump(exclude_none=True))

    if not assistant_message.tool_calls:
        print(assistant_message.content or "Model nevratil textovou odpoved.")
        return

    for tool_call in assistant_message.tool_calls:
        arguments = json.loads(tool_call.function.arguments)
        try:
            result = run_tool(tool_call.function.name, arguments)
        except (KeyError, ValueError, OSError, urllib.error.URLError) as error:
            result = {"error": str(error)}

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, ensure_ascii=False),
            }
        )

    final_response = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=messages,
    )
    print(final_response.choices[0].message.content)


if __name__ == "__main__":
    main()
