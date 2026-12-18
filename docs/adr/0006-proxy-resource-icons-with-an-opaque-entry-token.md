# Proxy local resource icons with an opaque entry token

Decision recorded 2026-12-18 (#338, #341, #342).

The Management Agent (from v2026.12.03, its own ADR 0006) publishes `has_local_icon`, `icon_hash` and
`icon_url` for containers and VMs, and serves local raster icons from `/{docker,vm}/{id}/icon` behind its
API token. Browsers cannot send that token, cannot send Home Assistant credentials from an `<img>`
element, and may not reach the Unraid server at all over remote access. The integration therefore serves
local icons from one `HomeAssistantView` at `/api/unraid_management_agent/icon/{entry_id}/{kind}/{resource_id}`,
registered in `async_setup`.

- **Resolution order:** a resource with `has_local_icon` gets the proxy URL with `?token=…` and, when its
  hash is known, `&v=<icon_hash>`. Otherwise an external `icon_url` is used only if it is `http`/`https`
  with a host, a valid port and no credentials, whitespace or control characters. Otherwise there is no
  picture and the entity keeps its MDI icon.
- **Authentication:** the view sets `requires_auth = False` and checks a `secrets.token_urlsafe(32)` token
  held in the entry's runtime data with `hmac.compare_digest`. A new token is made on every setup, so a
  reload or restart invalidates old URLs. Missing or wrong tokens, unknown entry IDs and unloaded entries
  all get the same `401`, so entry IDs cannot be probed. The `401` is returned, not raised: a raised
  `HTTPUnauthorized` counts as a failed login, and open dashboards holding a rotated token would get the
  user's own IP banned.
- **Scope of the proxy:** only resources present in coordinator data with `has_local_icon` reach the
  agent; anything else is a `404` without a request. Resource kinds plug in through a kind-to-source map
  (lookup in coordinator data plus agent fetch); `docker` looks containers up by name, the identity
  container entities already use. `vm` uses one canonical reference per VM: its libvirt UUID when it is
  the 32 lowercase hex the agent publishes (stable across renames, like the VM switch identity),
  otherwise its name. Only that exact reference matches, so a VM has a single URL and cache entry, and a
  name, an upper-case ID or any other spelling is a `404`.
- **Content:** the client and the view both require a raster type (`image/png`, `image/jpeg`,
  `image/webp`, `image/gif`, `image/x-icon`) whose leading bytes match it, at most 2 MiB, read in chunks
  so a larger body is never buffered. SVG is never served on Home Assistant's origin. Responses carry
  `X-Content-Type-Options: nosniff` and `Content-Security-Policy: default-src 'none'`; agent failures and
  rejected payloads become `502` without a body from the agent.
- **Caching:** each entry has an in-memory LRU cache (256 icons, 16 MiB, one-hour TTL) keyed by kind and
  resource, holding the hash it was fetched for; a new hash is a miss. Expired entries revalidate with
  `If-None-Match` and a `304` from the agent keeps the bytes. On a cold cache the browser's own ETag is
  forwarded, so a current browser copy costs the agent a `304`. Responses whose `v` equals the current
  hash and the served ETag are `private, max-age=31536000, immutable`; others are `private, no-cache` with
  an ETag. The cache is cleared on unload and discarded with the runtime data on reload.
- **Entities:** container switches, autostart switches, container update entities and VM switches
  expose the picture, in both default and per-resource device modes; container and VM action buttons
  and telemetry sensors keep their semantic MDI icons. Update entities fall back to Home
  Assistant's default brand icon rather than none, so containers without an icon look as before.
  `entity_picture` is listed in `_unrecorded_attributes` so tokens are not written to recorder history.

## Consequences

The token is visible to anyone who can read entity state, as with camera access tokens; it grants only
icon reads for that entry, and lasts until the next reload or restart. Picture URLs change on every
restart, so dashboards re-download icons once. Diagnostics redact `icon_url`, `icon_token` and
`entity_picture`. External icon URLs are loaded by the browser directly and may fail on HTTPS dashboards
(mixed content) or offline; the dashboard cards handle load failures.

## Evidence

- [Resource icon resolver, cache and proxy view](../../custom_components/unraid_management_agent/resource_icon.py)
- [Raster validation shared with the client](../../custom_components/unraid_management_agent/api/icons.py)
- [Management Agent ADR 0006: local-first resource icons](https://github.com/tinkerologie/unraid-management-agent/blob/main/docs/adr/0006-local-first-resource-icons-with-raster-allowlist.md)
- [Proxy and entity picture tests](../../tests/test_resource_icon.py)
