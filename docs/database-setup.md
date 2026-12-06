# MongoDB Atlas Setup Guide

## 1. Create a MongoDB Atlas Cluster
1. Sign in to [MongoDB Atlas](https://cloud.mongodb.com/).
2. Create a free M0 (or paid) cluster in your preferred region.
3. Choose a database name (default used by this project: `pakistan_car_prices`).

## 2. Create a Least-Privilege Database User
1. Go to **Database Access** -> **Add New Database User**.
2. Choose **Password** authentication and generate a strong password.
3. Under **Database User Privileges**, grant **Built-in Role: `readWrite`** scoped specifically to the `pakistan_car_prices` database (avoid `atlasAdmin` or cluster-wide roles).

## 3. Configure Network Access
- **Local Development:** Add your current IP address under **Network Access** -> **Add IP Address**.
- **GitHub Actions Runners:** GitHub-hosted `ubuntu-latest` runners do not use a single fixed IP address.
  - **Production recommendation:** Use a self-hosted runner with a static egress IP or an egress proxy/NAT gateway, and allowlist only that IP in Atlas.
  - **Initial development / free-tier option:** If you temporarily allow `0.0.0.0/0` so GitHub-hosted runners can connect, you **must** use a dedicated least-privilege `readWrite` user scoped only to `pakistan_car_prices` and rotate the password regularly.

## 4. Obtain the Connection String
1. Click **Connect** on your cluster -> **Drivers** -> **Python**.
2. Copy the SRV connection string:
   ```text
   mongodb+srv://<username>:<password>@<cluster-host>/?retryWrites=true&w=majority
   ```
3. For local development, configure `.env` (never commit `.env`):
   ```env
   MONGO_USER=<username>
   MONGO_PASS=<password>
   MONGO_HOST=<cluster-host>
   ```
   Or set `MONGODB_URI` and `MONGODB_DATABASE` directly (see `.env.example`).

## 5. Collections & Indexes
The pipeline automatically creates and maintains three collections:
- `cars` (unique index on `car_id`, plus indexes on `brand`, `segment`, `price_pkr`)
- `price_history` (records inserted **only** when an existing car's `price_pkr` changes)
- `scrape_runs` (tracks `status`, timestamps, and scrape/DB stats)

## 6. Inspecting Database Records
In MongoDB Atlas -> **Browse Collections** -> `pakistan_car_prices`:
- Verify `cars` contains 15 documents matching `output/new_car_prices_2026.json`.
- Verify `price_history` only records actual price changes.
- Verify `scrape_runs` logs `"status": "success"` for each completed run.
