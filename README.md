# Multi-Agent PostgreSQL Data Management (AutoGen + OpenAI)

A small, practical system to **chat with your database** — and also **act** on it (insert/update) and **code** for it (create/use stored procedures).
It uses **multiple specialized AI agents** coordinated by **AutoGen** to plan tasks, run safe SQL with **human approval**, and keep schema awareness.

<div align="center">
  <img src="misc/flowchart.svg" alt="Multi-Agent PostgreSQL Data Management System Architecture" width="900">
</div>

## What problems does it solve?

* **Multi-step DB work is messy** → A **planner + specialists** (Schema/CRM/Shipment) coordinate the steps for you.
* **“Guessy” SQL is risky** → Agents **read the real schema** first and **ask before writes/DDL**.
* **Cross-table integrity** → Uses stored procedures (e.g., `send_shipment`) and ordered operations.
* **You stay in control** → Human-in-the-loop approval for inserts/updates/deletes and procedure creation.

---

## Project Structure

```
.
├── agent_tools.py           # builds the LLM client (OpenAI) + agent factories
├── db_init.py               # creates tables + seed data + procedures from SQL_Queries.sql
├── multi_agent_chats.py     # team definitions (RoundRobin, Selector/Planner, MagenticOne)
├── pg_utils.py              # Postgres pool + safe wrappers for SELECT/DDL/procedures
├── SQL_Queries.sql          # schema + seed + example procedures
├── test_with_roundrobin.py  # demo runner
├── test_with_planner.py     # demo runner
├── test_with_magentic.py    # demo runner
├── multiAgent_demo.ipynb    # notebook demo
├── TeamComparison.ipynb     # notebook comparing the teams
├── misc/Drawing 3.png       # architecture diagram
└── requirements.txt
```
---

## Quick Start

### 0) Prerequisites

* Python **3.11.9** (recommended)
* Docker + Docker Compose
* OpenAI API key

### 1) Create `.env`

Copy this and adjust if needed (these names match your code and compose):

```bash
# --- OpenAI ---
OPENAI_API_KEY=sk-...
# optional (defaults to gpt-4o-mini in code if unset)
OPENAI_MODEL=gpt-4o-mini

# --- Common PostgreSQL Password ---
POSTGRES_PASSWORD=mysecretpassword

# --- PostgreSQL Settings (your project style) ---
POSTGRES_DTXS_DB=dtx_ai_workshop_db
POSTGRES_DTXS_USER=dtx_ai_workshop
POSTGRES_DTXS_PASSWORD=${POSTGRES_PASSWORD}
POSTGRES_DTXS_HOST=localhost
# Use 5434 here to avoid conflicts if 5432 is already used
POSTGRES_DTXS_PORT=5434

# --- Optional pgAdmin (GUI) ---
PGADMIN_DEFAULT_EMAIL=admin@example.com
PGADMIN_DEFAULT_PASSWORD=admin123
```

> Tip: load these into your shell when you test:
>
> ```bash
> set -a; source .env; set +a
> ```

### 2) Start Postgres with Docker

Your compose already defines a Postgres service (e.g., container name `pg-dtxs-lab`). Bring it up:

```bash
docker compose up -d
docker ps
# Look for pg-dtxs-lab → PORTS shows 0.0.0.0:5434->5432/tcp (healthy)
```

If you see “port is already allocated” on **5432**, keep using **5434** (as above) or change the mapping in your compose.

### 3) Python env + deps

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4) Initialize the database (tables + seed + procedures)

```bash
# ensure .env is loaded in this shell
set -a; source .env; set +a

# run the bootstrap script
python db_init.py
```

You should see `Successfully set up the tables...`.

---

## Run the Demos

All scripts are interactive; type `bye` to end a session.

### A) Round-Robin group chat

Agents take turns addressing your request.

```bash
python test_with_roundrobin.py
# When prompted:
How many shipments are there with status of In Transit?  # case-insensitive is safest
# Then:
can you give me a list of all customer names?
bye
```

### B) Planner (SelectorGroupChat)

A planner decides which specialist should act next.

```bash
python test_with_planner.py
# Try:
Is there any shipment record for customer named Cathy lee? Make text filters case-insensitive.
# A write with approval:
Add a new customer with name John Doe, email john@example.com, phone +14165551234, address 10 elm st, chicago.
# A procedure (DDL) with approval:
Create a stored procedure that deletes all shipment records for a given shipment id (delete tracking → items → shipment). Ask before executing.
bye
```

### C) MagenticOne team

An advanced orchestrator for more complex goals.

```bash
python test_with_magentic.py
# Example:
How many shipments are there with status of In Transit? Use case-insensitive comparison.
# If you’ve added customer “Jim” (customer_id 4), try:
Create a new shipment of two laptops to customer 'Jim' (customer_id 4),
from Chicago (origin_id 3) to New York (destination_id 1),
tracking at location_id 3, date today. Ask for approval before executing.
bye
```

---

## Verify in the Database

### psql from your host

```bash
PGPASSWORD="$POSTGRES_DTXS_PASSWORD" psql \
  -h "$POSTGRES_DTXS_HOST" -p "$POSTGRES_DTXS_PORT" \
  -U "$POSTGRES_DTXS_USER" -d "$POSTGRES_DTXS_DB"
```

Inside `psql`:

```sql
\conninfo
\dt
SELECT COUNT(*) FROM shipments WHERE status ILIKE 'in transit';
SELECT shipment_id, customer_id, origin_id, destination_id, status
FROM shipments ORDER BY shipment_id DESC LIMIT 5;
```

### or pgAdmin (GUI)

* Open [http://localhost:18081](http://localhost:18081) and log in (from `.env`).
* Add server:

  * **Name**: pg-dtxs-lab
  * **Host**: `pg-dtxs-lab` (container name)
  * **Port**: `5432` (container’s internal port)
  * **User/Pass**: from `.env`
* Browse → `dtx_ai_workshop_db` → Query Tool.

---

## Acknowledgements

This project is inspired by and derived from the excellent sample: https://github.com/Azure-Samples/MultiAgent_Azure_PostgreSQL_AutoGen0.4. Our adaptation focuses on:
- Local run via OpenAI API (Azure optional)
- Simple .env using POSTGRES_DTXS_*
- Optional docker-compose for Postgres
- Minimal code tweaks; same agents & structure


**That’s it!**
Ask things like *“List all customer names”*, *“Create a shipment for customer X”*, or *“Create & call a procedure that safely deletes a shipment by id”*.
The agents will plan, ask for your approval when needed, and execute—so you can **chat, act, and code on your data**.
