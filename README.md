# Pakistan New Car Prices Data System

Automated web scraping and REST API system for tracking **New Car Prices in Pakistan 2026** from [PriceData.pk](https://www.pricedata.pk/automotive/car-prices-in-pakistan).

## Phase 1: Source Inspection & Scraper

### Source Inspection Findings
- **Target Section:** `New Car Prices in Pakistan 2026` (`<h2 id="new-cars">` / `<caption class="sr-only">New Car Prices in Pakistan 2026</caption>`)
- **Rendering:** Static server-rendered HTML (no JavaScript rendering or pagination required).
- **Tables on Page:** 2 tables exist on the page (`New Car Prices in Pakistan 2026` and `Used Car Prices in Pakistan`). The scraper strictly isolates and extracts only the `New Car Prices in Pakistan 2026` table.
- **Columns:** `Brand`, `Model`, `Engine`, `Transmission`, `Price`, `Segment` (15 records).

### Project Structure (Phase 1)
```text
scraper/
  __init__.py
  config.py       # URL, section title, expected headers, HTTP retry/timeout settings
  exceptions.py   # Custom scraper exceptions
  fetcher.py      # HTTP client with timeout, retries, and empty-body checks
  parser.py       # BeautifulSoup parser targeting only New Car Prices 2026
  normalizer.py   # Whitespace cleanup, PKR integer parsing, deterministic car_id
  validator.py    # Required-field validation and duplicate removal
  exporter.py     # JSON payload builder and file writer
  pipeline.py     # Orchestration and CLI entry point
tests/
  conftest.py
  test_fetcher.py
  test_parser.py
  test_normalizer.py
  test_validator.py
  test_pipeline.py
```

### Setup & Usage
Install dependencies:
```bash
python -m pip install -r requirements.txt
```

Run the scraper:
```bash
python -m scraper.pipeline --output output/new_car_prices_2026.json
```

Run tests:
```bash
python -m pytest -v
```
