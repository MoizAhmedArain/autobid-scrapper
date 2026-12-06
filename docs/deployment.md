# Deployment Guide

## 1. Hosting Evaluation: Vercel vs. Dedicated Python Hosting
- **Vercel (`vercel.json` + `api/index.py`):**
  - **Compatibility:** Vercel's `@vercel/python` runtime runs `api/index.py` (which exports `app` from `backend.main`) and routes `/(.*)` to it via `vercel.json`. All backend modules live in `backend/` so Vercel does not treat helper modules as separate serverless functions.
  - **Considerations:** Vercel runs FastAPI as serverless functions (cold starts on idle, and MongoDB Atlas SRV connections must be opened per cold instance).
- **Alternative (Render / Railway / Fly.io):**
  - Recommended if you want a persistent Uvicorn process with warm MongoDB connection pooling and zero cold-start latency:
    ```bash
    uvicorn backend.main:app --host 0.0.0.0 --port $PORT
    ```

## 2. Required Backend Environment Variables
Configure these in your hosting dashboard (never commit them):
- `MONGODB_URI`: `mongodb+srv://<username>:<password>@<cluster-host>/?retryWrites=true&w=majority`
- `MONGODB_DATABASE`: `pakistan_car_prices`
- `CORS_ORIGINS`: Exact production frontend origin (e.g. `https://your-frontend.vercel.app`)

## 3. Deploying Backend to Vercel
1. Import the repository into Vercel.
2. Ensure `vercel.json` and `requirements.txt` are at the repository root.
3. Add `MONGODB_URI`, `MONGODB_DATABASE`, and `CORS_ORIGINS` in **Project Settings -> Environment Variables**.
4. Deploy and verify `GET https://<your-backend-domain>/api/health` returns `200 OK` with `"database": "connected"`.

## 4. Frontend Environment Configuration
In your React/Vite frontend project (`.env` or hosting environment variables):
```env
VITE_API_BASE_URL=https://<your-backend-domain>
```
Never put `MONGODB_URI` or any database credentials in `VITE_*` variables.

## 5. Troubleshooting
- **CORS errors in browser:** Verify `CORS_ORIGINS` on the backend matches the exact frontend URL (scheme + host + port, no trailing slash).
- **`503 database_error` or `disconnected`:** Check `MONGODB_URI`, database user permissions, and MongoDB Atlas **Network Access** allowlist for your hosting provider.
