# Pakistan New Car Prices Data System

Automated web scraping and REST API system for tracking **New Car Prices in Pakistan 2026** from [PriceData.pk](https://www.pricedata.pk/automotive/car-prices-in-pakistan).

## Architecture (Phases 1 & 2)

```text
PriceData.pk -> Python Scraper -> Validation -> MongoDB Atlas (cars, price_history, scrape_runs)
                                                  ^
                                        GitHub Actions (Daily UTC)
```

### Project Structure
```text
.github/workflows/
  daily-scraper.yml   # Daily UTC cron + manual workflow_dispatch
db/
  config.py           # Environment-based MongoDB Atlas configuration
  connection.py       # MongoClient lifecycle & ping verification
  exceptions.py       # Database exception hierarchy
  repository.py       # Index creation, safe upserts, price_history, scrape_runs
  migrate_initial.py  # Initial Phase 1 JSON -> MongoDB import CLI
  sync_pipeline.py    # End-to-end scraper -> MongoDB sync CLI
docs/
  database-setup.md
  github-actions-setup.md
scraper/
  config.py, exceptions.py, fetcher.py, parser.py, normalizer.py, validator.py, exporter.py, pipeline.py
tests/
  test_fetcher.py, test_parser.py, test_normalizer.py, test_validator.py, test_pipeline.py
  test_db_connection.py, test_db_repository.py, test_sync_and_migration.py, test_github_workflow.py
```

## Setup & Usage

1. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Configure environment variables in `.env` (see `.env.example`).
3. Run Phase 1 scraper (JSON output):
   ```bash
   python -m scraper.pipeline --output output/new_car_prices_2026.json
   ```
4. Run initial JSON-to-MongoDB migration:
   ```bash
   python -m db.migrate_initial --input output/new_car_prices_2026.json
   ```
5. Run live scraper-to-MongoDB sync:
   ```bash
   python -m db.sync_pipeline
   ```
6. Run tests:
   ```bash
   python -m pytest -v
   ```

For detailed cloud setup instructions, see [docs/database-setup.md](docs/database-setup.md) and [docs/github-actions-setup.md](docs/github-actions-setup.md).
