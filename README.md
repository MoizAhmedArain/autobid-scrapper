# Pakistan New Car Prices Data System

Automated web scraping, MongoDB Atlas storage, and FastAPI REST API for tracking **New Car Prices in Pakistan 2026** from [PriceData.pk](https://www.pricedata.pk/automotive/car-prices-in-pakistan).

## Architecture

```text
PriceData.pk -> Python Scraper -> Validation -> MongoDB Atlas (cars, price_history, scrape_runs)
                                                  ^                       |
                                        GitHub Actions (Daily UTC)        v
                                                                       FastAPI -> React/Vite Frontend
```

### Project Structure
```text
.github/workflows/
  daily-scraper.yml   # Daily UTC cron + manual workflow_dispatch
api/
  index.py            # Vercel ASGI entrypoint exporting backend.main:app
backend/
  config.py           # CORS and API settings
  dependencies.py     # MongoDB FastAPI lifecycle & DI
  main.py             # FastAPI app, CORS middleware, centralized error handlers
  routes.py           # /api/cars, /api/cars/{car_id}, /api/brands, /api/health
  schemas.py          # Pydantic response models
  service.py          # MongoDB query/filter/pagination logic
db/
  config.py, connection.py, exceptions.py, repository.py, migrate_initial.py, sync_pipeline.py
docs/
  api-documentation.md
  database-setup.md
  deployment.md
  github-actions-setup.md
scraper/
  config.py, exceptions.py, fetcher.py, parser.py, normalizer.py, validator.py, exporter.py, pipeline.py
tests/
  test_api.py, test_db_connection.py, test_db_repository.py, test_sync_and_migration.py, test_github_workflow.py, ...
vercel.json           # Vercel Python ASGI routing configuration
```

## Local Setup & Commands

1. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Configure environment variables in `.env` (see `.env.example`).
3. Start the FastAPI server:
   ```bash
   uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```
4. Run all tests:
   ```bash
   python -m pytest -v
   ```

For detailed documentation, see:
- [docs/api-documentation.md](docs/api-documentation.md)
- [docs/database-setup.md](docs/database-setup.md)
- [docs/deployment.md](docs/deployment.md)
- [docs/github-actions-setup.md](docs/github-actions-setup.md)
