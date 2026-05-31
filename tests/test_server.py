"""Smoke tests for maintainx-mcp."""

import os
from unittest.mock import patch

import pytest

from maintainx_mcp.schemas import (
    ListWorkOrdersInput,
    GetWorkOrderInput,
    CreateWorkOrderInput,
    ListAssetsInput,
    GetAssetInput,
    ListPartsInput,
    ListLocationsInput,
    ListPmSchedulesInput,
)
from maintainx_mcp.server import _check_write_enabled, list_tools
from maintainx_mcp.client import MaintainXClient, MaintainXAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = {k: v for k, v in os.environ.items()}
    for key in list(os.environ.keys()):
        if key.startswith("MAINTAINX_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {
        "list_work_orders",
        "get_work_order",
        "create_work_order",
        "list_assets",
        "get_asset",
        "list_parts",
        "list_locations",
        "list_pm_schedules",
    }


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    tools = await list_tools()
    for tool in tools:
        assert tool.description and len(tool.description) > 20


@pytest.mark.asyncio
async def test_all_tools_have_input_schemas():
    tools = await list_tools()
    for tool in tools:
        assert tool.inputSchema and tool.inputSchema.get("type") == "object"


def test_list_work_orders_input_defaults():
    inp = ListWorkOrdersInput()
    assert inp.status is None
    assert inp.asset_id is None
    assert inp.limit == 50


def test_list_work_orders_input_with_values():
    inp = ListWorkOrdersInput(status="open", asset_id=123, limit=25)
    assert inp.status == "open"
    assert inp.asset_id == 123
    assert inp.limit == 25


def test_list_work_orders_input_rejects_oversize_limit():
    with pytest.raises(Exception):
        ListWorkOrdersInput(limit=10000)


def test_list_work_orders_input_rejects_zero_limit():
    with pytest.raises(Exception):
        ListWorkOrdersInput(limit=0)


def test_get_work_order_input_valid():
    inp = GetWorkOrderInput(id=42)
    assert inp.id == 42


def test_get_work_order_input_rejects_zero():
    with pytest.raises(Exception):
        GetWorkOrderInput(id=0)


def test_create_work_order_input_minimal():
    inp = CreateWorkOrderInput(title="Replace bearing on Conveyor 4")
    assert inp.title == "Replace bearing on Conveyor 4"
    assert inp.description is None


def test_create_work_order_input_full():
    inp = CreateWorkOrderInput(
        title="Quarterly HVAC PM",
        description="Check filters, lubricate motors, log readings",
        asset_id=87,
        assignees=[12, 19],
        priority="high",
    )
    assert inp.asset_id == 87
    assert inp.assignees == [12, 19]
    assert inp.priority == "high"


def test_create_work_order_rejects_empty_title():
    with pytest.raises(Exception):
        CreateWorkOrderInput(title="")


def test_create_work_order_rejects_oversize_title():
    with pytest.raises(Exception):
        CreateWorkOrderInput(title="x" * 501)


def test_list_assets_input_default():
    inp = ListAssetsInput()
    assert inp.limit == 50


def test_get_asset_input_valid():
    inp = GetAssetInput(id=99)
    assert inp.id == 99


def test_list_parts_input_default():
    inp = ListPartsInput()
    assert inp.limit == 50


def test_list_locations_input_empty():
    inp = ListLocationsInput()
    assert inp is not None


def test_list_pm_schedules_input_default():
    inp = ListPmSchedulesInput()
    assert inp.limit == 50


def test_write_gate_disabled_by_default():
    enabled, err = _check_write_enabled()
    assert enabled is False
    assert err == "write_disabled"


def test_write_gate_enabled_with_env():
    with patch.dict(os.environ, {"MAINTAINX_ALLOW_WRITE": "true"}):
        enabled, err = _check_write_enabled()
        assert enabled is True
        assert err is None


def test_write_gate_disabled_with_false_string():
    with patch.dict(os.environ, {"MAINTAINX_ALLOW_WRITE": "false"}):
        enabled, err = _check_write_enabled()
        assert enabled is False


def test_client_raises_if_api_key_missing():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError, match="MAINTAINX_API_KEY"):
            MaintainXClient()


def test_client_uses_default_base_url():
    with patch.dict(os.environ, {"MAINTAINX_API_KEY": "test-key"}, clear=True):
        client = MaintainXClient()
        assert "api.getmaintainx.com" in str(client._client.base_url)


def test_client_honors_custom_base_url():
    with patch.dict(
        os.environ,
        {"MAINTAINX_API_KEY": "test-key", "MAINTAINX_API_BASE": "https://eu.api.example.com/v1"},
        clear=True,
    ):
        client = MaintainXClient()
        assert "eu.api.example.com" in str(client._client.base_url)


def test_maintainx_api_error_carries_status_code():
    err = MaintainXAPIError(status_code=404, message="Not found")
    assert err.status_code == 404
    assert err.message == "Not found"


def test_maintainx_api_error_is_raiseable():
    err = MaintainXAPIError(status_code=500, message="boom")
    with pytest.raises(MaintainXAPIError):
        raise err
