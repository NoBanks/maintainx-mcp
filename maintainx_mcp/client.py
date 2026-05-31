"""MaintainX API client for the MCP server."""

from __future__ import annotations

import os
from typing import Any

import httpx

__all__ = ["MaintainXClient", "MaintainXAPIError"]


class MaintainXAPIError(Exception):
    """Raised when the MaintainX API returns an error response."""

    def __init__(self, status_code: int, message: str, response_body: str | None = None):
        self.status_code = status_code
        self.message = message
        self.response_body = response_body
        super().__init__(f"MaintainX API error {status_code}: {message}")


class MaintainXClient:
    """Async client for the MaintainX REST API v1."""

    def __init__(self, api_key: str | None = None, base_url: str | None = None):
        if api_key is None:
            api_key = os.environ.get("MAINTAINX_API_KEY")
        if not api_key:
            raise ValueError("MAINTAINX_API_KEY is required")

        if base_url is None:
            base_url = os.environ.get(
                "MAINTAINX_API_BASE", "https://api.getmaintainx.com/v1"
            )

        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=httpx.Timeout(60.0, connect=10.0),
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        """Validate response and raise MaintainXAPIError on error status codes."""
        if response.status_code >= 400:
            try:
                error_body = response.json()
                message = error_body.get("message", error_body.get("error", str(error_body)))
            except Exception:
                message = response.text or "Unknown error"
            raise MaintainXAPIError(
                status_code=response.status_code,
                message=message,
                response_body=response.text,
            )
        return response.json()

    async def list_work_orders(
        self,
        status: str | None = None,
        asset_id: int | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """List work orders with optional status and asset filter."""
        params: dict[str, Any] = {"limit": limit}
        if status:
            params["status"] = status
        if asset_id is not None:
            params["assetId"] = asset_id
        response = await self._client.get("/workorders", params=params)
        return self._handle_response(response)

    async def get_work_order(self, id: int) -> dict[str, Any]:
        """Get a single work order by ID."""
        response = await self._client.get(f"/workorders/{id}")
        return self._handle_response(response)

    async def create_work_order(
        self,
        title: str,
        description: str | None = None,
        asset_id: int | None = None,
        assignees: list[int] | None = None,
        priority: str | None = None,
    ) -> dict[str, Any]:
        """Create a new work order."""
        payload: dict[str, Any] = {"title": title}
        if description is not None:
            payload["description"] = description
        if asset_id is not None:
            payload["assetId"] = asset_id
        if assignees is not None:
            payload["assignees"] = assignees
        if priority is not None:
            payload["priority"] = priority
        response = await self._client.post("/workorders", json=payload)
        return self._handle_response(response)

    async def list_assets(self, limit: int = 50) -> dict[str, Any]:
        """List all assets visible to the operator account."""
        response = await self._client.get("/assets", params={"limit": limit})
        return self._handle_response(response)

    async def get_asset(self, id: int) -> dict[str, Any]:
        """Get a single asset by ID."""
        response = await self._client.get(f"/assets/{id}")
        return self._handle_response(response)

    async def list_parts(self, limit: int = 50) -> dict[str, Any]:
        """List parts catalog with current stock levels."""
        response = await self._client.get("/parts", params={"limit": limit})
        return self._handle_response(response)

    async def list_locations(self) -> dict[str, Any]:
        """List location hierarchy."""
        response = await self._client.get("/locations")
        return self._handle_response(response)

    async def list_pm_schedules(self, limit: int = 50) -> dict[str, Any]:
        """List preventive maintenance schedules."""
        response = await self._client.get(
            "/preventivemaintenances", params={"limit": limit}
        )
        return self._handle_response(response)
