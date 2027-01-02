"""Wire contracts consumed by the vendored WebSocket decoder."""

import json

import pytest
from pydantic import ValidationError

from custom_components.unraid_management_agent.api.events import (
    CollectorStateChangeEvent,
    ContainerListUpdateEvent,
    DiskListUpdateEvent,
    DockerNetworksUpdateEvent,
    NotificationsResponseEvent,
    NotificationUpdateEvent,
    NUTStatusUpdateEvent,
    PluginOperationUpdateEvent,
    PluginUpdatesUpdateEvent,
    ShareListUpdateEvent,
    SourceStatusChangedEvent,
    UnknownEvent,
    UPSStatusUpdateEvent,
    VMListUpdateEvent,
    ZFSPoolUpdateEvent,
    parse_event,
)
from tests.producer_contract import assert_values, fixture
from tests.test_producer_contract_rest import (
    DISKS_METADATA,
    DOCKER_CONFIGURATION,
    DOCKER_NETWORKS,
    NOTIFICATIONS,
    NUT,
    UPS,
    VM_ICONS,
    ZFS_LIST,
)

EVENTS = {
    "disks-metadata-event": (DiskListUpdateEvent, DISKS_METADATA),
    "docker-configuration-event": (
        ContainerListUpdateEvent,
        DOCKER_CONFIGURATION,
    ),
    "docker-networks-event": (
        DockerNetworksUpdateEvent,
        DOCKER_NETWORKS,
    ),
    "collector-state-event": (
        CollectorStateChangeEvent,
        {
            "name": "disk",
            "interval_seconds": 30,
            "enabled": False,
            "status": "stopped",
        },
    ),
    "legacy-collector-event": (
        CollectorStateChangeEvent,
        {
            "name": "disk",
            "interval_seconds": 5,
            "last_run": None,
        },
    ),
    "notifications-event": (
        NotificationsResponseEvent,
        NOTIFICATIONS
        | {
            "overview.unread.total": 1,
            "overview.archive.total": 0,
        },
    ),
    "legacy-notification-event": (NotificationUpdateEvent, {"0.subject": "Example"}),
    "nut-event": (NUTStatusUpdateEvent, NUT),
    "legacy-nut-event": (NUTStatusUpdateEvent, NUT),
    "plugin-operation-event": (
        PluginOperationUpdateEvent,
        {
            "id": "plgop_0123456789abcdef",
            "action": "update_all",
            "status": "succeeded",
            "output": ["plugin: updating: sample.plugin.plg"],
            "results.0.name": "sample.plugin",
            "results.0.filename": "sample.plugin.plg",
            "results.0.status": "succeeded",
            "results.0.previous_version": "2026.11.01",
            "results.0.target_version": "2026.11.02",
            "results.1.name": "unraid-management-agent",
            "results.1.status": "skipped",
            "results.1.reason": "protected plugin; update via Unraid's native Plugin Manager",
            "completed_at": "2026-01-01T00:00:05Z",
        },
    ),
    "plugin-updates-event": (
        PluginUpdatesUpdateEvent,
        {
            "total_plugins": 1,
            "total_count": 1,
            "plugins_with_updates": 1,
            "updates_available": 1,
            "plugins.0.name": "sample.plugin",
            "plugins.0.version": "2026.11.01",
            "plugins.0.enabled": True,
            "plugins.0.update_available": True,
            "plugins.0.latest_version": "2026.11.02",
            "plugins.0.update_status": "update_available",
        },
    ),
    "ups-event": (UPSStatusUpdateEvent, UPS),
    "shares-null-event": (ShareListUpdateEvent, []),
    "source-health-event": (
        SourceStatusChangedEvent,
        {
            "subsystem": "shares",
            "state": "degraded",
            "reason": "synthetic incomplete sample",
        },
    ),
    "zfs-pools-event": (ZFSPoolUpdateEvent, ZFS_LIST),
    "mover-event": (
        UnknownEvent,
        {
            "event": "mover_update",
            "data.active": True,
            "data.current_throughput_mbs": 2.5,
            "data.progress_total_bytes": 20000000,
            "data.progress_remaining_bytes": 5000000,
            "data.progress_moved_bytes": 15000000,
            "data.progress_percent": 75,
            "data.throughput_bytes_per_second": 2500000,
            "data.eta_seconds": 2,
            "data.status_source": "native",
        },
    ),
    "vm-icons-event": (VMListUpdateEvent, VM_ICONS),
}


