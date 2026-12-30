<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="frontend/public/logo/finsavoir-logo-dark.png">
  <img src="frontend/public/logo/finsavoir-logo-light.png" alt="FinSavoir" width="320">
</picture>

### Know the business. Master the investment.

Free stock research built on SEC filings: financials, scores, charts, news, and peer comparison in one place.

[![Live site](https://img.shields.io/badge/Live_site-finsavoir.com-1d4ed8?style=for-the-badge)](https://finsavoir.com)

![Next.js](https://img.shields.io/badge/Next.js_16-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React_19-20232A?logo=react&logoColor=61DAFB)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS_4-0F172A?logo=tailwindcss&logoColor=38BDF8)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

</div>

[![FinSavoir homepage with live market indices and company search](docs/screenshots/home.png)](https://finsavoir.com)

## Features

- **Pro Score:** two 0–100 scores, Financial Quality and Business Risk, calculated from annual SEC data with [published rules](https://finsavoir.com/company/AAPL/pro-score/methodology).
- **Plain-language summaries:** a readable overview of a company's latest reported results, written from fixed templates.
- **Company pages:** financial statements, statistics, news, filings, and interactive TradingView charts for each ticker.
- **Peer comparison:** two companies side by side on fundamentals and price history.
- **SEC filings feed:** recent 10-K, 10-Q, 8-K, and Form 4 filings, searchable and linked to the original documents.
- **Market overview:** indices, top gainers and losers, sectors, and trending news and videos.
- **FinSavoir AI:** a chat assistant that looks up live stock data to answer research questions.
- **Accounts and watchlist:** sign-up with email verification, plus a watchlist that works without an account.

## Screenshots

**Pro Score**

![Pro Score page for Apple showing Financial Quality and Business Risk scores](docs/screenshots/pro-score.png)

<details>
<summary>SEC filings feed and market movers</summary>

![Searchable feed of recent SEC filings](docs/screenshots/filings.png)
![Top gaining and losing US stocks](docs/screenshots/markets.png)

</details>

## How it works

```mermaid
flowchart LR
    U[Browser] --> F[Next.js frontend]
    F --> A[FastAPI backend]
    A --> D[(PostgreSQL)]
    A --> C[Background caches]
    C --> S[SEC EDGAR]
    C --> Y[Yahoo Finance]
    C --> M[Financial Modeling Prep]
    C --> N[Google News]
    A --> G[Groq LLM]
```

Background jobs keep the data current, so most pages don't wait on an outside API:

| Data | Source | Refresh |
|---|---|---:|
| SEC filings feed | SEC EDGAR | 5 min |
| News | Google News | 10 min |
| Stock prices | Yahoo Finance | 15 min |
| Top gainers and losers | Financial Modeling Prep | 15 min |
| Annual financials | SEC EDGAR XBRL | 24 h |

**Pro Score** maps each measure, such as operating margin or interest coverage, onto a 0–100 scale and takes a weighted average. It needs at least three fiscal years of data.

## Run it locally

Requires Python 3.11, Node.js 20.9 or later, and Docker for the database.

**1. Clone the repository and start PostgreSQL**

```bash
git clone https://github.com/akshatve/FinSavoir.git
cd FinSavoir
docker run --name finsavoir-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=finsavoir -p 5432:5432 -d postgres:15-alpine
```

**2. Create `backend/.env`**

```ini
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/finsavoir
SECRET_KEY=change-me-to-a-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# SMTP, used for verification and password-reset emails
MAIL_USERNAME=you@example.com
MAIL_PASSWORD=your-smtp-password
MAIL_FROM=you@example.com
MAIL_PORT=587
MAIL_SERVER=smtp.example.com
ADMIN_EMAIL=you@example.com

# API keys
FMP_API_KEY=your-key
GROQ_API_KEY=your-key
YOUTUBE_API_KEY=your-key
```

All of these except `ADMIN_EMAIL` must be set for the backend to start. A placeholder API key is enough to boot, but the feature that uses it won't work.

**3. Start the backend**

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The tables are created on first start. API docs are at <http://127.0.0.1:8000/docs>. To fill an empty database with companies, run `python seed_companies.py` from `backend/`, then restart the backend so it fetches their SEC financials.

**4. Start the frontend** in a second terminal

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>. To use a different backend, set `NEXT_PUBLIC_API_URL` in `frontend/.env.local`.

## Project structure

```
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app and background jobs
│   │   ├── routers/             # auth, companies, Pro Score, chat, contact, newsletter
│   │   ├── services/            # market data, SEC filings, caches, summaries
│   │   │   └── pro_score/       # scoring rules and calculator
│   │   ├── models/              # database tables
│   │   ├── schemas/             # request and response models
│   │   └── core/                # security, email, dependencies
│   ├── alembic/                 # database migrations
│   └── seed_companies.py        # loads the starting company list
├── frontend/
│   ├── app/                     # pages, including company/[ticker]
│   │   └── components/          # shared interface components
│   ├── lib/                     # API client and shared state
│   └── public/                  # logos and images
└── docs/screenshots/            # images used in this README
```

## Limitations

- Coverage is limited to US-listed companies, and prices can be delayed.
- Banks, REITs, and other financial companies often lack a Pro Score because their filings use different XBRL tags.
- Scores and summaries describe past results. They are not forecasts.

**FinSavoir is for research and education only and is not investment advice.**

## Author

Built by Akshat Verma.
