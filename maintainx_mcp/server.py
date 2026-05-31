"""MaintainX MCP Server, work orders + assets + parts + locations + PM schedules."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import MaintainXClient, MaintainXAPIError
from .schemas import (
    ListWorkOrdersInput,
    GetWorkOrderInput,
    CreateWorkOrderInput,
    ListAssetsInput,
    GetAssetInput,
    ListPartsInput,
    ListLocationsInput,
    ListPmSchedulesInput,
)


APP_NAME = "maintainx-mcp"
server = Server(APP_NAME)


def _check_write_enabled() -> tuple[bool, str | None]:
    """Work order creation modifies the operator's MaintainX account."""
    enabled = os.environ.get("MAINTAINX_ALLOW_WRITE", "false")
    if enabled.lower() != "true":
        return False, "write_disabled"
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="list_work_orders",
            description="List work orders on the operator's MaintainX account with optional status + asset filters. The standard read path for an agent that needs to inventory open maintenance work or triage what is overdue.",
            inputSchema={
                "type": "object",
                "properties": {
                    "status": {"type": "string", "description": "Filter by work order status (e.g. 'open', 'inProgress', 'completed')"},
                    "asset_id": {"type": "integer", "minimum": 1, "description": "Filter by asset id"},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Default 50"},
                },
                "required": [],
            },
        ),
        Tool(
            name="get_work_order",
            description="Get full metadata for a single work order by id. Returns title, description, asset, assignees, status, priority, comments.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "minimum": 1, "description": "The work order id"},
                },
                "required": ["id"],
            },
        ),
        Tool(
            name="create_work_order",
            description="Create a new work order on the operator's MaintainX account. Gated by MAINTAINX_ALLOW_WRITE=true because every created work order shows up in the operator's queue immediately. The MCP refuses unless the operator has explicitly authorized writes.",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "minLength": 1, "maxLength": 500},
                    "description": {"type": "string", "maxLength": 10000},
                    "asset_id": {"type": "integer", "minimum": 1},
                    "assignees": {"type": "array", "items": {"type": "integer"}, "description": "User ids to assign"},
                    "priority": {"type": "string", "description": "e.g. 'low', 'medium', 'high', 'urgent'"},
                },
                "required": ["title"],
            },
        ),
        Tool(
            name="list_assets",
            description="Inventory all assets visible to the operator's account. Used by an agent to discover the equipment surface before opening work orders against it.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Default 50"},
                },
                "required": [],
            },
        ),
        Tool(
            name="get_asset",
            description="Get full metadata for a single asset by id, including parent location, model, manufacturer, and current health flags.",
            inputSchema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "minimum": 1, "description": "The asset id"},
                },
                "required": ["id"],
            },
        ),
        Tool(
            name="list_parts",
            description="Inventory the parts catalog with current stock levels. Used by an agent triaging a work order that needs replacement parts to confirm availability before assigning.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Default 50"},
                },
                "required": [],
            },
        ),
        Tool(
            name="list_locations",
            description="Inventory the location hierarchy. Used by an agent that needs to understand where assets live before scoping work.",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="list_pm_schedules",
            description="Inventory preventive maintenance schedules. Returns PM schedule cadence + next-due dates + linked assets. Used by a planning agent that needs to prepare for upcoming PMs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Default 50"},
                },
                "required": [],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = MaintainXClient()
    try:
        if name == "list_work_orders":
            validated = ListWorkOrdersInput(**arguments)
            result = await client.list_work_orders(
                status=validated.status,
                asset_id=validated.asset_id,
                limit=validated.limit,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_work_order":
            validated = GetWorkOrderInput(**arguments)
            result = await client.get_work_order(validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "create_work_order":
            enabled, error = _check_write_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({
                    "error": error,
                    "message": "MAINTAINX_ALLOW_WRITE must be set to 'true' to enable work order creation. Created work orders appear in the operator's queue immediately.",
                }))]
            validated = CreateWorkOrderInput(**arguments)
            result = await client.create_work_order(
                title=validated.title,
                description=validated.description,
                asset_id=validated.asset_id,
                assignees=validated.assignees,
                priority=validated.priority,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_assets":
            validated = ListAssetsInput(**arguments)
            result = await client.list_assets(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_asset":
            validated = GetAssetInput(**arguments)
            result = await client.get_asset(validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_parts":
            validated = ListPartsInput(**arguments)
            result = await client.list_parts(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_locations":
            _ = ListLocationsInput(**arguments)
            result = await client.list_locations()
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_pm_schedules":
            validated = ListPmSchedulesInput(**arguments)
            result = await client.list_pm_schedules(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except MaintainXAPIError as e:
        return [TextContent(type="text", text=json.dumps({
            "error": "maintainx_api_error",
            "status_code": e.status_code,
            "message": e.message,
        }))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
