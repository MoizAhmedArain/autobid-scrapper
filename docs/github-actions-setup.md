# GitHub Actions Automation Setup Guide

## 1. Workflow Overview
The daily automation workflow is defined in `.github/workflows/daily-scraper.yml`.

- **Scheduled Trigger:** Runs once daily at `02:00 UTC` (`07:00 PKT`) via `cron: "0 2 * * *"`.
  > **Note:** GitHub Actions scheduled workflows may start later than the requested UTC time during periods of high platform load.
- **Manual Trigger:** Supports `workflow_dispatch` so you can run it on demand from the GitHub **Actions** tab.
- **Concurrency:** Uses `concurrency` with `cancel-in-progress: false` to prevent overlapping runs.

## 2. Configure GitHub Repository Secrets
In your GitHub repository:
1. Go to **Settings** -> **Secrets and variables** -> **Actions**.
2. Click **New repository secret** and add:
   - `MONGODB_URI`: Your full MongoDB Atlas SRV connection string (`mongodb+srv://...`).
   - `MONGODB_DATABASE`: `pakistan_car_prices` (or your chosen database name).
3. Never commit `.env` or paste credentials into workflow files or logs.

## 3. Manual Execution
1. Open the **Actions** tab in your GitHub repository.
2. Select **Daily New Car Prices Scraper**.
3. Click **Run workflow** -> **Run workflow**.
4. Wait for the job to complete and verify the **Run scraper and sync to MongoDB Atlas** step exits with status `0`.

## 4. Troubleshooting Failed Runs
- **`DatabaseConnectionError` / `ServerSelectionTimeoutError`:**
  - Verify `MONGODB_URI` is valid and URL-encoded if the password contains special characters.
  - Verify MongoDB Atlas **Network Access** allows connections from GitHub Actions runners (see `docs/database-setup.md`).
- **`TableNotFoundError` or `SchemaMismatchError`:**
  - The source website (`https://www.pricedata.pk/automotive/car-prices-in-pakistan`) may have changed its HTML structure or table headers. Existing valid records in MongoDB are preserved automatically.
- **`FetchError`:**
  - Temporary network or HTTP error from the source website; retry manually via `workflow_dispatch`.
