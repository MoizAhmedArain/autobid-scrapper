"""Tests for Vercel deployment configuration and FastAPI entrypoint."""

import json
from pathlib import Path

from fastapi import FastAPI

from api.index import app


def test_vercel_json_configures_python_build_and_catchall_route() -> None:
    vercel_path = Path("vercel.json")
    assert vercel_path.exists()
    config = json.loads(vercel_path.read_text(encoding="utf-8"))

    assert config["version"] == 2
    assert config["builds"] == [{"src": "api/index.py", "use": "@vercel/python"}]
    assert config["routes"] == [{"src": "/(.*)", "dest": "api/index.py"}]


def test_api_directory_contains_only_index_entrypoint() -> None:
    py_files = sorted(p.name for p in Path("api").glob("*.py"))
    assert py_files == ["index.py"]


def test_api_index_exports_fastapi_app() -> None:
    assert isinstance(app, FastAPI)
    route_paths = {getattr(route, "path", None) for route in app.routes}
    assert "/docs" in route_paths
    assert "/openapi.json" in route_paths

    openapi_paths = set(app.openapi().get("paths", {}).keys())
    assert "/api/cars" in openapi_paths
    assert "/api/cars/{car_id}" in openapi_paths
    assert "/api/brands" in openapi_paths
    assert "/api/health" in openapi_paths
