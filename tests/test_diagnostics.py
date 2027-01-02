"""Test the Unraid Management Agent diagnostics."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from homeassistant.core import HomeAssistant

from custom_components.unraid_management_agent.coordinator import UnraidData
from custom_components.unraid_management_agent.diagnostics import (
    ISSUE_KEYS_TO_REDACT,
    TO_REDACT,
    _serialize_data,
    async_get_config_entry_diagnostics,
)

from .const import (
    mock_array_status,
    mock_containers,
    mock_disks,
    mock_gpu_list,
    mock_network_interfaces,
    mock_system_info,
    mock_ups_info,
    mock_vms,
)


async def test_async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
    mock_websocket_client,
) -> None:
    """Test diagnostics returns expected data structure."""
    mock_ws_class = MagicMock(return_value=mock_websocket_client)
    with (
        patch(
            "custom_components.unraid_management_agent.UnraidClient",
            return_value=mock_async_unraid_client,
        ),
        patch(
            "custom_components.unraid_management_agent.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
        patch(
            "custom_components.unraid_management_agent.coordinator.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)

    # Check structure
    assert "entry" in diagnostics
    assert "coordinator_data" in diagnostics
    assert diagnostics["entry"]["domain"] == "unraid_management_agent"
    assert diagnostics["entry"]["entry_id"] == mock_config_entry.entry_id

    # Check that sensitive data is redacted
    assert diagnostics["entry"]["data"]["host"] == "**REDACTED**"
    assert diagnostics["entry"]["data"]["port"] == "**REDACTED**"


def test_serialize_data_none() -> None:
    """Test serialization of None."""
    result = _serialize_data(None)
    assert result is None


def test_serialize_data_primitive() -> None:
    """Test serialization of primitive types."""
    assert _serialize_data(42) == 42
    assert _serialize_data("test") == "test"
    assert _serialize_data(3.14) == 3.14
    bool_value = True
    assert _serialize_data(bool_value) is True


def test_serialize_data_list() -> None:
    """Test serialization of lists."""
    result = _serialize_data([1, 2, 3])
    assert result == [1, 2, 3]


def test_serialize_data_dict() -> None:
    """Test serialization of dicts."""
    result = _serialize_data({"key": "value", "number": 42})
    assert result == {"key": "value", "number": 42}


def test_serialize_data_pydantic_model() -> None:
    """Test serialization of Pydantic models."""
    from pydantic import BaseModel

    class SampleModel(BaseModel):
        field: str

    model = SampleModel(field="value")
    result = _serialize_data(model)
    assert result == {"field": "value"}


def test_serialize_data_dataclass() -> None:
    """Test serialization of UnraidData dataclass."""
    data = UnraidData(
        system=mock_system_info(),
        array=mock_array_status(),
        disks=mock_disks(),
        containers=mock_containers(),
        vms=mock_vms(),
        ups=mock_ups_info(),
        gpu=mock_gpu_list(),
        network=mock_network_interfaces(),
        shares=[],
        notifications=[],
        user_scripts=[],
        zfs_pools=[],
        zfs_datasets=[],
        zfs_snapshots=[],
        zfs_arc=None,
    )

    result = _serialize_data(data)

    assert isinstance(result, dict)
    assert "system" in result
    assert "array" in result
    assert "disks" in result
    assert "containers" in result
    assert "vms" in result
    assert "ups" in result
    assert "gpu" in result
    assert "network" in result
    assert "shares" in result
    assert "notifications" in result
    assert "user_scripts" in result
    assert "zfs_pools" in result
    assert "zfs_datasets" in result
    assert "zfs_snapshots" in result
    assert "zfs_arc" in result


def test_serialize_data_nested() -> None:
    """Test serialization of nested structures."""
    nested = {"list": [1, 2, {"nested": "value"}], "dict": {"inner": [3, 4]}}
    result = _serialize_data(nested)

    assert result == {"list": [1, 2, {"nested": "value"}], "dict": {"inner": [3, 4]}}


def test_issue_keys_to_redact_covers_sensitive_fields() -> None:
    """Test ISSUE_KEYS_TO_REDACT includes core sensitive keys for HA 2027.1+ diagnostics."""
    for key in ("api_token", "host", "port", "ip", "ip_address", "password", "secret"):
        assert key in ISSUE_KEYS_TO_REDACT
        assert key in TO_REDACT


async def test_diagnostics_exposes_safe_auth_principal_and_redacts_uma_tokens(
    hass: HomeAssistant,
    mock_async_unraid_client: MagicMock,
    mock_websocket_client: MagicMock,
) -> None:
    """Diagnostics redact uma_* secrets everywhere and expose safe principal metadata."""
    import json
    from unittest.mock import AsyncMock

    from homeassistant.const import CONF_API_TOKEN
    from pytest_homeassistant.common import MockConfigEntry

    from custom_components.unraid_management_agent.api import AuthMeResponse
    from custom_components.unraid_management_agent.api.models import Notification
    from custom_components.unraid_management_agent.const import DOMAIN

    from .const import MOCK_CONFIG, MOCK_OPTIONS

    configured_secret = "uma_ConfiguredSecretToken_0123456789-xyz"  # noqa: S105
    embedded_secret = "uma_EmbeddedLeakToken_abcdefghij-987"  # noqa: S105

    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_0000000000000002",
            name="home-assistant",
            role="operator",
            domains=["docker", "vm"],
            legacy=False,
        )
    )
    mock_async_unraid_client.list_notifications = AsyncMock(
        return_value=[
            Notification(
                id="notif-1",
                subject="Auth check",
                description=f"Saw {embedded_secret} on numa_node0",
                importance="info",
            )
        ]
    )

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Unraid (192.168.1.100)",
        data={**MOCK_CONFIG, CONF_API_TOKEN: configured_secret},
        options=MOCK_OPTIONS,
        entry_id="diag_rbac_entry",
    )
    entry.add_to_hass(hass)

    mock_ws_class = MagicMock(return_value=mock_websocket_client)
    with (
        patch(
            "custom_components.unraid_management_agent.UnraidClient",
            return_value=mock_async_unraid_client,
        ),
        patch(
            "custom_components.unraid_management_agent.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
        patch(
            "custom_components.unraid_management_agent.coordinator.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    assert diagnostics["coordinator_health"]["auth_principal"] == {
        "role": "operator",
        "domains": ["docker", "vm"],
        "legacy": False,
    }
    assert diagnostics["entry"]["data"]["api_token"] == "**REDACTED**"  # noqa: S105
    notif = diagnostics["coordinator_data"]["notifications"]["notifications"][0]
    assert notif["description"] == "Saw **REDACTED** on numa_node0"

    rendered = json.dumps(diagnostics, default=str)
    assert configured_secret not in rendered
    assert embedded_secret not in rendered
    assert "numa_node0" in rendered


async def test_diagnostics_auth_principal_none_when_unavailable(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
    mock_websocket_client: MagicMock,
) -> None:
    """Diagnostics report auth_principal as None when /auth/me is unavailable."""
    mock_ws_class = MagicMock(return_value=mock_websocket_client)
    with (
        patch(
            "custom_components.unraid_management_agent.UnraidClient",
            return_value=mock_async_unraid_client,
        ),
        patch(
            "custom_components.unraid_management_agent.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
        patch(
            "custom_components.unraid_management_agent.coordinator.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
    ):
        assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)
    assert diagnostics["coordinator_health"]["auth_principal"] is None


async def test_diagnostics_redacts_tailscale_primary_routes_and_exit_node_id(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
    mock_websocket_client: MagicMock,
) -> None:
    """Diagnostics redact primary_routes, exit_node_status.id, and nested drive IDs."""
    import json
    from unittest.mock import AsyncMock

    from homeassistant.components.diagnostics import REDACTED

    from custom_components.unraid_management_agent.api.models import (
        AssignableDisk,
        AssignableDiskList,
        BootCandidateDrive,
        ContainerInfo,
        SystemBootInfo,
    )

    mock_async_unraid_client.list_containers = AsyncMock(
        return_value=[
            ContainerInfo.model_validate(
                {
                    "id": "ts111",
                    "name": "plex",
                    "state": "running",
                    "tailscale_enabled": True,
                    "tailscale": {
                        "online": True,
                        "hostname": "plex-secret",
                        "dns_name": "plex.tail99999.ts.net",
                        "relay": "nyc",
                        "tailscale_ips": ["100.64.0.10"],
                        "primary_routes": ["192.168.50.0/24", "10.99.0.0/16"],
                        "exit_node_status": {
                            "id": "nSecretExitNode123",
                            "online": True,
                            "tailscale_ips": ["100.64.0.1"],
                        },
                        "web_ui_url": "https://plex.tail99999.ts.net",
                    },
                }
            )
        ]
    )
    mock_async_unraid_client.get_system_boot = AsyncMock(
        return_value=SystemBootInfo(
            candidate_drives=[
                BootCandidateDrive(
                    id="Samsung_SSD_980_PRO_S5GXNF0R123456",
                    device="nvme0n1",
                )
            ]
        )
    )
    mock_async_unraid_client.list_assignable_disks = AsyncMock(
        return_value=AssignableDiskList(
            disks=[
                AssignableDisk(
                    id="WDC_WD80EFZZ_WD-CA123456",
                    device="sdd",
                )
            ]
        )
    )

    mock_ws_class = MagicMock(return_value=mock_websocket_client)
    with (
        patch(
            "custom_components.unraid_management_agent.UnraidClient",
            return_value=mock_async_unraid_client,
        ),
        patch(
            "custom_components.unraid_management_agent.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
        patch(
            "custom_components.unraid_management_agent.coordinator.UnraidWebSocketClient",
            new=mock_ws_class,
        ),
    ):
        assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)
    ts = diagnostics["coordinator_data"]["containers"][0]["tailscale"]
    assert ts["primary_routes"] == REDACTED
    assert ts["exit_node_status"]["id"] == REDACTED
    assert ts["exit_node_status"]["tailscale_ips"] == REDACTED
    assert ts["exit_node_status"]["online"] is True
    assert (
        diagnostics["coordinator_data"]["system_boot"]["candidate_drives"][0]["id"]
        == REDACTED
    )
    assert (
        diagnostics["coordinator_data"]["assignable_disks"]["disks"][0]["id"]
        == REDACTED
    )

    rendered = json.dumps(diagnostics, default=str)
    assert "192.168.50.0/24" not in rendered
    assert "nSecretExitNode123" not in rendered
    assert "S5GXNF0R123456" not in rendered
    assert "WD-CA123456" not in rendered
