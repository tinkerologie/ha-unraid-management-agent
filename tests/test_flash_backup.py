"""Tests for flash drive backup client method and Home Assistant service action."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock, Mock

import aiohttp
import probatio
import pytest
import yaml
from aiohttp.helpers import TimerNoop
from homeassistant import config_entries
from homeassistant.const import ATTR_CONFIG_ENTRY_ID, CONF_API_TOKEN
from homeassistant.core import HomeAssistant, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from multidict import CIMultiDict, CIMultiDictProxy
from yarl import URL

from custom_components.unraid_management_agent.api import (
    AuthMeResponse,
    FlashBackupResponse,
    UnraidAPIError,
    UnraidClient,
    UnraidConflictError,
    UnraidForbiddenError,
    UnraidInsufficientStorageError,
    UnraidValidationError,
)
from custom_components.unraid_management_agent.const import DOMAIN
from tests.producer_contract import request
from tests.test_read_only import _entry


async def test_backup_flash_drive_sends_destination_only_when_level_omitted() -> None:
    """Verify default payload omits compression_level and decodes FlashBackupResponse."""
    result = await request(
        "flash-backup-create",
        "backup_flash_drive",
        "/mnt/user/backups/flash",
        expected_json={"destination_dir": "/mnt/user/backups/flash"},
    )
    assert result.success is True
    assert result.filename == "tower-v7-2-0-boot-backup-20260101-000000.zip"
    assert (
        result.path
        == "/mnt/user/backups/flash/tower-v7-2-0-boot-backup-20260101-000000.zip"
    )
    assert result.size_bytes == 177
    assert (
        result.sha256
        == "0000000000000000000000000000000000000000000000000000000000000000"
    )
    assert result.duration_ms == 0
    assert result.timestamp == "2026-01-01T00:00:00Z"


async def test_backup_flash_drive_sends_compression_level_when_provided() -> None:
    """Verify compression_level (including 0) is serialized in the JSON body."""
    result = await request(
        "flash-backup-create",
        "backup_flash_drive",
        "/mnt/user/backups/flash",
        kwargs={"compression_level": 0},
        expected_json={
            "destination_dir": "/mnt/user/backups/flash",
            "compression_level": 0,
        },
    )
    assert result.filename == "tower-v7-2-0-boot-backup-20260101-000000.zip"


async def test_backup_flash_drive_uses_extended_timeout_and_maps_403() -> None:
    """Verify archive creation overrides the default 10s client timeout and maps 403."""
    captured: list[dict[str, Any]] = []

    class _FakeSession:
        closed = False

        @asynccontextmanager
        async def request(
            self,
            *,
            method: str,
            url: str,
            headers: dict[str, str],
            **kwargs: Any,
        ) -> AsyncIterator[aiohttp.ClientResponse]:
            captured.append(
                {
                    "method": method,
                    "url": str(url),
                    "json": kwargs.get("json"),
                    "timeout": kwargs.get("timeout"),
                }
            )
            req_url = URL(url)
            resp = aiohttp.ClientResponse(
                method,
                req_url,
                writer=None,
                continue100=None,
                timer=TimerNoop(),
                request_info=aiohttp.RequestInfo(
                    req_url, method, CIMultiDictProxy(CIMultiDict(headers)), req_url
                ),
                traces=[],
                loop=asyncio.get_running_loop(),
                session=Mock(),
                stream_writer=Mock(),
            )
            resp.status = 403
            resp._headers = CIMultiDictProxy(
                CIMultiDict({"Content-Type": "application/json"})
            )
            resp._body = (
                b'{"success":false,"message":"Flash backup creation requires a '
                b'verified bearer API token"}'
            )
            try:
                yield resp
            finally:
                resp.close()

    client = UnraidClient(
        "unraid.invalid",
        timeout=10,
        session=cast("aiohttp.ClientSession", _FakeSession()),
    )
    with pytest.raises(UnraidForbiddenError, match="verified bearer API token") as err:
        await client.backup_flash_drive("/mnt/user/backups", compression_level=9)

    assert err.value.status_code == 403
    assert len(captured) == 1
    assert captured[0]["method"] == "POST"
    assert captured[0]["url"] == "http://unraid.invalid:8043/api/v1/system/flash/backup"
    assert captured[0]["json"] == {
        "destination_dir": "/mnt/user/backups",
        "compression_level": 9,
    }
    assert isinstance(captured[0]["timeout"], aiohttp.ClientTimeout)
    assert captured[0]["timeout"].total is not None
    assert captured[0]["timeout"].total >= 300.0


def _sample_backup_response(
    *, timestamp: str | None = "2026-01-01T00:00:00Z"
) -> FlashBackupResponse:
    return FlashBackupResponse(
        filename="tower-v7-2-0-boot-backup-20260101-000000.zip",
        path="/mnt/user/backups/flash/tower-v7-2-0-boot-backup-20260101-000000.zip",
        size_bytes=177,
        sha256="0" * 64,
        duration_ms=42,
        timestamp=timestamp,
    )


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_backup_flash_drive_service_returns_optional_response(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Service supports optional response data and works with or without return_response."""
    mock_async_unraid_client.backup_flash_drive = AsyncMock(
        return_value=_sample_backup_response()
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    assert (
        hass.services.supports_response(DOMAIN, "backup_flash_drive")
        is SupportsResponse.OPTIONAL
    )

    # With return_response=True and explicit compression_level
    response = await hass.services.async_call(
        DOMAIN,
        "backup_flash_drive",
        {
            "destination_dir": "/mnt/user/backups/flash",
            "compression_level": 6,
        },
        blocking=True,
        return_response=True,
    )
    mock_async_unraid_client.backup_flash_drive.assert_awaited_once_with(
        "/mnt/user/backups/flash",
        compression_level=6,
    )
    assert response == {
        "filename": "tower-v7-2-0-boot-backup-20260101-000000.zip",
        "path": "/mnt/user/backups/flash/tower-v7-2-0-boot-backup-20260101-000000.zip",
        "size_bytes": 177,
        "sha256": "0" * 64,
        "duration_ms": 42,
        "timestamp": "2026-01-01T00:00:00Z",
    }

    # Without return_response and omitting compression_level
    mock_async_unraid_client.backup_flash_drive.reset_mock()
    no_resp = await hass.services.async_call(
        DOMAIN,
        "backup_flash_drive",
        {"destination_dir": "/mnt/user/backups/flash"},
        blocking=True,
    )
    assert no_resp is None
    mock_async_unraid_client.backup_flash_drive.assert_awaited_once_with(
        "/mnt/user/backups/flash",
        compression_level=None,
    )


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_backup_flash_drive_service_omits_none_timestamp_from_response(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Optional response excludes timestamp key when absent from upstream response."""
    mock_async_unraid_client.backup_flash_drive = AsyncMock(
        return_value=_sample_backup_response(timestamp=None)
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    response = await hass.services.async_call(
        DOMAIN,
        "backup_flash_drive",
        {"destination_dir": "/mnt/user/backups/flash", "compression_level": 0},
        blocking=True,
        return_response=True,
    )
    assert response == {
        "filename": "tower-v7-2-0-boot-backup-20260101-000000.zip",
        "path": "/mnt/user/backups/flash/tower-v7-2-0-boot-backup-20260101-000000.zip",
        "size_bytes": 177,
        "sha256": "0" * 64,
        "duration_ms": 42,
    }


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
@pytest.mark.parametrize(
    "service_data",
    [
        {},
        {"destination_dir": "/mnt/user/backups", "compression_level": -1},
        {"destination_dir": "/mnt/user/backups", "compression_level": 10},
    ],
)
async def test_backup_flash_drive_service_validates_schema(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
    service_data: dict[str, Any],
) -> None:
    """Schema rejects missing destination_dir and out-of-range compression_level."""
    mock_async_unraid_client.backup_flash_drive = AsyncMock()
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(probatio.Invalid):
        await hass.services.async_call(
            DOMAIN,
            "backup_flash_drive",
            service_data,
            blocking=True,
        )
    mock_async_unraid_client.backup_flash_drive.assert_not_awaited()


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_backup_flash_drive_service_targets_selected_server(
    hass: HomeAssistant,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Action routes to the server chosen by config_entry_id and refreshes it."""
    first = _entry(hass, read_only=False, entry_id="first", host="192.0.2.10")
    second = _entry(hass, read_only=False, entry_id="second", host="192.0.2.11")
    assert await hass.config_entries.async_setup(first.entry_id)
    await hass.async_block_till_done()

    c1 = first.runtime_data.coordinator
    c2 = second.runtime_data.coordinator
    for coordinator in (c1, c2):
        coordinator.client = MagicMock()
        coordinator.client.backup_flash_drive = AsyncMock(
            return_value=_sample_backup_response()
        )
        coordinator.async_request_refresh = AsyncMock()

    response = await hass.services.async_call(
        DOMAIN,
        "backup_flash_drive",
        {
            ATTR_CONFIG_ENTRY_ID: "second",
            "destination_dir": "/mnt/user/backups",
            "compression_level": 9,
        },
        blocking=True,
        return_response=True,
    )

    c1.client.backup_flash_drive.assert_not_awaited()
    c1.async_request_refresh.assert_not_awaited()
    c2.client.backup_flash_drive.assert_awaited_once_with(
        "/mnt/user/backups", compression_level=9
    )
    c2.async_request_refresh.assert_awaited_once()
    assert response is not None
    assert response["filename"] == "tower-v7-2-0-boot-backup-20260101-000000.zip"


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_backup_flash_drive_service_enforces_read_only_mode(
    hass: HomeAssistant,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Read-only integration option rejects flash backup before hitting the API."""
    mock_async_unraid_client.backup_flash_drive = AsyncMock()
    entry = _entry(hass, read_only=True, entry_id="ro_entry", host="192.0.2.20")
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "backup_flash_drive",
            {
                ATTR_CONFIG_ENTRY_ID: entry.entry_id,
                "destination_dir": "/mnt/user/backups",
            },
            blocking=True,
        )
    assert err.value.translation_domain == DOMAIN
    assert err.value.translation_key == "read_only_mode"
    mock_async_unraid_client.backup_flash_drive.assert_not_awaited()


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_backup_flash_drive_service_enforces_read_only_token(
    hass: HomeAssistant,
    mock_async_unraid_client: MagicMock,
) -> None:
    """A read_only scoped API token rejects flash backup without calling the API."""
    mock_async_unraid_client.backup_flash_drive = AsyncMock()
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_ro", name="monitor", role="read_only", domains=[], legacy=False
        )
    )
    entry = _entry(hass, read_only=False, entry_id="ro_tok_entry", host="192.0.2.21")
    hass.config_entries.async_update_entry(
        entry, data={**entry.data, CONF_API_TOKEN: "uma_readonly_test_token"}
    )
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN,
            "backup_flash_drive",
            {
                ATTR_CONFIG_ENTRY_ID: entry.entry_id,
                "destination_dir": "/mnt/user/backups",
            },
            blocking=True,
        )
    assert err.value.translation_domain == DOMAIN
    assert err.value.translation_key == "insufficient_permissions"
    mock_async_unraid_client.backup_flash_drive.assert_not_awaited()


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
@pytest.mark.parametrize(
    "case",
    [
        (
            UnraidForbiddenError(
                "Flash backup creation requires a verified bearer API token",
                status_code=403,
            ),
            "/mnt/user/backups",
            HomeAssistantError,
            "flash_backup_forbidden",
            "title",
        ),
        (
            UnraidConflictError(
                "conflict: a flash backup is already in progress",
                status_code=409,
            ),
            "/mnt/user/backups",
            HomeAssistantError,
            "flash_backup_conflict",
            "title",
        ),
        (
            UnraidValidationError(
                "invalid request: destination_dir must not contain path traversal segments",
                status_code=400,
            ),
            "/mnt/user/../../etc",
            ServiceValidationError,
            "flash_backup_invalid_destination",
            "destination_dir",
        ),
        (
            UnraidInsufficientStorageError(
                "insufficient storage: destination has 4096 bytes available",
                status_code=507,
            ),
            "/mnt/user/backups",
            HomeAssistantError,
            "flash_backup_insufficient_storage",
            "destination_dir",
        ),
        (
            UnraidAPIError("Internal flash backup error", status_code=500),
            "/mnt/user/backups",
            HomeAssistantError,
            "flash_backup_failed",
            "none",
        ),
    ],
)
async def test_backup_flash_drive_service_error_mapping(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
    case: tuple[Exception, str, type[HomeAssistantError], str, str],
) -> None:
    """Service maps 400 to ServiceValidationError and 403/409/507/generic to HomeAssistantError."""
    api_error, destination_dir, expected_exc, expected_key, placeholder_kind = case
    mock_async_unraid_client.backup_flash_drive = AsyncMock(side_effect=api_error)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(expected_exc) as err:
        await hass.services.async_call(
            DOMAIN,
            "backup_flash_drive",
            {"destination_dir": destination_dir},
            blocking=True,
            return_response=True,
        )

    assert err.value.translation_domain == DOMAIN
    assert err.value.translation_key == expected_key
    if placeholder_kind == "title":
        assert err.value.translation_placeholders == {"title": mock_config_entry.title}
    elif placeholder_kind == "destination_dir":
        assert err.value.translation_placeholders == {
            "destination_dir": destination_dir
        }
    else:
        assert not err.value.translation_placeholders

    # Never trigger reauthentication for flash backup errors (including 403)
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert not any(
        f["context"]["source"] == config_entries.SOURCE_REAUTH for f in flows
    )


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_backup_flash_drive_service_scrubs_tokens_in_destination_logs(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Embedded uma_* tokens in destination_dir are scrubbed from logs and errors."""
    secret = "uma_SecretFlashToken_1234567890"  # noqa: S105
    mock_async_unraid_client.backup_flash_drive = AsyncMock(
        side_effect=UnraidValidationError("invalid destination", status_code=400)
    )
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    with caplog.at_level("WARNING"), pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "backup_flash_drive",
            {"destination_dir": f"/mnt/user/{secret}"},
            blocking=True,
        )

    assert secret not in caplog.text
    assert secret not in str(err.value.translation_placeholders)


def test_backup_flash_drive_metadata_and_translations_aligned() -> None:
    """Verify services.yaml, strings.json, translations/en.json, and icons.json."""
    root = Path(__file__).parents[1] / "custom_components" / DOMAIN
    services = yaml.safe_load((root / "services.yaml").read_text())
    strings = json.loads((root / "strings.json").read_text())
    translated = json.loads((root / "translations" / "en.json").read_text())
    icons = json.loads((root / "icons.json").read_text())

    assert strings == translated
    svc = services["backup_flash_drive"]
    assert svc["fields"]["destination_dir"]["required"] is True
    assert svc["fields"]["compression_level"]["required"] is False
    assert svc["fields"]["compression_level"]["selector"]["number"]["min"] == 0
    assert svc["fields"]["compression_level"]["selector"]["number"]["max"] == 9
    assert svc["fields"][ATTR_CONFIG_ENTRY_ID]["required"] is False

    for key in (
        "flash_backup_forbidden",
        "flash_backup_conflict",
        "flash_backup_invalid_destination",
        "flash_backup_insufficient_storage",
        "flash_backup_failed",
    ):
        assert key in strings["exceptions"]
        assert strings["exceptions"][key] == translated["exceptions"][key]

    assert "backup_flash_drive" in icons["services"]
