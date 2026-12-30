import yfinance as yf
from app.database import SessionLocal
from app.models.company import Company
from app.services.stock_cache import ALL_TICKERS

# Skip ETFs — they don't have financial filings
ETF_TICKERS = {"SPY", "QQQ", "DIA", "IWM", "VTI", "VOO"}

db = SessionLocal()
added = 0
updated = 0
skipped = 0

for ticker in ALL_TICKERS:
    if ticker in ETF_TICKERS:
        skipped += 1
        continue

    company = db.query(Company).filter(Company.ticker == ticker).first()
    # Companies saved without a real name are filled in below
    if company and company.name != ticker:
        skipped += 1
        continue

    try:
        info = yf.Ticker(ticker).info or {}
    except Exception as e:
        print(f"Failed to fetch {ticker}: {e}")
        info = {}

    if company:
        updated += 1
    else:
        company = Company(ticker=ticker)
        db.add(company)
        added += 1

    company.name = info.get("longName") or info.get("shortName") or ticker
    company.sector = info.get("sector") or company.sector
    company.industry = info.get("industry") or company.industry
    db.commit()

db.close()
print(f"Added {added} new companies. Updated {updated}. Skipped {skipped}.")