def check_event(case, frame):
    """Validate the expected decoder output for one frame."""
    expected_type, expected = EVENTS[case]
    result = parse_event(frame)
    assert type(result) is expected_type
    if isinstance(expected, list):
        assert result.data == expected
    else:
        assert_values(result.data, expected)
    return result


@pytest.mark.parametrize("case", EVENTS)
def test_event_contract(case):
    """Check the typed payload, including consumer-owned field values."""
    parsed = check_event(case, json.loads(fixture(case)))
    if isinstance(parsed, CollectorStateChangeEvent):
        fields = parsed.data.model_fields_set
        assert "required" not in fields
        assert "error_count" not in fields
        assert ("last_run" in fields) == (case == "legacy-collector-event")


def test_unrecognised_event_keeps_frame_and_null_source_event_is_empty():
    """Keep unknown frames available for diagnostics."""
    frame = {"event": "future_event", "data": {"value": 42}}
    parsed = parse_event(frame)
    assert isinstance(parsed, UnknownEvent)
    assert parsed.data == frame
    assert parse_event({"event": "source_status_changed", "data": None}).data == {}


def test_drift_is_detected():
    """Reject plausible drift even when the decoder accepts the payload."""
    pools = json.loads(fixture("zfs-pools-event"))
    check_event("zfs-pools-event", pools)
    with pytest.raises(AssertionError):
        check_event("zfs-pools-event", {**pools, "data": {}})
    with pytest.raises(ValidationError):
        check_event("zfs-pools-event", {**pools, "data": {"wrong": True}})

    nut = json.loads(fixture("nut-event"))
    check_event("nut-event", nut)
    wrong_topic = {**nut, "event": "ups_status_update"}
    with pytest.raises(ValidationError):
        check_event("nut-event", wrong_topic)
    without_legacy_status = dict(nut["data"])
    without_legacy_status.pop("status")
    with pytest.raises(AssertionError):
        check_event("nut-event", {**wrong_topic, "data": without_legacy_status})


def test_producer_events_keep_snapshot_fields_separate():
    """Apply decoded frames through the same interface as the HA coordinator."""
    from unittest.mock import MagicMock

    from custom_components.unraid_management_agent.api.models import (
        CollectorDetails,
        CollectorStatus,
        NotificationOverview,
        NotificationsResponse,
        UPSInfo,
    )
    from custom_components.unraid_management_agent.telemetry import (
        EventOutcome,
        UnraidData,
        UnraidTelemetryReconciler,
    )

    reconciler = UnraidTelemetryReconciler(MagicMock())
    snapshot = UnraidData(
        ups=UPSInfo(load_percent=25),
        notifications=NotificationsResponse(
            overview=NotificationOverview.model_validate({"unread": {"total": 4}})
        ),
        collectors=CollectorStatus(
            collectors=[
                CollectorDetails(name="disk", required=True, error_count=2),
                CollectorDetails(name="other", status="running", enabled=False),
            ]
        ),
    )

    def apply(case: str) -> EventOutcome:
        return reconciler.apply_event(snapshot, parse_event(json.loads(fixture(case))))

    assert apply("nut-event") is EventOutcome.APPLIED
    assert snapshot.ups.load_percent == 25
    nut = snapshot.nut
    assert apply("ups-event") is EventOutcome.APPLIED
    assert snapshot.nut is nut
    assert snapshot.ups.load_percent == 0
    assert apply("legacy-notification-event") is EventOutcome.APPLIED
    assert snapshot.notifications.overview.unread.total == 4
    assert apply("notifications-event") is EventOutcome.APPLIED
    assert snapshot.notifications.overview.unread.total == 1
    assert apply("collector-state-event") is EventOutcome.APPLIED
    assert snapshot.collectors.enabled_count == 1
    assert snapshot.collectors.collectors[0].required
    assert snapshot.collectors.collectors[0].error_count == 2
    assert snapshot.collectors.collectors[1].name == "other"
    assert apply("source-health-event") is EventOutcome.REFRESH_REQUESTED
    assert snapshot.diagnostics_self_test is None
    assert apply("plugin-operation-event") is EventOutcome.APPLIED
    assert snapshot.plugin_operation is not None
    assert snapshot.plugin_operation.id == "plgop_0123456789abcdef"
    assert snapshot.plugin_operation.status == "succeeded"
    assert apply("plugin-updates-event") is EventOutcome.APPLIED
    assert snapshot.plugins is not None
    assert snapshot.plugins.updates_available == 1
    assert snapshot.plugins.plugins is not None
    assert snapshot.plugins.plugins[0].name == "sample.plugin"
