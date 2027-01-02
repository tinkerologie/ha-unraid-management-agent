"""Fixtures for Unraid Management Agent tests."""

from __future__ import annotations

import asyncio
import logging
import re
from collections.abc import Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Install before importing Home Assistant or the integration: deprecated entity
# properties are reported when a class is defined, before fixtures run.
# Keep these patterns aligned with script/ha_next/import_check.py.
DEPRECATION_REPORT_PATTERNS = (
    re.compile(r"Detected that custom integration 'unraid_management_agent'"),
    re.compile(r"The deprecated .+ was used from unraid_management_agent\b"),
    re.compile(
        r"custom_components\.unraid_management_agent(?:\.\w+)*::[\w.]+ "
        r"provides the deprecated .+, this will stop working in Home Assistant"
    ),
)


class UnraidDeprecationCollector(logging.Handler):
    """Record Home Assistant deprecation reports independently of caplog."""

    def __init__(self) -> None:
        """Start recording with no severity or logger-name filter."""
        super().__init__()
        self.reports: list[str] = []
        self.checked = 0

    def emit(self, record: logging.LogRecord) -> None:
        """Keep the logger name and each matching message."""
        message = record.getMessage()
        if any(pattern.search(message) for pattern in DEPRECATION_REPORT_PATTERNS):
            self.reports.append(f"{record.name}: {message}")


_DEPRECATION_COLLECTOR = UnraidDeprecationCollector()
logging.getLogger().addHandler(_DEPRECATION_COLLECTOR)


from homeassistant.config_entries import ConfigEntry  # noqa: E402
from homeassistant.const import CONF_HOST, CONF_PORT  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402

from custom_components.unraid_management_agent.const import DOMAIN  # noqa: E402
from custom_components.unraid_management_agent.coordinator import (  # noqa: E402
    UnraidData,
)

from .const import (  # noqa: E402
    MOCK_CONFIG,
    MOCK_OPTIONS,
    mock_array_status,
    mock_collectors_status,
    mock_containers,
    mock_disks,
    mock_gpu_list,
    mock_network_interfaces,
    mock_shares,
    mock_system_info,
    mock_unassigned_info,
    mock_ups_info,
    mock_vms,
    mock_zfs_pools,
)


def pytest_collection_finish(session: pytest.Session) -> None:
    """Fail collection for reports emitted by import-time class definitions."""
    if _DEPRECATION_COLLECTOR.reports:
        pytest.exit(
            "Home Assistant deprecation reports during collection:\n"
            + "\n".join(_DEPRECATION_COLLECTOR.reports),
            returncode=pytest.ExitCode.TESTS_FAILED,
        )


@pytest.fixture(autouse=True)
def deprecation_report_guard() -> Generator[None]:
    """
    Fail after test and hass cleanup when Home Assistant reports deprecations.

    Higher-scoped fixture teardown between tests is reported on the next test.
    Reports after the last test teardown are not checked. Python warning filters,
    rather than this guard, cover Python DeprecationWarning.
    """
    yield
    collector = _DEPRECATION_COLLECTOR
    new_reports = collector.reports[collector.checked :]
    collector.checked = len(collector.reports)
    if new_reports:
        pytest.fail("Home Assistant deprecation reports:\n" + "\n".join(new_reports))


