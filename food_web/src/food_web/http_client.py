"""Async HTTP helpers for the food_api backend."""
import os
import httpx

API_URL = os.getenv("BACKEND_API_URL", "http://localhost:8000")


async def api_get(path: str):
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{API_URL}{path}")
        r.raise_for_status()
        return r.json()


async def api_post(path: str, payload: dict):
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{API_URL}{path}", json=payload)
        r.raise_for_status()
        return r.json()


async def api_patch(path: str, payload: dict):
    async with httpx.AsyncClient() as client:
        r = await client.patch(f"{API_URL}{path}", json=payload)
        r.raise_for_status()
        return r.json()


async def api_delete(path: str):
    async with httpx.AsyncClient() as client:
        r = await client.delete(f"{API_URL}{path}")
        r.raise_for_status()
