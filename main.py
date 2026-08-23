from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

from app.agent import run_agent
from app.db import init_db
from app.tools import offline_demo_response


async def main() -> None:
    load_dotenv()
    init_db()

    print("Skladový asistent je připraven.")
    print("Napište 'exit' pro ukončení.")

    if not os.getenv("OPENAI_API_KEY"):
        print("OPENAI_API_KEY není nastaven. Používám offline demo režim.")
        while True:
            try:
                user_input = input("\nDotaz: ").strip()
            except EOFError:
                print("\nKonec vstupu. Ukončuji demo režim.")
                break
            if user_input.lower() in {"exit", "quit", "konec"}:
                print("Děkuji za použití. Nashledanou.")
                break
            print(offline_demo_response(user_input))
        return

    while True:
        try:
            user_input = input("\nDotaz: ").strip()
        except EOFError:
            print("\nKonec vstupu. Ukončuji program.")
            break
        if user_input.lower() in {"exit", "quit", "konec"}:
            print("Děkuji za použití. Nashledanou.")
            break

        print("\nAsistent přemýšlí...")
        reply = await run_agent(user_input)
        print(reply)


if __name__ == "__main__":
    asyncio.run(main())
