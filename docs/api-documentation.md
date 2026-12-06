# API Documentation — Pakistan New Car Prices

## Architecture
The FastAPI backend reads verified **New Car Prices in Pakistan 2026** records directly from MongoDB Atlas (`cars` collection). API requests **never** trigger web scraping.

## Local Startup
```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Interactive OpenAPI docs:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

---

## Endpoints

### 1. `GET /api/cars`
Returns paginated, filtered, and sorted car records.

**Query Parameters:**
| Parameter | Type | Default | Constraints / Options |
|---|---|---|---|
| `page` | `int` | `1` | `>= 1` |
| `limit` | `int` | `10` | `1` to `100` |
| `brand` | `string` | `null` | Case-insensitive exact brand match |
| `search` | `string` | `null` | Case-insensitive partial model match |
| `sort` | `string` | `brand_asc` | `price_asc`, `price_desc`, `brand_asc` |

**Example Request:**
```http
GET /api/cars?page=1&limit=2&brand=Toyota&sort=price_asc
```

**Example Response (`200 OK`):**
```json
{
  "success": true,
  "data": [
    {
      "car_id": "toyota-yaris-1-5l-cvt",
      "brand": "Toyota",
      "model": "Yaris",
      "engine": "1.5L",
      "transmission": "CVT",
      "price_pkr": 4900000,
      "price_display": "Rs. 4,900,000",
      "segment": "Entry Sedan",
      "source_url": "https://www.pricedata.pk/automotive/car-prices-in-pakistan",
      "first_seen_at": "2026-12-06T16:27:22.642000Z",
      "last_seen_at": "2026-12-06T16:27:51.541000Z",
      "last_updated_at": "2026-12-06T16:27:22.642000Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 2,
    "total": 4,
    "total_pages": 2,
    "has_next": true,
    "has_prev": false
  }
}
```

---

### 2. `GET /api/cars/{car_id}`
Returns details for a single car.

**Example Response (`200 OK`):**
```json
{
  "success": true,
  "data": {
    "car_id": "toyota-yaris-1-5l-cvt",
    "brand": "Toyota",
    "model": "Yaris",
    "engine": "1.5L",
    "transmission": "CVT",
    "price_pkr": 4900000,
    "price_display": "Rs. 4,900,000",
    "segment": "Entry Sedan"
  }
}
```

**Not Found (`404 Not Found`):**
```json
{
  "success": false,
  "error": "http_error",
  "detail": "Car 'unknown-id' not found."
}
```

---

### 3. `GET /api/brands`
Returns sorted unique car brands available in MongoDB.

**Example Response (`200 OK`):**
```json
{
  "success": true,
  "data": ["Audi", "Changan", "Cherry", "Honda", "Hyundai", "Kia", "Suzuki", "Toyota"]
}
```

---

### 4. `GET /api/health`
Verifies API availability and MongoDB Atlas connectivity without exposing credentials.

**Healthy (`200 OK`):**
```json
{
  "success": true,
  "status": "ok",
  "database": "connected"
}
```

**Degraded (`503 Service Unavailable`):**
```json
{
  "success": false,
  "status": "degraded",
  "database": "disconnected"
}
```