def pytest_unconfigure(config: pytest.Config) -> None:
    """Remove the recording handler when this pytest session ends."""
    logging.getLogger().removeHandler(_DEPRECATION_COLLECTOR)


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Override async_setup_entry."""
    mock_setup_entry = AsyncMock(return_value=True)
    with patch(
        "custom_components.unraid_management_agent.async_setup_entry",
        new=mock_setup_entry,
    ):
        yield mock_setup_entry


@pytest.fixture
def mock_async_unraid_client() -> Generator[MagicMock]:
    """Mock the vendored UnraidClient used by the integration."""
    with patch(
        "custom_components.unraid_management_agent.UnraidClient",
        autospec=True,
    ) as mock_client_class:
        client = mock_client_class.return_value

        # Context manager support
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=None)

        # Mock all API methods - these return Pydantic models
        client.health_check = AsyncMock(return_value=True)
        client.get_auth_me = AsyncMock(return_value=None)
        client.get_system_info = AsyncMock(return_value=mock_system_info())
        client.get_array_status = AsyncMock(return_value=mock_array_status())
        client.list_disks = AsyncMock(return_value=mock_disks())
        client.list_assignable_disks = AsyncMock(return_value=None)
        client.list_containers = AsyncMock(return_value=mock_containers())
        client.list_vms = AsyncMock(return_value=mock_vms())
        client.get_ups_info = AsyncMock(return_value=mock_ups_info())
        client.list_gpus = AsyncMock(return_value=mock_gpu_list())
        client.list_network_interfaces = AsyncMock(
            return_value=mock_network_interfaces()
        )
        client.list_shares = AsyncMock(return_value=mock_shares())
        client.list_notifications = AsyncMock(return_value=[])
        client.get_notification_overview = AsyncMock(return_value=None)
        client.list_user_scripts = AsyncMock(return_value=[])
        client.list_zfs_pools = AsyncMock(return_value=mock_zfs_pools())
        client.list_zfs_datasets = AsyncMock(return_value=[])
        client.list_zfs_snapshots = AsyncMock(return_value=[])
        client.get_zfs_arc_stats = AsyncMock(return_value=None)
        client.get_collectors_status = AsyncMock(return_value=mock_collectors_status())

        # Additional vendored API methods used by the integration
        client.get_disk_settings = AsyncMock(return_value=None)
        client.get_mover_settings = AsyncMock(return_value=None)
        client.get_parity_schedule = AsyncMock(return_value=None)
        client.get_parity_history = AsyncMock(return_value=None)
        client.get_flash_info = AsyncMock(return_value=None)
        client.get_system_boot = AsyncMock(return_value=None)
        client.list_plugins = AsyncMock(return_value=None)
        client.get_update_status = AsyncMock(return_value=None)
        client.get_docker_settings = AsyncMock(return_value=None)
        client.get_vm_settings = AsyncMock(return_value=None)
        client.get_registration_info = AsyncMock(return_value=None)
        client.get_network_services = AsyncMock(return_value=None)
        client.list_services = AsyncMock(return_value=None)
        client.get_unassigned_info = AsyncMock(return_value=mock_unassigned_info())
        client.get_fan_status = AsyncMock(return_value=None)
        client.get_storage_topology = AsyncMock(return_value=None)
        client.get_nut_info = AsyncMock(return_value=None)
        client.get_network_cards = AsyncMock(return_value=None)
        client.get_vm_guest = AsyncMock(return_value=None)
        client.check_all_container_updates = AsyncMock(return_value=None)
        client.mount_remote_share = AsyncMock(return_value=None)
        client.unmount_remote_share = AsyncMock(return_value=None)
        # Alerting engine: no data by default, as with agents without it
        client.list_alert_rules = AsyncMock(return_value=None)
        client.get_alerts_status = AsyncMock(return_value=None)

        # Mock control methods
        client.start_array = AsyncMock(return_value=True)
        client.stop_array = AsyncMock(return_value=True)
        client.start_parity_check = AsyncMock(return_value=True)
        client.stop_parity_check = AsyncMock(return_value=True)
        client.pause_parity_check = AsyncMock(return_value=True)
        client.resume_parity_check = AsyncMock(return_value=True)
        client.start_container = AsyncMock(return_value=True)
        client.stop_container = AsyncMock(return_value=True)
        client.restart_container = AsyncMock(return_value=True)
        client.pause_container = AsyncMock(return_value=True)
        client.unpause_container = AsyncMock(return_value=True)
        client.start_vm = AsyncMock(return_value=True)
        client.stop_vm = AsyncMock(return_value=True)
        client.restart_vm = AsyncMock(return_value=True)
        client.pause_vm = AsyncMock(return_value=True)
        client.resume_vm = AsyncMock(return_value=True)
        client.hibernate_vm = AsyncMock(return_value=True)
        client.force_stop_vm = AsyncMock(return_value=True)
        client.execute_user_script = AsyncMock(return_value=True)
        client.shutdown_system = AsyncMock(return_value=True)
        client.reboot_system = AsyncMock(return_value=True)
        client.backup_flash_drive = AsyncMock(return_value=None)

        # Mock cleanup
        client.close = AsyncMock()

        # Store host/port for WebSocket client
        client.host = MOCK_CONFIG[CONF_HOST]
        client.port = MOCK_CONFIG[CONF_PORT]
        client.api_token = None

        yield client


@pytest.fixture
def mock_websocket_client() -> Generator[MagicMock]:
    """Mock the vendored UnraidWebSocketClient used by the integration."""
    with patch(
        "custom_components.unraid_management_agent.UnraidWebSocketClient",
        autospec=True,
    ) as mock_ws_class:
        ws_client = mock_ws_class.return_value
        ws_client.start = AsyncMock()
        ws_client.stop = AsyncMock()
        ws_client.is_connected = False
        ws_client.subscribed_topics = None
        yield ws_client


@pytest.fixture
def mock_unraid_client_class(
    mock_async_unraid_client: MagicMock,
) -> Generator[MagicMock]:
    """Patch UnraidClient to return the mocked client instance."""
    mock_class = MagicMock(return_value=mock_async_unraid_client)
    with patch(
        "custom_components.unraid_management_agent.UnraidClient",
        new=mock_class,
    ):
        yield mock_class


@pytest.fixture
def mock_unraid_websocket_client_class(
    mock_websocket_client: MagicMock,
) -> Generator[MagicMock]:
    """
    Patch UnraidWebSocketClient in every module that imports it directly.

    The coordinator imports UnraidWebSocketClient from .api.websocket (not from
    the package __init__), so we must patch both locations to prevent real
    socket connections during tests.
    """
    mock_class = MagicMock(return_value=mock_websocket_client)
    with (
        patch(
            "custom_components.unraid_management_agent.UnraidWebSocketClient",
            new=mock_class,
        ),
        patch(
            "custom_components.unraid_management_agent.coordinator.UnraidWebSocketClient",
            new=mock_class,
        ),
    ):
        yield mock_class


@pytest.fixture
async def mock_config_entry(hass: HomeAssistant) -> ConfigEntry:
    """Create a mock config entry."""
    entry = (
        hass.config_entries.async_entries(DOMAIN)[0]
        if hass.config_entries.async_entries(DOMAIN)
        else None
    )

    if not entry:
        from pytest_homeassistant.common import MockConfigEntry

        entry = MockConfigEntry(
            domain=DOMAIN,
            title="Unraid (unraid-test)",
            data=MOCK_CONFIG,
            options=MOCK_OPTIONS,
            unique_id=f"{MOCK_CONFIG[CONF_HOST]}:{MOCK_CONFIG[CONF_PORT]}",
            entry_id="test_entry_id",
        )
        entry.add_to_hass(hass)

    return entry


@pytest.fixture
def mock_unraid_data() -> UnraidData:
    """Create mock UnraidData with Pydantic models."""
    return UnraidData(
        system=mock_system_info(),
        array=mock_array_status(),
        disks=mock_disks(),
        containers=mock_containers(),
        vms=mock_vms(),
        ups=mock_ups_info(),
        gpu=mock_gpu_list(),
        network=mock_network_interfaces(),
        shares=mock_shares(),
        notifications=[],
        user_scripts=[],
        zfs_pools=mock_zfs_pools(),
        zfs_datasets=[],
        zfs_snapshots=[],
        zfs_arc=None,
        collectors=mock_collectors_status(),
    )


@pytest.fixture
def mock_coordinator(
    hass: HomeAssistant, mock_async_unraid_client, mock_unraid_data
) -> Generator[MagicMock]:
    """Mock UnraidDataUpdateCoordinator."""
    with patch(
        "custom_components.unraid_management_agent.UnraidDataUpdateCoordinator",
        autospec=True,
    ) as mock_coordinator_class:
        coordinator = mock_coordinator_class.return_value
        coordinator.hass = hass
        coordinator.client = mock_async_unraid_client
        coordinator.data = mock_unraid_data
        coordinator.last_update_success = True
        coordinator.auth_me = None
        coordinator.is_token_read_only = False
        coordinator.async_config_entry_first_refresh = AsyncMock()
        coordinator.async_request_refresh = AsyncMock()
        coordinator.async_start_websocket = AsyncMock()
        coordinator.async_stop_websocket = AsyncMock()

        # Add is_collector_enabled method - defaults to True for all collectors in tests
        def _is_collector_enabled(collector_name: str) -> bool:
            """Check if a collector is enabled (default all enabled in tests)."""
            if not coordinator.data or not coordinator.data.collectors:
                return True
            collectors = coordinator.data.collectors.collectors or []
            for c in collectors:
                if getattr(c, "name", "") == collector_name:
                    return getattr(c, "enabled", True)
            return True

        coordinator.is_collector_enabled = _is_collector_enabled

        yield coordinator


@pytest.fixture(autouse=True)
def _prevent_real_coordinator_websocket() -> Generator[MagicMock]:
    """
    Prevent real WebSocket connections from coordinator's direct import.

    coordinator.py imports UnraidWebSocketClient from .api.websocket directly,
    so patching only the package __init__ namespace leaves the coordinator free
    to open real sockets.  This autouse fixture covers that import path for
    every test, regardless of which other fixtures are active.

    Tests that use mock_unraid_websocket_client_class will override this mock
    with their own more-specific one (last patch wins inside nested context managers).
    """
    mock_ws_cls = MagicMock()
    mock_ws_instance = MagicMock()
    mock_ws_instance.start = AsyncMock(side_effect=asyncio.CancelledError)
    mock_ws_instance.stop = AsyncMock()
    mock_ws_instance.is_connected = False
    mock_ws_cls.return_value = mock_ws_instance
    with patch(
        "custom_components.unraid_management_agent.coordinator.UnraidWebSocketClient",
        new=mock_ws_cls,
    ):
        yield mock_ws_cls
