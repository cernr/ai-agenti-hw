# Warehouse Assistant Agent

Tento projekt je implementací LLM agenta pro práci se skladovými daty. Agent pracuje podle vzoru ReAct a používá nástroje pro dotazování a úpravu skladových zásob.

## Co projekt obsahuje
- Python agent založený na OpenAI Agent SDK
- nástroje pro `query_stock`, `update_stock`, `search_products` a `get_product_details`
- SQLite databáze se vzorovými skladovými daty
- offline demo režim bez API klíče
- MCP-friendly design (tool layer je oddělen od LLM agenta a lze rozšířit o MCP server)

## Struktura projektu
```text
Ukol 3/
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── db.py
│   └── tools.py
├── .env.example
├── README.md
├── main.py
├── requirements.txt
├── warehouse.db
└── analyza_agentu.md
```

## Instalace
```bash
cd "C:\Users\radim\git\aiag-rdcz-4\0_HOMEWORKS\Ukol 3"
python -m pip install -r requirements.txt
```

## Nastavení API klíče
Vytvořte soubor `.env` podle `.env.example`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

## Spuštění lokálně
```bash
python main.py
```

## Testování v Docker Desktop

### 1) Vytvoř `.env`
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Pokud nechceš používat OpenAI API, nech `OPENAI_API_KEY` prázdné. Aplikace pak přejde do offline demo režimu.

### 2) Sestavení image
```powershell
cd "C:\Users\radim\git\aiag-rdcz-4\0_HOMEWORKS\Ukol 3"
docker build -t warehouse-agent .
```

### 3) Spuštění kontejneru
```powershell
$project = (Get-Location).Path
docker run --rm -it --env-file "$project\.env" -v "$project:/app" warehouse-agent
```

### 4) Alternativně přes Docker Compose
```powershell
cd "C:\Users\radim\git\aiag-rdcz-4\0_HOMEWORKS\Ukol 3"
docker compose up --build
```

Po spuštění se otevře interaktivní konzole. Zadej například:
- Kolik je na skladě produktu Laptop Pro 14?
- Přidej 10 ks produktu USB-C kabel.
- Vyhledej produkty s klávesnicí.
- exit

### 5) Ukončení
```powershell
docker compose down
```

## Příklady dotazů
- Kolik je na skladě produktu Laptop Pro 14?
- Přidej 10 ks produktu USB-C kabel.
- Vyhledej produkty s klávesnicí.
- Kde je produkt Monitor 27?

## Poznámka o MCP
Projekt používá clean tool-layer architekturu, která je kompatibilní s MCP přístupem. V reálném deploymentu lze stejné funkce exportovat do MCP serveru a agent pak pracuje se standardizovaným interface nástrojů místo framework-specific volání.

## GitHub
V tomto prostředí nebyl vytvořen externí GitHub repozitář, ale projekt je připraven k publikaci na GitHub.
