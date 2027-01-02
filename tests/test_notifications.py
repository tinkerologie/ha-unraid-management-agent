"""Tests for notification client parity, Home Assistant service actions, and attributes."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.const import ATTR_CONFIG_ENTRY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

from custom_components.unraid_management_agent.api import (
    NotificationBatchItemResult,
    NotificationBatchResponse,
    NotificationBulkResponse,
    NotificationCounts,
    NotificationCreateResponse,
    NotificationOverview,
    NotificationsResponse,
    UnraidForbiddenError,
    UnraidValidationError,
)
from custom_components.unraid_management_agent.const import DOMAIN
from custom_components.unraid_management_agent.coordinator import UnraidData
from custom_components.unraid_management_agent.sensor import _get_notifications_attrs
from tests.producer_contract import request
from tests.test_read_only import _entry


async def test_create_notification_legacy_bare_notification_payload() -> None:
    """Older agents returning a bare Notification object on HTTP 200 still decode cleanly."""
    legacy_body = json.dumps(
        {
            "id": "legacy_1.notify",
            "subject": "Backup Complete",
            "description": "Nightly backup finished",
            "importance": "normal",
            "timestamp": "2026-01-01T00:00:00Z",
        }
    ).encode()
    result = await request(
        "notifications-create-deduplicated",
        "create_notification",
        "Backup Complete",
        "Nightly backup finished",
        "normal",
        body=legacy_body,
        expected_json={
            "title": "Backup Complete",
            "subject": "Backup Complete",
            "description": "Nightly backup finished",
            "importance": "normal",
        },
    )
    assert isinstance(result, NotificationCreateResponse)
    assert result.created is True
    assert result.deduplicated is False
    assert result.id == "legacy_1.notify"
    assert result.subject == "Backup Complete"
    assert result.description == "Nightly backup finished"


async def test_archive_all_notifications_legacy_action_response_payload() -> None:
    """Older agents returning only a message on archive_all still decode cleanly."""
    legacy_body = json.dumps(
        {"success": True, "message": "All notifications archived"}
    ).encode()
    result = await request(
        "notifications-archive-all",
        "archive_all_notifications",
        kwargs={"importance": "info"},
        body=legacy_body,
    )
    assert isinstance(result, NotificationBulkResponse)
    assert result.message == "All notifications archived"
    assert result.affected_count == 0
    assert result.skipped_count == 0
    assert result.overview is None


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_create_notification_created_and_deduplicated(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """create_notification service forwards fields, refreshes, and returns optional response."""
    entry = _entry(hass, read_only=False)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    coordinator = entry.runtime_data.coordinator
    coordinator.async_request_refresh = AsyncMock()
    coordinator.client.create_notification = AsyncMock(
        return_value=NotificationCreateResponse(
            created=True,
            deduplicated=False,
            id="Disk_Alert_1767225600.notify",
            message="Notification created successfully",
        )
    )

    response = await hass.services.async_call(
        DOMAIN,
        "create_notification",
        {
            ATTR_CONFIG_ENTRY_ID: entry.entry_id,
            "subject": "Disk 1",
            "message": "High temperature",
            "importance": "alert",
            "title": "Disk Alert",
            "link": "/Main",
            "if_unique": True,
        },
        blocking=True,
        return_response=True,
    )

    coordinator.client.create_notification.assert_awaited_once_with(
        subject="Disk 1",
        message="High temperature",
        importance="alert",
        title="Disk Alert",
        link="/Main",
        if_unique=True,
    )
    coordinator.async_request_refresh.assert_awaited_once()
    assert response == {
        "created": True,
        "deduplicated": False,
        "id": "Disk_Alert_1767225600.notify",
        "existing_id": None,
        "message": "Notification created successfully",
    }

    # Deduplicated 200 OK response
    coordinator.client.create_notification = AsyncMock(
        return_value=NotificationCreateResponse(
            created=False,
            deduplicated=True,
            existing_id="Disk_Alert_1767225600.notify",
            message="Duplicate unread notification already exists",
        )
    )
    dedup = await hass.services.async_call(
        DOMAIN,
        "create_notification",
        {
            "subject": "Disk 1",
            "message": "High temperature",
            "if_unique": True,
        },
        blocking=True,
        return_response=True,
    )
    assert dedup is not None
    assert dedup["created"] is False
    assert dedup["deduplicated"] is True
    assert dedup["existing_id"] == "Disk_Alert_1767225600.notify"


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_create_notification_validation_and_errors(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """create_notification validates blank subject and surfaces 403/400 cleanly."""
    entry = _entry(hass, read_only=False)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data.coordinator

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "create_notification",
            {"subject": "   ", "message": "Body"},
            blocking=True,
        )
    assert err.value.translation_key == "invalid_notification_input"

    coordinator.client.create_notification = AsyncMock(
        side_effect=UnraidForbiddenError(
            "Forbidden: insufficient token permissions", status_code=403
        )
    )
    with pytest.raises(HomeAssistantError) as forbidden:
        await hass.services.async_call(
            DOMAIN,
            "create_notification",
            {"subject": "Test", "message": "Body"},
            blocking=True,
        )
    assert forbidden.value.translation_key == "insufficient_permissions"

    coordinator.client.create_notification = AsyncMock(
        side_effect=UnraidValidationError("Title is required", status_code=400)
    )
    with pytest.raises(ServiceValidationError) as validation:
        await hass.services.async_call(
            DOMAIN,
            "create_notification",
            {"subject": "Test", "message": "Body"},
            blocking=True,
        )
    assert validation.value.translation_key == "invalid_service_input"


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_archive_notifications_bulk_importance_and_batch(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """archive_notifications routes to all, importance-filtered, or batch endpoints."""
    entry = _entry(hass, read_only=False)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data.coordinator
    coordinator.async_request_refresh = AsyncMock()

    coordinator.client.archive_all_notifications = AsyncMock(
        return_value=NotificationBulkResponse(
            message="All notifications archived successfully",
            affected_count=3,
            skipped_count=0,
        )
    )
    res_all = await hass.services.async_call(
        DOMAIN, "archive_notifications", {}, blocking=True, return_response=True
    )
    coordinator.client.archive_all_notifications.assert_awaited_once_with(
        importance=None
    )
    assert res_all == {
        "message": "All notifications archived successfully",
        "affected_count": 3,
        "skipped_count": 0,
    }

    coordinator.client.archive_all_notifications.reset_mock()
    await hass.services.async_call(
        DOMAIN,
        "archive_notifications",
        {"importance": "info"},
        blocking=True,
    )
    coordinator.client.archive_all_notifications.assert_awaited_once_with(
        importance="info"
    )

    coordinator.client.archive_notifications_batch = AsyncMock(
        return_value=NotificationBatchResponse(
            succeeded=1,
            failed=1,
            skipped=0,
            results=[
                NotificationBatchItemResult(
                    id="sample_unread.notify", status="succeeded"
                ),
                NotificationBatchItemResult(
                    id="missing.notify",
                    status="failed",
                    message="notification not found",
                ),
            ],
        )
    )
    res_batch = await hass.services.async_call(
        DOMAIN,
        "archive_notifications",
        {"notification_ids": ["sample_unread.notify", "missing.notify"]},
        blocking=True,
        return_response=True,
    )
    coordinator.client.archive_notifications_batch.assert_awaited_once_with(
        ["sample_unread.notify", "missing.notify"]
    )
    assert res_batch == {
        "succeeded": 1,
        "failed": 1,
        "skipped": 0,
        "results": [
            {"id": "sample_unread.notify", "status": "succeeded", "message": None},
            {
                "id": "missing.notify",
                "status": "failed",
                "message": "notification not found",
            },
        ],
    }
    assert coordinator.async_request_refresh.await_count == 3


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_archive_and_unarchive_validation_conflicts(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Reject mutually exclusive filters and empty or invalid notification_ids."""
    entry = _entry(hass, read_only=False)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    for service in ("archive_notifications", "unarchive_notifications"):
        with pytest.raises(ServiceValidationError) as conflict:
            await hass.services.async_call(
                DOMAIN,
                service,
                {"importance": "warning", "notification_ids": ["a.notify"]},
                blocking=True,
            )
        assert conflict.value.translation_key == "notification_filter_conflict"

        with pytest.raises(ServiceValidationError) as empty:
            await hass.services.async_call(
                DOMAIN,
                service,
                {"notification_ids": []},
                blocking=True,
            )
        assert empty.value.translation_key == "invalid_notification_ids"

        with pytest.raises(ServiceValidationError) as blank:
            await hass.services.async_call(
                DOMAIN,
                service,
                {"notification_ids": ["  "]},
                blocking=True,
            )
        assert blank.value.translation_key == "invalid_notification_ids"


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_unarchive_notifications_bulk_and_batch(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """unarchive_notifications routes to unarchive_all or unarchive_batch and refreshes."""
    entry = _entry(hass, read_only=False)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data.coordinator
    coordinator.async_request_refresh = AsyncMock()

    coordinator.client.unarchive_all_notifications = AsyncMock(
        return_value=NotificationBulkResponse(
            message="Processed 1 notification(s), skipped 1",
            affected_count=1,
            skipped_count=1,
        )
    )
    res_bulk = await hass.services.async_call(
        DOMAIN,
        "unarchive_notifications",
        {"importance": "warning"},
        blocking=True,
        return_response=True,
    )
    coordinator.client.unarchive_all_notifications.assert_awaited_once_with(
        importance="warning"
    )
    assert res_bulk == {
        "message": "Processed 1 notification(s), skipped 1",
        "affected_count": 1,
        "skipped_count": 1,
    }

    coordinator.client.unarchive_notifications_batch = AsyncMock(
        return_value=NotificationBatchResponse(
            succeeded=1,
            failed=1,
            skipped=1,
            results=[
                NotificationBatchItemResult(
                    id="sample_archived.notify", status="succeeded"
                ),
                NotificationBatchItemResult(
                    id="live_copy.notify",
                    status="skipped",
                    message="notification already exists in unread",
                ),
                NotificationBatchItemResult(
                    id="missing.notify",
                    status="failed",
                    message="archived notification not found",
                ),
            ],
        )
    )
    res_batch = await hass.services.async_call(
        DOMAIN,
        "unarchive_notifications",
        {
            "notification_ids": [
                "sample_archived.notify",
                "live_copy.notify",
                "missing.notify",
            ]
        },
        blocking=True,
        return_response=True,
    )
    coordinator.client.unarchive_notifications_batch.assert_awaited_once_with(
        ["sample_archived.notify", "live_copy.notify", "missing.notify"]
    )
    assert res_batch is not None
    assert res_batch["skipped"] == 1
    assert coordinator.async_request_refresh.await_count == 2


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_purge_archived_notifications_and_read_only(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """purge_archived_notifications calls client, refreshes, and obeys read-only mode."""
    writable = _entry(hass, read_only=False, entry_id="writable", host="192.0.2.10")
    readonly = _entry(hass, read_only=True, entry_id="readonly", host="192.0.2.11")
    assert await hass.config_entries.async_setup(writable.entry_id)
    await hass.async_block_till_done()

    coordinator = writable.runtime_data.coordinator
    coordinator.async_request_refresh = AsyncMock()
    coordinator.client.purge_archived_notifications = AsyncMock(
        return_value=NotificationBulkResponse(
            message="Archived notifications purged successfully",
            affected_count=2,
            skipped_count=0,
        )
    )

    res = await hass.services.async_call(
        DOMAIN,
        "purge_archived_notifications",
        {ATTR_CONFIG_ENTRY_ID: writable.entry_id},
        blocking=True,
        return_response=True,
    )
    coordinator.client.purge_archived_notifications.assert_awaited_once_with()
    coordinator.async_request_refresh.assert_awaited_once()
    assert res == {
        "message": "Archived notifications purged successfully",
        "affected_count": 2,
        "skipped_count": 0,
    }

    with pytest.raises(ServiceValidationError) as err:
        await hass.services.async_call(
            DOMAIN,
            "purge_archived_notifications",
            {ATTR_CONFIG_ENTRY_ID: readonly.entry_id},
            blocking=True,
        )
    assert err.value.translation_key == "read_only_mode"


def test_notifications_attrs_includes_archived_count() -> None:
    """Notification sensor attributes expose archived_count from overview."""
    data = UnraidData(
        notifications=NotificationsResponse(
            overview=NotificationOverview(
                unread=NotificationCounts(info=1, warning=1, alert=0, total=2),
                archive=NotificationCounts(info=3, warning=0, alert=1, total=4),
            ),
            notifications=[],
        )
    )
    attrs = _get_notifications_attrs(data)
    assert attrs["unread_count"] == 2
    assert attrs["archived_count"] == 4
    assert attrs["total_count"] == 6


async def test_list_notifications_passes_importance_query_param() -> None:
    """list_notifications forwards optional importance filter as query param."""
    from custom_components.unraid_management_agent.api.client import UnraidClient

    client = UnraidClient("unraid.invalid", session=MagicMock())
    client._request = AsyncMock(  # type: ignore[method-assign]
        return_value={"notifications": [], "overview": {"unread": {"total": 0}}}
    )
    result = await client.list_notifications(importance="alert")
    client._request.assert_awaited_once_with(
        "GET", "/notifications", params={"importance": "alert"}
    )
    assert result.notifications == []
