# Data Pipeline — Monorepo (Flask + FastAPI + PostgreSQL)

This repository contains a full end-to-end data pipeline demonstrating data ingestion from a mock REST API into a PostgreSQL database, orchestrated by Docker Compose and utilizing the `dlt` library for seamless upsert operations.

## Architecture & Services

The application consists of three main services configured in a single `docker-compose.yml`:

| Service | Role | Port | Description |
|---------|------|------|-------------|
| **Mock Server** | Data Source | `5000` | A Flask REST API that serves raw customer records from a static `data/customers.json` file. It supports standard pagination (`page`, `limit`). |
| **Pipeline Service** | Ingestion Engine | `8000` | A FastAPI service that coordinates fetching data from the Mock Server, parsing dates, and using `dlt` to upsert records into PostgreSQL via SQLAlchemy. |
| **PostgreSQL** | Data Storage | `5432` | Stores the final persisted `customers` table. The port is exposed to the local host so you can connect via DB managers like DBeaver! |

## How to Run the Project

The easiest and most reliable way to run this pipeline is using **Docker Compose**, which guarantees the PostgreSQL database and both API servers spin up with the correct network mapping securely.

1. **Spin up the stack**:
   Open a terminal in the root of the project and run:
   ```bash
   docker compose up --build -d
   ```
   *(The `-d` flag runs it in the background. Note: the first boot might take a few seconds for Postgres to initially establish the table schemas).*

2. **Check container logs** (optional):
   ```bash
   docker compose logs -f
   ```

3. **Tear down** (when you are done, or to wipe the database so you can retry ingestion):
   ```bash
   docker compose down -v
   ```

## Interacting with the Pipeline (CURL Commands)

Once the application is running, open a new terminal and run these commands to trace the data lifecycle:

### Step 1: Trigger Data Ingestion
This command signals the FastAPI service to aggressively paginate through the Flask mock-server, fetch all data, structure it, and perform an **Upsert (Update or Insert)** into PostgreSQL. 

```bash
curl -X POST "http://localhost:8000/api/ingest"
```
**Expected Response:**
```json
{
  "status": "success",
  "records_processed": 21
}
```

### Step 2: Query Stored Data (From PostgreSQL)
Fetch the ingested records directly out of PostgreSQL using the FastAPI REST endpoints.

*Get paginated list (page 1, limit 2):*
```bash
curl "http://localhost:8000/api/customers?page=1&limit=2"
```

*Get a specific customer by ID:*
```bash
curl "http://localhost:8000/api/customers/CUS_001"
```

### Direct Access to Mock Server (Bypass Pipeline)
You can visually verify the source data coming from the primitive Flask server directly as well:

*Health Check:*
```bash
curl "http://localhost:5000/api/health"
```

*Paginated Source Data:*
```bash
curl "http://localhost:5000/api/customers?page=1&limit=3"
```

## Connecting via DBeaver / PGAdmin
You can view the raw persisted data in DBeaver using the local environment credentials configured:
* **Host:** `localhost`
* **Port:** `5432`
* **Database:** `customer_db`
* **Username:** `postgres`
* **Password:** `password`
