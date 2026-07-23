# LLM tool calling

Ukazka volani LLM, ktere pouzije lokalni nastroj pro nacteni aktualniho kurzu meny a vysledek posle zpet modelu. Nastroj umi napr. prevod EUR/CZK i USD/CZK.

## Spusteni ve Windows PowerShellu

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
\.\.venv\Scripts\python.exe -m pip install -r requirements.txt
\.\.venv\Scripts\python.exe .\llm_tool_call.py
```

Pouzijte interpreter z `.venv`. Samotny prikaz `python` muze ve Windows ukazovat na jiny systemovy Python, ve kterem balicek `openai` neni nainstalovany.

Před spuštěním otevřete soubor `.env` a nahraďte hodnotu `zde_vlozte_svuj_api_klic` skutečným API klíčem. Skript ho načte automaticky, takže ho není potřeba vkládat do příkazové řádky.

Volitelne lze zmenit model:

```powershell
$env:OPENAI_MODEL = "gpt-4o-mini"
```

Skript pouziva Frankfurter API pro kurzovni data. Soubor `.env` je uveden v `.gitignore`, aby se API klic omylem neodeslal do repozitare.
