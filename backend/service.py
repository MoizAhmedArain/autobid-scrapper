"""Business and query logic for reading car price data from MongoDB."""

import math
import re
from typing import Any, Dict, List, Literal, Optional, Tuple

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING
from pymongo.database import Database
from pymongo.errors import PyMongoError

from db.exceptions import DatabaseConnectionError, DatabaseError
from db.repository import CARS_COLLECTION
from backend.schemas import CarOut, PaginationMeta

SortOption = Literal["price_asc", "price_desc", "brand_asc"]

_SORT_MAP: Dict[str, List[Tuple[str, int]]] = {
    "price_asc": [("price_pkr", ASCENDING), ("brand", ASCENDING), ("model", ASCENDING)],
    "price_desc": [("price_pkr", DESCENDING), ("brand", ASCENDING), ("model", ASCENDING)],
    "brand_asc": [("brand", ASCENDING), ("model", ASCENDING)],
}


def _serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure MongoDB documents are JSON-serializable and strip internal _id."""
    cleaned: Dict[str, Any] = {}
    for key, value in doc.items():
        if key == "_id":
            continue
        if isinstance(value, ObjectId):
            cleaned[key] = str(value)
        else:
            cleaned[key] = value
    return cleaned


def list_cars(
    db: Database,
    page: int = 1,
    limit: int = 10,
    brand: Optional[str] = None,
    search: Optional[str] = None,
    sort: SortOption = "brand_asc",
) -> Tuple[List[CarOut], PaginationMeta]:
    """Query paginated, filtered, and sorted cars from MongoDB."""
    query: Dict[str, Any] = {}
    if brand and brand.strip():
        query["brand"] = {"$regex": f"^{re.escape(brand.strip())}$", "$options": "i"}
    if search and search.strip():
        query["model"] = {"$regex": re.escape(search.strip()), "$options": "i"}

    sort_spec = _SORT_MAP.get(sort, _SORT_MAP["brand_asc"])
    skip = (page - 1) * limit

    try:
        collection = db[CARS_COLLECTION]
        total = collection.count_documents(query)
        cursor = (
            collection.find(query, {"_id": 0})
            .sort(sort_spec)
            .skip(skip)
            .limit(limit)
        )
        items = [CarOut.model_validate(_serialize_doc(doc)) for doc in cursor]
    except PyMongoError as exc:
        raise DatabaseError(f"Database query failed: {exc}") from exc

    total_pages = math.ceil(total / limit) if total > 0 else 0
    pagination = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1 and total_pages > 0,
    )
    return items, pagination


def get_car_by_id(db: Database, car_id: str) -> Optional[CarOut]:
    """Fetch a single car by its deterministic car_id."""
    try:
        doc = db[CARS_COLLECTION].find_one({"car_id": car_id.strip()}, {"_id": 0})
    except PyMongoError as exc:
        raise DatabaseError(f"Database lookup failed: {exc}") from exc

    if doc is None:
        return None
    return CarOut.model_validate(_serialize_doc(doc))


def list_brands(db: Database) -> List[str]:
    """Return sorted unique car brands from MongoDB."""
    try:
        brands = db[CARS_COLLECTION].distinct("brand")
    except PyMongoError as exc:
        raise DatabaseError(f"Database distinct query failed: {exc}") from exc

    return sorted(str(b) for b in brands if b)


def check_database_health(db: Database) -> bool:
    """Verify MongoDB connectivity with a ping command."""
    try:
        db.command("ping")
        return True
    except PyMongoError as exc:
        raise DatabaseConnectionError("Database health check failed") from exc
