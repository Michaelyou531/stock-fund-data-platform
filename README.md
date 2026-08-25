# Stock & Fund Data Acquisition Platform

A FastAPI-based financial data platform with multi-source market data acquisition, normalized storage, near-real-time snapshots, and local LLM-assisted querying.

## Project Overview

This repository is an undergraduate final-year project focused on financial data acquisition and access. It collects stock and fund data, normalizes source-specific fields, persists structured records in SQLite, and exposes the data through FastAPI REST endpoints and a React interface.

The project also supports natural-language exploration through a local Ollama model. The model produces a structured query intent that is validated and converted into SQLAlchemy filters; it does not generate or execute SQL directly. This is a data retrieval project, not a trading system, price-prediction service, or source of investment advice.

## Key Features

### Multi-source Market Data Acquisition

- Tushare is the primary source for stock basic information and historical daily data.
- AkShare provides an alternative and fallback source for supported stock queries.
- Dispatcher results identify the selected source and whether fallback was used.

### Unified Data Normalization

Source-specific responses are converted into a shared application schema:

- `vol`: hands (lots of 100 shares)
- `amount`: thousand RMB

AkShare daily amount values are converted from RMB to thousand RMB so they match the schema used by existing Tushare-backed historical records.

### Historical Market Data

- Stock basic information
- Daily OHLC prices
- Volume, amount, price change, and percentage change
- SQLite save and query paths with application-level update behavior

### Fund Data

- Fund basic information acquisition and persistence
- Fund NAV acquisition, normalization, persistence, and date-filtered retrieval

### Near-real-time Snapshot Collection

The repository includes an independent polling script for periodic market snapshot collection. It runs separately from FastAPI and stores snapshots in SQLite. It is a near-real-time polling process, not a streaming or high-frequency trading feed.

### REST API

FastAPI exposes stock, fund, snapshot, local database, batch collection, and AI-assisted query endpoints. Interactive Swagger documentation is available at `/docs` while the backend is running.

### Local LLM-assisted Query

The implemented query path is:

```text
Natural language
  -> Ollama
  -> structured query intent
  -> backend validation
  -> SQLAlchemy ORM filters
  -> SQLite
  -> structured result
```

For latest-market scans, text output is generated deterministically by the backend. Stock-specific historical summaries may make a second Ollama call.

`deepseek-r1:7b` is the model used in the verified local demo, but the model can be replaced through `LLM_MODEL`. For example, the question `告诉我最近上涨的股票有哪些` is interpreted as a scan of stocks with `pct_chg > 0` on the latest trading date available in the local database, ordered by percentage change and limited to a small result set.

## Architecture

```mermaid
flowchart TB
    UI[React Frontend] --> API[FastAPI Routers]

    API -->|stock historical data| SS[Stock Service]
    SS --> DISP[Source Dispatcher]
    DISP --> TS[Tushare - primary]
    DISP --> AK[AkShare - fallback]
    TS --> NORM[Shared Stock Normalizers]
    AK --> NORM

    API -->|realtime query / snapshot| RT[Realtime Service Path]
    RT --> TR[Tushare realtime_quote<br/>Sina or Eastmoney feed]
    TR --> NORM

    API -->|fund data| FS[Fund Service]
    FS --> TF[Tushare Fund APIs]
    TF --> FNORM[Fund Normalization]

    API -->|natural-language query| LLM[Ollama]
    LLM --> INTENT[Validated Structured Intent]

    NORM --> RESULT[Normalized Result]
    FNORM --> RESULT
    RESULT --> RESP[API Response]
    RESULT -. explicit save endpoints or scripts .-> ORM[SQLAlchemy]
    INTENT --> ORM
    ORM <--> DB[(SQLite)]
    ORM --> RESP
```

Stock historical queries use the dispatcher. Realtime and fund acquisition use their own service paths, while AI queries operate on data already stored in SQLite.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.11, FastAPI, Uvicorn |
| ORM | SQLAlchemy |
| Database | SQLite |
| Data processing | pandas |
| Market data | Tushare, AkShare |
| Local LLM | Ollama, DeepSeek-R1 |
| LLM HTTP client | httpx |
| Frontend | React, Vite |

## Repository Structure

```text
stock_system/
├── app/
│   ├── collectors/     # Tushare/AkShare collectors, dispatcher, normalizers, placeholders
│   ├── llm/            # Ollama client and structured-query prompt
│   ├── models/         # SQLAlchemy ORM models
│   ├── routers/        # Stock, fund, and task API routes
│   ├── services/       # Acquisition, persistence, and query logic
│   ├── utils/          # Stock-code and supporting utilities
│   ├── config.py       # Environment-backed settings
│   ├── database.py     # SQLAlchemy engine and session setup
│   └── main.py         # FastAPI application
├── frontend/           # React and Vite frontend
├── scripts/            # Database initialization and standalone collection scripts
├── static/             # FastAPI static mount point
├── templates/          # Reserved server-side template directory
├── tests/              # Lightweight normalization and AI-query tests
├── .env.example        # Safe configuration template
├── .python-version     # Recommended Python patch version
├── requirements.txt    # Direct Python runtime dependencies
└── run.py              # Backend development entry point
```

Generated databases, virtual environments, Node dependencies, caches, logs, and frontend build output are intentionally excluded from version control.

