# Sklad Asistent (N8N + PostgreSQL)

Agent pro N8N, který pracuje s PostgreSQL databází produktů/skladu, používá dva nástroje (SQL query + SQL update) a odpovídá přes LLM (OpenAI gpt-4o-mini) v AI Agent node.


## Soubory

| Soubor | Popis |
|---|---|
| `1_hlavni_agent.json` | Hlavní workflow – Chat Trigger → AI Agent (OpenAI model + Memory + 2 Tools) |
| `2_tool_query_stock.json` | Sub-workflow nástroj `Query_Stock` – SELECT dotaz do PostgreSQL (hledání produktu / výpis stavu skladu) |
| `3_tool_update_stock.json` | Sub-workflow nástroj `Update_Stock` – UPDATE dotaz do PostgreSQL (naskladnění/vyskladnění) |
| `products_seed.sql` | SQL skript pro vytvoření tabulky `products` a testovací data |
| `docker-compose.postgres.yml` | Jednoduchý Docker setup pro n8n + PostgreSQL |

## Rychlé spuštění lokálně

1. Vytvoř `docker-compose.postgres.yml` se službou `n8n` a `postgres`.
2. Spusť:
   ```bash
   docker compose -f docker-compose.postgres.yml up -d
   ```
3. Otevři n8n na `http://localhost:5678`.
4. Vytvoř PostgreSQL credential v n8n:
   - Host: `localhost`
   - Database: `n8n_sklad`
   - User: `postgres`
   - Password: `postgres`
   - Port: `5432`
5. Vytvoř tabulku a testovací data pomocí `products_seed.sql`:
   ```bash
   docker exec -it <postgres_container_id> psql -U postgres -d n8n_sklad -f /docker-entrypoint-initdb.d/products_seed.sql
   ```
   nebo spusť SQL přes pgAdmin / psql přímo v containeru.
6. Importuj workflowy do n8n:
   - `2_tool_query_stock.json`
   - `3_tool_update_stock.json`
   - `1_hlavni_agent.json`
7. V obou tool workflows nastav u Postgres node vlastní credential.
8. V hlavním workflow nastav OpenAI credential.
9. Propoj workflow ID toolů v `Query_Stock` a `Update_Stock`.
10. Aktivuj workflow a otestuj dotazy:
   - „Kolik máme skladem monitorů Dell?“
   - „Naskladni 10 kusů USB-C hubu.“
   - „Prodali jsme 2 klávesnice Keychron, uprav sklad.“

## Souhrn

- **Databáze:** PostgreSQL tabulka `products` (`name`, `price`, `quantity`).
- **Nástroje:** `Query_Stock` (čtení) a `Update_Stock` (zápis) jako tool-workflow nástroje volané AI Agentem.
- **LLM:** OpenAI (gpt-4o-mini) přes `@n8n/n8n-nodes-langchain.lmChatOpenAi` napojený na AI Agent node, který rozhoduje, kdy který nástroj použít, a odpovídá uživateli v přirozeném jazyce.
- **Paměť:** Window Buffer Memory udržuje kontext konverzace (např. návaznost „a uprav ho o -3 kusy“ po předchozím dotazu).
