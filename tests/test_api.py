"""Unit and integration tests for the FastAPI backend (mocked MongoDB)."""

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from backend.dependencies import get_database
from backend.main import create_app
from db.repository import CARS_COLLECTION


class MockCursor:
    """In-memory cursor supporting sort, skip, and limit."""

    def __init__(self, docs: List[Dict[str, Any]]) -> None:
        self._docs = list(docs)

    def sort(self, spec: List[Tuple[str, int]]) -> "MockCursor":
        for field, direction in reversed(spec):
            self._docs.sort(
                key=lambda d: d.get(field, ""),
                reverse=(direction == DESCENDING),
            )
        return self

    def skip(self, count: int) -> "MockCursor":
        self._docs = self._docs[count:]
        return self

    def limit(self, count: int) -> "MockCursor":
        self._docs = self._docs[:count]
        return self

    def __iter__(self):
        return iter(self._docs)


class MockCarsCollection:
    """In-memory collection supporting basic regex filters, distinct, and find."""

    def __init__(self, docs: Optional[List[Dict[str, Any]]] = None) -> None:
        self.docs: List[Dict[str, Any]] = list(docs or [])

    def _matches(self, doc: Dict[str, Any], query: Dict[str, Any]) -> bool:
        for key, cond in query.items():
            val = str(doc.get(key, ""))
            if isinstance(cond, dict) and "$regex" in cond:
                flags = re.IGNORECASE if "i" in cond.get("$options", "") else 0
                if not re.search(cond["$regex"], val, flags):
                    return False
            elif doc.get(key) != cond:
                return False
        return True

    def count_documents(self, query: Dict[str, Any]) -> int:
        return sum(1 for d in self.docs if self._matches(d, query))

    def find(self, query: Dict[str, Any], projection: Optional[Dict[str, int]] = None) -> MockCursor:
        matched = []
        for d in self.docs:
            if self._matches(d, query):
                item = dict(d)
                if projection and projection.get("_id") == 0:
                    item.pop("_id", None)
                matched.append(item)
        return MockCursor(matched)

    def find_one(self, query: Dict[str, Any], projection: Optional[Dict[str, int]] = None) -> Optional[Dict[str, Any]]:
        for d in self.docs:
            if self._matches(d, query):
                item = dict(d)
                if projection and projection.get("_id") == 0:
                    item.pop("_id", None)
                return item
        return None

    def distinct(self, field: str) -> List[Any]:
        return list({d.get(field) for d in self.docs if field in d})


class MockApiDatabase:
    """In-memory MongoDB Database stand-in for FastAPI tests."""

    def __init__(self, docs: Optional[List[Dict[str, Any]]] = None, ping_ok: bool = True) -> None:
        self._cars = MockCarsCollection(docs)
        self._ping_ok = ping_ok

    def __getitem__(self, name: str) -> MockCarsCollection:
        if name == CARS_COLLECTION:
            return self._cars
        raise KeyError(name)

    def command(self, cmd: str) -> Dict[str, int]:
        if cmd == "ping":
            if not self._ping_ok:
                raise PyMongoError("ping failed")
            return {"ok": 1}
        raise ValueError(f"Unsupported command: {cmd}")


def _sample_docs() -> List[Dict[str, Any]]:
    ts = datetime(2026, 12, 6, 15, 0, tzinfo=timezone.utc)
    return [
        {
            "_id": "507f1f77bcf86cd799439011",
            "car_id": "toyota-yaris-1-5l-cvt",
            "brand": "Toyota",
            "model": "Yaris",
            "engine": "1.5L",
            "transmission": "CVT",
            "price_pkr": 4900000,
            "price_display": "Rs. 4,900,000",
            "segment": "Entry Sedan",
            "source_url": "https://www.pricedata.pk/automotive/car-prices-in-pakistan",
            "first_seen_at": ts,
            "last_seen_at": ts,
            "last_updated_at": ts,
        },
        {
            "car_id": "toyota-corolla-1-8l-cvt",
            "brand": "Toyota",
            "model": "Corolla",
            "engine": "1.8L",
            "transmission": "CVT",
            "price_pkr": 6500000,
            "price_display": "Rs. 6,500,000",
            "segment": "Sedan",
            "source_url": "https://www.pricedata.pk/automotive/car-prices-in-pakistan",
            "first_seen_at": ts,
            "last_seen_at": ts,
            "last_updated_at": ts,
        },
        {
            "car_id": "suzuki-alto-0-7l-5-speed-manual",
            "brand": "Suzuki",
            "model": "Alto",
            "engine": "0.7L",
            "transmission": "5-Speed Manual",
            "price_pkr": 4500000,
            "price_display": "Rs. 4,500,000",
            "segment": "Hatchback",
            "source_url": "https://www.pricedata.pk/automotive/car-prices-in-pakistan",
            "first_seen_at": ts,
            "last_seen_at": ts,
            "last_updated_at": ts,
        },
    ]