## Prerequisites

- Python 3.11.7 recommended
- Node.js `20.19.x`, `22.13+`, or `24+` for the current Vite and ESLint toolchain
- A Tushare account and API token for Tushare-backed endpoints
- Ollama and a local model for natural-language queries

## Setup

### Clone

Replace the placeholder URL after creating the public repository:

```bash
git clone https://github.com/<your-username>/stock-fund-data-platform.git
cd stock-fund-data-platform
```

### Python Environment

```bash
python -m venv .venv
```

Windows Command Prompt:

```bat
.venv\Scripts\activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install the direct backend dependencies:

```bash
pip install -r requirements.txt
```

Do not commit the virtual environment; `.venv/` and `venv/` are ignored.

### Environment Variables

Copy the safe template before running the application:

Linux/macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Default SQLite and verified Ollama demo configuration:

```env
DB_TYPE=sqlite
SQLITE_PATH=./stock_system.db
TUSHARE_TOKEN=your_tushare_token_here
LLM_MODEL=deepseek-r1:7b
OLLAMA_URL=http://localhost:11434/api/generate
HOT_DATA_KEEP_DAYS=3
```

Keep `.env` local. The Ollama model is configurable; `deepseek-r1:7b` is the model used for the verified demo, not the only supported model.

### Database Initialization

Create the SQLite tables before the first run:

```bash
python -m scripts.init_db
```

The database path comes from `SQLITE_PATH`. The generated database is a local runtime artifact and is ignored by Git.

### Running the Backend

```bash
python run.py
```

- API base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`

### Running the Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite. The current frontend sends API requests to `http://127.0.0.1:8000`, so the backend must be running at that address.

### Ollama Setup

Install [Ollama](https://ollama.com/), prepare the verified model, and ensure the Ollama service is running:

```bash
ollama pull deepseek-r1:7b
```

Another compatible local model can be selected by changing `LLM_MODEL` in `.env`.

### Optional Realtime Snapshot Process

Run the standalone collector in a separate terminal:

```bash
python -m scripts.fetch_realtime_snapshot
```

The current script monitors `000001.SZ` and `600000.SH`. It waits five seconds after each collection cycle, so actual request cadence also depends on network and upstream response time. The process is not started automatically with FastAPI.

## Representative API Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/stock/basic/{symbol}` | Fetch normalized stock basic information |
| GET | `/stock/daily/{symbol}?start_date=YYYYMMDD&end_date=YYYYMMDD` | Fetch normalized daily stock data |
| GET | `/stock/realtime?ts_codes=000001.SZ&src=sina` | Query near-real-time quote data |
| GET | `/stock/daily/db/{symbol}` | Read stored daily data from SQLite |
| GET | `/fund/nav/{fund_code}?start_date=YYYYMMDD&end_date=YYYYMMDD` | Fetch normalized fund NAV data |
| POST | `/stock/ai/search` | Convert a natural-language question into a validated local query |

The complete API contract and request schemas are available through Swagger UI.

## Natural-language Query Example

Request:

```http
POST /stock/ai/search
Content-Type: application/json
```

```json
{
  "question": "告诉我最近上涨的股票有哪些",
  "output_format": "json"
}
```

The system:

1. asks Ollama for a structured `stock_daily_filter` intent;
2. validates the intent and comparison operator;
3. resolves the maximum `trade_date` stored in SQLite;
4. applies `pct_chg > 0`;
5. attaches available stock names and sorts by percentage change;
6. returns at most 20 records.

Illustrative response shape:

```json
{
  "intent": "stock_daily_filter",
  "effective_trade_date": "YYYYMMDD",
  "total_count": 0,
  "count": 0,
  "data": []
}
```

Actual dates and records depend entirely on the contents and freshness of the local database. This endpoint does not claim to provide a live full-market ranking.

## Tests

Run the lightweight test suite without external financial or Ollama calls:

```bash
python -m unittest discover -s tests
```

The current 13 tests cover:

- cross-source amount and volume normalization;
- strict percentage comparisons;
- latest-market-date filtering;
- result ordering, deduplication, names, and the 20-record limit;
- deterministic non-empty text output;
- model-flag correction and non-market-query protection;
- backward compatibility for stock-specific historical queries.

## Verified Functionality

| Capability | Status |
| --- | --- |
| FastAPI backend and OpenAPI | Verified |
| Tushare stock data | Verified with live requests |
| AkShare normalization | Verified; upstream availability may vary |
| SQLite persistence | Verified |
| Near-real-time query and snapshot persistence | Verified |
| Fund basic information and NAV | Verified |
| Natural-language query with `deepseek-r1:7b` | Verified |
| React production build | Verified |

## Known Limitations

- SQLite is used for the portfolio/prototype version.
- AkShare availability depends on its upstream Eastmoney endpoints.
- Market-wide “latest” queries use the latest trading date available in the local database, which may be older or incomplete relative to the market.
- Periodic near-real-time snapshots require a separate polling process.
- Wind, iFinD, and Choice files are reserved adapter placeholders, not working production integrations.
- The current natural-language semantics target a small set of supported Chinese stock-data questions, not unrestricted financial analysis.
- This project retrieves financial data and does not provide investment advice.
