markdown
# maintainx-mcp

MCP server for MaintainX REST API v1, the mobile-first CMMS. 8 tools for AI agents to manage work orders, assets, parts, locations, and PM schedules.

## What this MCP wraps

This server wraps the [MaintainX REST API v1](https://api.getmaintainx.com/v1/docs/) - a mobile-first CMMS used by frontline maintenance teams across manufacturing, fleet, hospitality, and facilities verticals.

## Tools

| Tool | Description |
|------|-------------|
| `list_work_orders` | List work orders with optional status and asset filter |
| `get_work_order` | Read full work order details by ID |
| `create_work_order` | Create a new work order (requires MAINTAINX_ALLOW_WRITE=true) |
| `list_assets` | Inventory all assets visible to the operator's account |
| `get_asset` | Read asset details by ID |
| `list_parts` | Inventory parts catalog with current stock levels |
| `list_locations` | Inventory location hierarchy |
| `list_pm_schedules` | Inventory preventive maintenance schedules |

## Install
