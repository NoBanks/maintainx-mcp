"""Pydantic schemas for MaintainX MCP server input validation."""

from typing import Annotated, Optional

from pydantic import BaseModel, Field


class ListWorkOrdersInput(BaseModel):
    """Input schema for list_work_orders tool."""

    model_config = {"extra": "forbid"}

    status: Annotated[
        Optional[str],
        Field(
            default=None,
            min_length=1,
            max_length=50,
            description="Filter by work order status (e.g., 'open', 'inProgress', 'completed')",
        ),
    ] = None
    asset_id: Annotated[
        Optional[int],
        Field(
            default=None,
            ge=1,
            description="Filter by asset ID",
        ),
    ] = None
    limit: Annotated[
        int,
        Field(
            default=50,
            ge=1,
            le=500,
            description="Maximum number of work orders to return",
        ),
    ] = 50


class GetWorkOrderInput(BaseModel):
    """Input schema for get_work_order tool."""

    model_config = {"extra": "forbid"}

    id: Annotated[
        int,
        Field(
            ge=1,
            description="Work order ID",
        ),
    ]


class CreateWorkOrderInput(BaseModel):
    """Input schema for create_work_order tool."""

    model_config = {"extra": "forbid"}

    title: Annotated[
        str,
        Field(
            min_length=1,
            max_length=500,
            description="Work order title",
        ),
    ]
    description: Annotated[
        Optional[str],
        Field(
            default=None,
            max_length=10000,
            description="Work order description",
        ),
    ] = None
    asset_id: Annotated[
        Optional[int],
        Field(
            default=None,
            ge=1,
            description="Asset ID to associate with the work order",
        ),
    ] = None
    assignees: Annotated[
        Optional[list[int]],
        Field(
            default=None,
            description="List of user IDs to assign to the work order",
        ),
    ] = None
    priority: Annotated[
        Optional[str],
        Field(
            default=None,
            min_length=1,
            max_length=50,
            description="Priority level (e.g., 'low', 'medium', 'high', 'urgent')",
        ),
    ] = None


class ListAssetsInput(BaseModel):
    """Input schema for list_assets tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[
        int,
        Field(
            default=50,
            ge=1,
            le=500,
            description="Maximum number of assets to return",
        ),
    ] = 50


class GetAssetInput(BaseModel):
    """Input schema for get_asset tool."""

    model_config = {"extra": "forbid"}

    id: Annotated[
        int,
        Field(
            ge=1,
            description="Asset ID",
        ),
    ]


class ListPartsInput(BaseModel):
    """Input schema for list_parts tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[
        int,
        Field(
            default=50,
            ge=1,
            le=500,
            description="Maximum number of parts to return",
        ),
    ] = 50


class ListLocationsInput(BaseModel):
    """Input schema for list_locations tool."""

    model_config = {"extra": "forbid"}


class ListPmSchedulesInput(BaseModel):
    """Input schema for list_pm_schedules tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[
        int,
        Field(
            default=50,
            ge=1,
            le=500,
            description="Maximum number of PM schedules to return",
        ),
    ] = 50
