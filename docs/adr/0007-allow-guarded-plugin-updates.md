# Allow guarded updates for non-protected Unraid plugins

Decision recorded 2027-01-02 (#370). Partially supersedes
[ADR 0005](0005-delegate-host-and-plugin-update-installation.md) for non-protected user plugins.

ADR 0005 kept all Unraid plugin update entities display-only because the Management Agent had removed
plugin installation routes. The Management Agent has since introduced verified-credential asynchronous
`.plg` plugin lifecycle management (upstream ADR 0007: `POST /api/v1/plugins/{name}/update`,
`POST /api/v1/plugins/update-all`, `GET /api/v1/plugins/operations[/{id}]`, and real-time
`plugin_operation_update` and `plugin_updates_update` WebSocket events) with server-side self-protection
and serialized execution.

`UnraidPluginUpdate` advertises `UpdateEntityFeature.INSTALL | UpdateEntityFeature.PROGRESS` **only**
when all three guardrails hold simultaneously:

1. **Integration read-only mode is off.**
2. **The plugin is not a protected plugin** (`unRAIDServer`, `unRAIDServer-`, `dynamix`, or
   `unraid-management-agent`, matched case-insensitively with or without a `.plg` suffix).
3. **A bearer API token is configured and `/api/v1/auth/me` confirms `role == "admin"`.** Servers running
   older pre-RBAC agents (`404` on `/auth/me`), unauthenticated servers, `read_only` tokens, and
   domain-scoped `operator` tokens remain safely display-only.

`UnraidOSUpdate` and protected plugins remain strictly display-only and must still be updated through
Unraid's native web interface and Plugin Manager.

Because Home Assistant clears `in_progress` as soon as `async_install()` returns,
`UnraidPluginUpdate.async_install()` does not return immediately on `202 Accepted`. Instead, it awaits
terminal operation status (`succeeded`, `failed`, or `cancelled`) via `plugin_operation_update` WebSocket
events with a `GET /api/v1/plugins/operations/{id}` polling fallback up to a bounded 5-minute timeout,
raising a translated `HomeAssistantError` on failure, cancellation, conflict, insufficient permissions,
or timeout, and requesting a coordinator refresh on success.

Batch plugin updates are exposed through the `unraid_management_agent.plugins_update_all` service action
(with `config_entry_id` targeting and `SupportsResponse.OPTIONAL`), which returns immediately with
`status` (`"up_to_date"` on `200 OK` or `"started"` on `202 Accepted`), `operation_id`, and `message` so
automations do not block during long batches. Arbitrary `.plg` URL installation (`install_plugin`),
plugin removal (`remove_plugin`), and operation cancellation (`cancel_plugin_operation`) remain
vendored-client methods only and are intentionally not exposed as Home Assistant services or entities.

## Consequences

- Non-protected plugin updates can be applied directly from Home Assistant when backed by a verified
  admin bearer token while read-only mode is off.
- Older Management Agent builds, unauthenticated instances, non-admin tokens, protected plugins, and
  Unraid OS updates degrade cleanly to display-only without extra user configuration.
- Long-running plugin updates report accurate progress and surface terminal failures directly in the
  Home Assistant update flow.
- Arbitrary remote `.plg` installation and plugin removal remain outside Home Assistant automations.

## Evidence

- [Update-platform installability gate and async operation tracking](../../custom_components/unraid_management_agent/update.py)
- [Batch plugin update service registration](../../custom_components/unraid_management_agent/__init__.py)
- [Vendored plugin lifecycle client methods](../../custom_components/unraid_management_agent/api/client.py)
- [Previous host and plugin update decision (ADR 0005)](0005-delegate-host-and-plugin-update-installation.md)