@pytest.fixture
def client_with_db():
    """Return a factory creating a TestClient with an overridden mock DB."""
    def _factory(mock_db: Any, cors_origins: str = "http://localhost:5173") -> TestClient:
        with (
            patch.dict("os.environ", {"CORS_ORIGINS": cors_origins}),
            patch("backend.main.init_mongo_state"),
            patch("backend.main.close_mongo_state"),
        ):
            app = create_app()
            app.dependency_overrides[get_database] = lambda: mock_db
            return TestClient(app)

    return _factory


def test_get_all_cars_and_pagination(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))
    resp = client.get("/api/cars?page=1&limit=2")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert len(body["data"]) == 2
    assert body["pagination"] == {
        "page": 1,
        "limit": 2,
        "total": 3,
        "total_pages": 2,
        "has_next": True,
        "has_prev": False,
    }


def test_brand_filtering(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))
    resp = client.get("/api/cars?brand=toyota")
    assert resp.status_code == 200
    body = resp.json()
    assert body["pagination"]["total"] == 2
    assert all(car["brand"] == "Toyota" for car in body["data"])


def test_model_search(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))
    resp = client.get("/api/cars?search=corol")
    assert resp.status_code == 200
    body = resp.json()
    assert body["pagination"]["total"] == 1
    assert body["data"][0]["model"] == "Corolla"


def test_price_sorting(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))

    asc = client.get("/api/cars?sort=price_asc").json()["data"]
    assert [c["price_pkr"] for c in asc] == [4500000, 4900000, 6500000]

    desc = client.get("/api/cars?sort=price_desc").json()["data"]
    assert [c["price_pkr"] for c in desc] == [6500000, 4900000, 4500000]


def test_get_individual_car_and_404(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))

    found = client.get("/api/cars/toyota-yaris-1-5l-cvt")
    assert found.status_code == 200
    assert found.json()["data"]["model"] == "Yaris"

    missing = client.get("/api/cars/non-existent-car")
    assert missing.status_code == 404
    assert missing.json()["success"] is False


def test_get_brands(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))
    resp = client.get("/api/brands")
    assert resp.status_code == 200
    assert resp.json() == {"success": True, "data": ["Suzuki", "Toyota"]}


def test_empty_database(client_with_db) -> None:
    client = client_with_db(MockApiDatabase([]))
    resp = client.get("/api/cars")
    assert resp.status_code == 200
    body = resp.json()
    assert body["data"] == []
    assert body["pagination"]["total"] == 0
    assert body["pagination"]["total_pages"] == 0


def test_invalid_query_parameters(client_with_db) -> None:
    client = client_with_db(MockApiDatabase(_sample_docs()))
    assert client.get("/api/cars?page=0").status_code == 422
    assert client.get("/api/cars?limit=500").status_code == 422
    assert client.get("/api/cars?sort=invalid").status_code == 422


def test_database_failure_returns_503(client_with_db) -> None:
    class FailingDB:
        def __getitem__(self, _name: str):
            raise PyMongoError("connection lost")

    client = client_with_db(FailingDB())
    resp = client.get("/api/cars")
    assert resp.status_code == 503
    assert resp.json()["success"] is False
    assert resp.json()["error"] == "database_error"


def test_health_endpoint_ok_and_degraded(client_with_db) -> None:
    ok_client = client_with_db(MockApiDatabase(_sample_docs(), ping_ok=True))
    r_ok = ok_client.get("/api/health")
    assert r_ok.status_code == 200
    assert r_ok.json() == {"success": True, "status": "ok", "database": "connected"}

    bad_client = client_with_db(MockApiDatabase(_sample_docs(), ping_ok=False))
    r_bad = bad_client.get("/api/health")
    assert r_bad.status_code == 503
    assert r_bad.json() == {
        "success": False,
        "status": "degraded",
        "database": "disconnected",
    }


def test_cors_allows_configured_origin_and_blocks_unknown(client_with_db) -> None:
    client = client_with_db(
        MockApiDatabase(_sample_docs()),
        cors_origins="https://my-frontend.vercel.app",
    )

    allowed = client.get(
        "/api/brands",
        headers={"Origin": "https://my-frontend.vercel.app"},
    )
    assert (
        allowed.headers.get("access-control-allow-origin")
        == "https://my-frontend.vercel.app"
    )

    disallowed = client.get(
        "/api/brands",
        headers={"Origin": "https://evil.example.com"},
    )
    assert disallowed.headers.get("access-control-allow-origin") is None
