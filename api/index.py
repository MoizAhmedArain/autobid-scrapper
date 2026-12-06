"""Vercel Serverless Function entrypoint for the FastAPI application."""

from backend.main import app

__all__ = ["app"]
