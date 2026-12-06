"""Validation tests for the GitHub Actions daily scraper workflow."""

from pathlib import Path

import yaml

WORKFLOW_PATH = Path(".github/workflows/daily-scraper.yml")


def test_daily_scraper_workflow_is_valid_yaml() -> None:
    assert WORKFLOW_PATH.exists(), "daily-scraper.yml must exist"
    data = yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))
    assert isinstance(data, dict)

    # PyYAML parses top-level `on:` as boolean True in YAML 1.1.
    triggers = data.get("on") or data.get(True)
    assert isinstance(triggers, dict)
    assert "workflow_dispatch" in triggers
    assert "schedule" in triggers
    assert triggers["schedule"][0]["cron"] == "0 2 * * *"

    assert "concurrency" in data
    assert data["concurrency"]["cancel-in-progress"] is False

    job = data["jobs"]["scrape-and-sync"]
    steps = job["steps"]
    sync_step = steps[-1]
    assert "python -m db.sync_pipeline" in sync_step["run"]
    assert sync_step["env"]["MONGODB_URI"] == "${{ secrets.MONGODB_URI }}"
    assert sync_step["env"]["MONGODB_DATABASE"] == "${{ secrets.MONGODB_DATABASE }}"
