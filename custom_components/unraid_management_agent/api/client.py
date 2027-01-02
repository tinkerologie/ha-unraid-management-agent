"""Async client for the Unraid Management Agent API using aiohttp."""

from __future__ import annotations

import asyncio
import logging
import re
from typing import TYPE_CHECKING, Any, Final
from urllib.parse import quote, urljoin

from .exceptions import (
    UnraidAPIError,
    UnraidAuthenticationError,
    UnraidConflictError,
    UnraidConnectionError,
    UnraidDynamicCollectionModeError,
    UnraidForbiddenError,
    UnraidInsufficientStorageError,
    UnraidNotFoundError,
    UnraidRateLimitError,
    UnraidTimeoutError,
    UnraidValidationError,
    redact_uma_tokens,
)
from .icons import (
    INVALID_ICON,
    MAX_RESOURCE_ICON_BYTES,
    valid_icon_hash,
    validate_resource_icon,
)
from .models import (
    ActionResponse,
    AlertHistoryResponse,
    AlertRule,
    AlertsStatusResponse,
    AlertStatus,
    ArraySlotAssignmentResponse,
    ArraySlotAssignRequest,
    ArraySlotUnassignRequest,
    ArrayStatus,
    AssignableDiskList,
    AuthMeResponse,
    BaseboardInfo,
    BIOSInfo,
    CollectorInfo,
    CollectorStatus,
    ContainerBulkUpdateResult,
    ContainerInfo,
    ContainerLogs,
    ContainerNetworkAttachResult,
    ContainerSizeInfo,
    ContainerUpdateInfo,
    ContainerUpdateResult,
    ContainerUpdatesResult,
    CPUCacheInfo,
    CPUHardwareInfo,
    CreateTokenResponse,
    DiagnosticsSelfTestResponse,
    DiskInfo,
    DiskSettings,
    DockerAutostartEntry,
    DockerAutostartOrderResult,
    DockerNetworkList,
    DockerPortConflict,
    DockerSettings,
    FanControlStatus,
    FlashBackupResponse,
    FlashDriveInfo,
    GPUInfo,
    HardwareFullInfo,
    HealthCheck,
    HealthCheckHistoryResponse,
    HealthChecksStatusResponse,
    HealthCheckStatus,
    HealthStatus,
    LogContent,
    LogList,
    MemoryArrayInfo,
    MemoryDeviceInfo,
    MoverSettings,
    MQTTPublishResponse,
    MQTTStatus,
    MQTTTestResponse,
    NetworkAccessUrls,
    NetworkConfig,
    NetworkInterface,
    NetworkServicesStatus,
    NICList,
    Notification,
    NotificationBatchResponse,
    NotificationBulkResponse,
    NotificationCreateResponse,
    NotificationOverview,
    NotificationsResponse,
    NUTInfo,
    ParityHistory,
    ParitySchedule,
    PCIDeviceList,
    PluginList,
    PluginOperation,
    PluginOperationAccepted,
    PluginOperationList,
    PluginUpdatesResult,
    ProcessList,
    RegistrationInfo,
    RemoteSharesResponse,
    ResourceIcon,
    RevokeTokenResponse,
    ServiceStatus,
    ShareConfig,
    ShareInfo,
    SSHSettings,
    StorageTopology,
    SystemBootInfo,
    SystemInfo,
    SystemServiceList,
    SystemSettings,
    SystemTimeSettings,
    TimezoneList,
    TokenListResponse,
    UnassignedDevicesResponse,
    UnassignedInfo,
    UpdateStatus,
    UPSConfig,
    UPSInfo,
    USBDeviceList,
    UserScript,
    UserScriptExecuteResponse,
    VMGuestInfo,
    VMInfo,
    VMSettings,
    VMSnapshotList,
    WarningsAndAlertsResponse,
    ZFSArcStats,
    ZFSDataset,
    ZFSPool,
    ZFSSnapshot,
)

if TYPE_CHECKING:
    import aiohttp

_LOGGER = logging.getLogger(__name__)
_ARRAY_SLOT_PATTERN: Final = re.compile(r"^[A-Za-z0-9_-]{1,64}$")

# Rate-limit retry configuration
_MAX_RETRIES: int = 3
_RETRY_BASE_DELAY: float = 1.0  # seconds, doubles each retry
_DEFAULT_CONCURRENCY: int = 10  # max simultaneous API requests
# Container updates download images before returning;
# the agent allows a container update up to 10 minutes.
_UPDATE_TIMEOUT: float = 1200.0  # seconds
# Flash drive backups archive /boot and compute SHA-256 on USB storage.
_FLASH_BACKUP_TIMEOUT: float = 300.0  # seconds
_ICON_CHUNK_BYTES: Final = 64 * 1024
_TOKEN_ID_RE: Final = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


class _UnsetType:
    """Sentinel type indicating an omitted tri-state update parameter."""

    def __repr__(self) -> str:
        return "UNSET"


UNSET: Final[_UnsetType] = _UnsetType()


def _unquote_etag(value: str | None) -> str | None:
    """Return an icon ETag without its weak prefix and quotes, if well formed."""
    if not value:
        return None
    return valid_icon_hash(value.strip().removeprefix("W/").strip('"'))


def _safe_path_segment(value: str, label: str) -> str:
    """Validate and URL-encode a single API path segment."""
    if (
        not isinstance(value, str)
        or not value.strip()
        or value.strip() in {".", ".."}
        or any(
            ch in "/\\?#" or ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in value
        )
    ):
        raise UnraidValidationError(f"Invalid {label}: {value!r}")
    return quote(value, safe="")


class UnraidClient:
    """
    Async client for interacting with the Unraid Management Agent API.

    This client uses aiohttp for async HTTP requests and is designed for
    use with Home Assistant and other async applications.

    Args:
        host: The Unraid server hostname or IP address
        port: The API port (default: 8043)
        timeout: Request timeout in seconds (default: 10)
        verify_ssl: Whether to verify SSL certificates (default: True)
        use_https: Whether to use HTTPS instead of HTTP (default: False)
        session: Optional aiohttp.ClientSession for session reuse

    Example:
        >>> async with UnraidClient("192.168.1.100") as client:
        ...     system_info = await client.get_system_info()
        ...     print(system_info.hostname)

        >>> # With existing session
        >>> async with aiohttp.ClientSession() as session:
        ...     client = UnraidClient("192.168.1.100", session=session)
        ...     system_info = await client.get_system_info()

    """

    def __init__(
        self,
        host: str,
        port: int = 8043,
        timeout: int = 10,
        verify_ssl: bool = True,
        use_https: bool = False,
        session: aiohttp.ClientSession | None = None,
        max_concurrency: int = _DEFAULT_CONCURRENCY,
        *,
        api_token: str | None = None,
    ):
        self.host = host
        self.api_token = api_token
        # Sent as "Authorization: Bearer <token>" when the agent has API_TOKEN set
        self._headers: dict[str, str] = (
            {"Authorization": f"Bearer {api_token.strip()}"}
            if api_token and api_token.strip()
            else {}
        )
        self.port = port
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.use_https = use_https
        protocol = "https" if use_https else "http"
        self.base_url = f"{protocol}://{host}:{port}/api/v1"

        self._session: aiohttp.ClientSession | None = session
        self._owns_session = session is None
        self._semaphore = asyncio.Semaphore(max_concurrency)

    async def _ensure_session(self) -> aiohttp.ClientSession:
        """Ensure a session exists, creating one if necessary."""
        if self._session is None or self._session.closed:
            import ssl

            import aiohttp

            # Create SSL context if needed
            ssl_context: ssl.SSLContext | bool = True
            if not self.verify_ssl:
                ssl_context = False

            connector = aiohttp.TCPConnector(ssl=ssl_context)
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self._session = aiohttp.ClientSession(connector=connector, timeout=timeout)
            self._owns_session = True

        return self._session

    async def close(self) -> None:
        """
        Close the client session.

        This releases the connection pool resources. Only closes the session
        if it was created by this client (not provided externally).
        """
        if self._session and self._owns_session:
            await self._session.close()

    async def __aenter__(self) -> UnraidClient:
        """Enter async context manager."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit async context manager."""
        await self.close()

    async def _request(
        self,
        method: str,
        endpoint: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        timeout_seconds: float | None = None,
    ) -> Any:
        """
        Make an async request to the API with rate-limit handling.

        Uses a semaphore to limit concurrent requests and retries on
        HTTP 429 (Too Many Requests) with exponential backoff.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            data: Request body data
            params: Query parameters
            json: JSON body data (alias for data)
            timeout_seconds: Per-request timeout override (defaults to the
                client timeout; also applied to externally provided sessions
                that may have no timeout of their own)

        Returns:
            Response data

        Raises:
            UnraidConnectionError: If unable to connect to the API
            UnraidNotFoundError: If the resource is not found
            UnraidConflictError: If there's a resource conflict
            UnraidValidationError: If request validation fails
            UnraidRateLimitError: If rate limited after all retries exhausted
            UnraidAPIError: For other API errors

        """
        import aiohttp

        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        session = await self._ensure_session()
        # Apply the timeout per request: injected sessions (e.g. Home
        # Assistant's shared session) don't carry this client's timeout, and
        # without one a stalled agent can hang requests for aiohttp's default
        # 5 minutes.
        request_timeout = aiohttp.ClientTimeout(total=timeout_seconds or self.timeout)

        last_err: UnraidRateLimitError | None = None
        for attempt in range(_MAX_RETRIES + 1):
            # backoff_delay is set when a 429 is received and we should retry.
            # The sleep is performed AFTER releasing the semaphore so concurrent
            # requests waiting to acquire the semaphore are not stalled during
            # the backoff wait.
            backoff_delay: float | None = None
            async with self._semaphore:
                try:
                    async with session.request(
                        method=method,
                        url=url,
                        headers=self._headers,
                        json=json if json is not None else data,
                        params=params,
                        timeout=request_timeout,
                    ) as response:
                        # Handle successful responses
                        if response.status in (200, 201, 202):
                            return await response.json()

                        # Handle 429 rate limit - retry with backoff
                        if response.status == 429:
                            retry_after = response.headers.get("Retry-After")
                            delay: float = _RETRY_BASE_DELAY * (2**attempt)
                            if retry_after:
                                try:
                                    delay = float(retry_after)
                                except ValueError:
                                    # Retry-After may be an HTTP-date; fall back to
                                    # exponential backoff when it cannot be parsed as
                                    # a plain number of seconds.
                                    pass
                            last_err = UnraidRateLimitError(
                                retry_after=delay,
                            )
                            if attempt < _MAX_RETRIES:
                                _LOGGER.debug(
                                    "Rate limited on %s, retrying in %.1fs (attempt %d/%d)",
                                    endpoint,
                                    delay,
                                    attempt + 1,
                                    _MAX_RETRIES,
                                )
                                # Mark for backoff sleep outside semaphore scope.
                                backoff_delay = delay
                            else:
                                raise last_err

                        else:
                            # Handle other error responses
                            try:
                                error_data = await response.json()
                                if isinstance(error_data, dict):
                                    error_message = (
                                        error_data.get("message")
                                        or error_data.get("error")
                                        or "Unknown error"
                                    )
                                    error_code = (
                                        error_data.get("error_code")
                                        or error_data.get("code")
                                        or "UNKNOWN_ERROR"
                                    )
                                else:
                                    error_message = (
                                        str(error_data) or f"HTTP {response.status}"
                                    )
                                    error_code = "UNKNOWN_ERROR"
                            except (ValueError, aiohttp.ContentTypeError):  # fmt: skip
                                error_message = (
                                    await response.text() or f"HTTP {response.status}"
                                )
                                error_code = "UNKNOWN_ERROR"

                            error_message = redact_uma_tokens(str(error_message))

                            # Raise specific exceptions based on status code
                            if response.status == 401:
                                raise UnraidAuthenticationError(
                                    error_message,
                                    error_code=error_code,
                                    status_code=response.status,
                                )
                            if response.status == 403:
                                raise UnraidForbiddenError(
                                    error_message,
                                    error_code=error_code,
                                    status_code=403,
                                )
                            if response.status == 404:
                                raise UnraidNotFoundError(
                                    error_message,
                                    error_code=error_code,
                                    status_code=404,
                                )
                            if response.status == 409:
                                raise UnraidConflictError(
                                    error_message,
                                    error_code=error_code,
                                    status_code=409,
                                )
                            if response.status == 400:
                                raise UnraidValidationError(
                                    error_message,
                                    error_code=error_code,
                                    status_code=400,
                                )
                            if response.status == 507:
                                raise UnraidInsufficientStorageError(
                                    error_message,
                                    error_code=error_code,
                                    status_code=507,
                                )
                            raise UnraidAPIError(
                                error_message,
                                error_code=error_code,
                                status_code=response.status,
                            )

                except aiohttp.ClientError as e:
                    raise UnraidConnectionError(
                        redact_uma_tokens(
                            f"Unable to connect to Unraid API at {url}: {e!s}"
                        )
                    ) from e
                except TimeoutError as e:
                    raise UnraidTimeoutError(f"Request to {url} timed out") from e

            # Semaphore released - now sleep so other requests can proceed.
            if backoff_delay is not None:
                await asyncio.sleep(backoff_delay)

        # Should not be reached, but satisfy type checker
        raise last_err or UnraidRateLimitError()

    async def _request_text(self, method: str, endpoint: str) -> str:
        """
        Make an async request expecting text response.

        Args:
            method: HTTP method
            endpoint: API endpoint path

        Returns:
            Response text

        Raises:
            UnraidConnectionError: If unable to connect to the API
            UnraidAPIError: For API errors

        """
        import aiohttp

        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        session = await self._ensure_session()

        try:
            async with self._semaphore:
                async with session.request(
                    method=method, url=url, headers=self._headers
                ) as response:
                    if response.status == 200:
                        text: str = await response.text()
                        return text
                    if response.status == 401:
                        msg = "API token rejected"
                        raise UnraidAuthenticationError(
                            msg, status_code=response.status
                        )

                    error_message = redact_uma_tokens(
                        await response.text() or f"HTTP {response.status}"
                    )
                    if response.status == 403:
                        raise UnraidForbiddenError(
                            error_message,
                            error_code="REQUEST_FAILED",
                            status_code=403,
                        )
                    if response.status == 507:
                        raise UnraidInsufficientStorageError(
                            error_message,
                            error_code="REQUEST_FAILED",
                            status_code=507,
                        )
                    raise UnraidAPIError(
                        error_message,
                        error_code="REQUEST_FAILED",
                        status_code=response.status,
                    )
        except aiohttp.ClientError as e:
            raise UnraidConnectionError(
                f"Unable to connect to Unraid API at {url}: {e!s}"
            ) from e
        except TimeoutError as e:
            raise UnraidTimeoutError(f"Request to {url} timed out") from e

    async def _request_icon(
        self, endpoint: str, etag: str | None = None
    ) -> ResourceIcon | None:
        """
        Fetch a resource icon, reading at most the icon size cap.

        Args:
            endpoint: Icon endpoint path
            etag: Unquoted ETag of a copy the caller already holds

        Returns:
            The validated icon, or None when ``etag`` is still current (304)

        Raises:
            UnraidAuthenticationError: If the API token is rejected
            UnraidNotFoundError: If the resource has no local icon
            UnraidConnectionError: If unable to connect to the API
            UnraidAPIError: For other errors, and with error code
                ``INVALID_ICON`` for non-raster or oversized payloads

        """
        import aiohttp

        url = urljoin(self.base_url + "/", endpoint.lstrip("/"))
        session = await self._ensure_session()
        headers = dict(self._headers)
        if etag:
            headers[aiohttp.hdrs.IF_NONE_MATCH] = f'"{etag}"'

        try:
            async with (
                self._semaphore,
                session.request(
                    method="GET",
                    url=url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response,
            ):
                if response.status == 304:
                    return None
                if response.status == 401:
                    msg = "API token rejected"
                    raise UnraidAuthenticationError(msg, status_code=401)
                if response.status == 404:
                    msg = "Icon not found"
                    raise UnraidNotFoundError(msg, status_code=404)
                if response.status != 200:
                    raise UnraidAPIError(
                        f"HTTP {response.status}",
                        error_code="REQUEST_FAILED",
                        status_code=response.status,
                    )
                declared = response.headers.get(aiohttp.hdrs.CONTENT_LENGTH, "")
                if declared.isdigit() and int(declared) > MAX_RESOURCE_ICON_BYTES:
                    msg = "Icon size is out of bounds"
                    raise UnraidAPIError(msg, error_code=INVALID_ICON)
                body = bytearray()
                async for chunk in response.content.iter_chunked(_ICON_CHUNK_BYTES):
                    body += chunk
                    if len(body) > MAX_RESOURCE_ICON_BYTES:
                        msg = "Icon size is out of bounds"
                        raise UnraidAPIError(msg, error_code=INVALID_ICON)
                content = bytes(body)
                content_type = validate_resource_icon(
                    response.headers.get(aiohttp.hdrs.CONTENT_TYPE), content
                )
                return ResourceIcon(
                    content=content,
                    content_type=content_type,
                    etag=_unquote_etag(response.headers.get(aiohttp.hdrs.ETAG)),
                )
        except aiohttp.ClientError as e:
            raise UnraidConnectionError(
                f"Unable to connect to Unraid API at {url}: {e!s}"
            ) from e
        except TimeoutError as e:
            raise UnraidTimeoutError(f"Request to {url} timed out") from e

    # Health & System endpoints

    async def health_check(self) -> HealthStatus:
        """
        Check API health status.

        Returns:
            Health status response

        Example:
            >>> health = await client.health_check()
            >>> print(health.status)

        """
        data = await self._request("GET", "/health")
        return HealthStatus.model_validate(data)

    async def get_metrics(self) -> str:
        """
        Get Prometheus metrics.

        Returns metrics in Prometheus exposition format for Grafana integration.
        Note: The metrics endpoint is at the server root, not under /api/v1.

        Returns:
            Prometheus metrics as plain text

        Example:
            >>> metrics = await client.get_metrics()
            >>> print(metrics)

        """
        import aiohttp

        protocol = "https" if self.use_https else "http"
        url = f"{protocol}://{self.host}:{self.port}/metrics"
        session = await self._ensure_session()

        try:
            async with session.request(
                method="GET", url=url, headers=self._headers
            ) as response:
                if response.status == 200:
                    text: str = await response.text()
                    return text
                if response.status == 401:
                    msg = "API token rejected"
                    raise UnraidAuthenticationError(msg, status_code=response.status)

                error_message = await response.text() or f"HTTP {response.status}"
                raise UnraidAPIError(
                    error_message,
                    error_code="REQUEST_FAILED",
                    status_code=response.status,
                )
        except aiohttp.ClientError as e:
            raise UnraidConnectionError(
                f"Unable to connect to Unraid metrics at {url}: {e!s}"
            ) from e
        except TimeoutError as e:
            raise UnraidTimeoutError(f"Request to {url} timed out") from e

    async def get_system_info(self) -> SystemInfo:
        """
        Get system information including CPU, memory, and temperatures.

        Returns:
            System information

        Example:
            >>> info = await client.get_system_info()
            >>> print(f"CPU: {info.cpu_usage_percent}%")

        """
        data = await self._request("GET", "/system")
        return SystemInfo.model_validate(data)

    async def get_system_boot(self) -> SystemBootInfo:
        """
        Get current boot device details and Unraid 7.3+ internal boot eligibility.

        Returns:
            System boot and internal-boot eligibility information

        """
        data = await self._request("GET", "/system/boot")
        return SystemBootInfo.model_validate(data)

    async def reboot_system(self) -> ActionResponse:
        """
        Initiate a system reboot.

        WARNING: This will reboot the Unraid server!

        Returns:
            Success response

        Example:
            >>> result = await client.reboot_system()
            >>> print(result.success)

        """
        data = await self._request("POST", "/system/reboot")
        return ActionResponse.model_validate(data)

    async def shutdown_system(self) -> ActionResponse:
        """
        Initiate a system shutdown.

        WARNING: This will shutdown the Unraid server!

        Returns:
            Success response

        Example:
            >>> result = await client.shutdown_system()
            >>> print(result.success)

        """
        data = await self._request("POST", "/system/shutdown")
        return ActionResponse.model_validate(data)

    async def get_flash_info(self) -> FlashDriveInfo:
        """
        Get USB flash boot drive information.

        Returns:
            Flash drive health and usage information

        Example:
            >>> flash = await client.get_flash_info()
            >>> print(f"Flash usage: {flash.usage_percent}%")

        """
        data = await self._request("GET", "/system/flash")
        return FlashDriveInfo.model_validate(data)

    async def backup_flash_drive(
        self,
        destination_dir: str,
        compression_level: int | None = None,
    ) -> FlashBackupResponse:
        """
        Create a ZIP backup archive of the Unraid USB flash drive (/boot).

        Saves the archive atomically inside a validated directory under /mnt/
        on the Unraid server and returns archive metadata including SHA-256.

        Args:
            destination_dir: Existing server directory under /mnt/.
            compression_level: Optional ZIP compression level (0-9).

        Returns:
            Saved flash backup archive metadata.

        """
        payload: dict[str, Any] = {"destination_dir": destination_dir}
        if compression_level is not None:
            payload["compression_level"] = compression_level
        data = await self._request(
            "POST",
            "/system/flash/backup",
            json=payload,
            timeout_seconds=max(float(self.timeout), _FLASH_BACKUP_TIMEOUT),
        )
        return FlashBackupResponse.model_validate(data)

    # Array endpoints

    async def get_array_status(self) -> ArrayStatus:
        """
        Get array status and disk information.

        Returns:
            Array status

        Example:
            >>> status = await client.get_array_status()
            >>> print(status.state)

        """
        data = await self._request("GET", "/array")
        return ArrayStatus.model_validate(data)

    async def start_array(self) -> ActionResponse:
        """
        Start the array.

        Returns:
            Success response

        Raises:
            UnraidConflictError: If the array is already started

        """
        data = await self._request("POST", "/array/start")
        return ActionResponse.model_validate(data)

    async def stop_array(self) -> ActionResponse:
        """
        Stop the array.

        Returns:
            Success response

        Raises:
            UnraidConflictError: If the array is already stopped

        """
        data = await self._request("POST", "/array/stop")
        return ActionResponse.model_validate(data)

    # Note: Parity status is included in ArrayStatus from get_array_status()
    # (fields: parity_check_status, parity_check_progress, parity_valid)

    async def start_parity_check(self, correct: bool = False) -> ActionResponse:
        """
        Start a parity check.

        Args:
            correct: Whether to correct errors (default: False)

        Returns:
            Success response

        """
        params = {"correcting": correct} if correct else None
        data = await self._request("POST", "/array/parity-check/start", params=params)
        return ActionResponse.model_validate(data)

    async def stop_parity_check(self) -> ActionResponse:
        """
        Stop a running parity check.

        Returns:
            Success response

        """
        data = await self._request("POST", "/array/parity-check/stop")
        return ActionResponse.model_validate(data)

    async def pause_parity_check(self) -> ActionResponse:
        """
        Pause a running parity check.

        Returns:
            Success response

        """
        data = await self._request("POST", "/array/parity-check/pause")
        return ActionResponse.model_validate(data)

    async def resume_parity_check(self) -> ActionResponse:
        """
        Resume a paused parity check.

        Returns:
            Success response

        """
        data = await self._request("POST", "/array/parity-check/resume")
        return ActionResponse.model_validate(data)

    async def get_parity_history(self) -> ParityHistory:
        """
        Get parity check history.

        Returns:
            Parity history information

        """
        data = await self._request("GET", "/array/parity-check/history")
        return ParityHistory.model_validate(data)

    async def get_parity_schedule(self) -> ParitySchedule:
        """
        Get parity check schedule configuration.

        Returns:
            Parity schedule settings including mode, timing, and options

        Example:
            >>> schedule = await client.get_parity_schedule()
            >>> print(f"Mode: {schedule.mode}, Correcting: {schedule.correcting}")

        """
        data = await self._request("GET", "/array/parity-check/schedule")
        return ParitySchedule.model_validate(data)

    async def assign_array_slot(
        self,
        slot: str,
        disk_id: str,
        *,
        force: bool = False,
        allow_parity: bool = False,
    ) -> ArraySlotAssignmentResponse:
        """
        Assign a physical drive from live devs.ini to a stopped-array slot.

        Client-only helper (not exposed as a Home Assistant entity or service).
        Requires a verified bearer API token on the Management Agent.

        Args:
            slot: Canonical Unraid array slot name (e.g., ``disk1``, ``parity``).
            disk_id: Assignable disk ID from ``GET /api/v1/disks/assignable``.
            force: Allow replacing an already-occupied array slot.
            allow_parity: Explicit opt-in required for parity/parity2 slots.

        Returns:
            Verified slot assignment response.

        Raises:
            ValueError: If ``slot`` or ``disk_id`` is invalid.
            UnraidForbiddenError: If bearer authentication is missing or read-only.
            UnraidConflictError: If array is started, slot occupied without force,
                or parity slot modified without allow_parity.

        """
        if not isinstance(slot, str) or not _ARRAY_SLOT_PATTERN.fullmatch(slot):
            msg = f"Invalid array slot name: {slot!r}"
            raise ValueError(msg)
        if not isinstance(disk_id, str) or not disk_id.strip():
            msg = "Array slot assignment requires a non-empty disk_id"
            raise ValueError(msg)

        payload = ArraySlotAssignRequest(
            disk_id=disk_id,
            force=force,
            allow_parity=allow_parity,
        ).model_dump(exclude_defaults=True)
        data = await self._request(
            "PUT",
            f"/array/slots/{quote(slot, safe='')}",
            json=payload,
        )
        return ArraySlotAssignmentResponse.model_validate(data)

    async def unassign_array_slot(
        self,
        slot: str,
        *,
        allow_parity: bool = False,
    ) -> ArraySlotAssignmentResponse:
        """
        Clear a canonical stopped-array slot via emhttpd.

        Client-only helper (not exposed as a Home Assistant entity or service).
        Requires a verified bearer API token on the Management Agent.

        Args:
            slot: Canonical Unraid array slot name (e.g., ``disk2``, ``parity2``).
            allow_parity: Explicit opt-in required for parity/parity2 slots.

        Returns:
            Verified cleared slot response.

        Raises:
            ValueError: If ``slot`` is invalid.
            UnraidForbiddenError: If bearer authentication is missing or read-only.
            UnraidConflictError: If array is started or parity slot cleared without
                allow_parity.

        """
        if not isinstance(slot, str) or not _ARRAY_SLOT_PATTERN.fullmatch(slot):
            msg = f"Invalid array slot name: {slot!r}"
            raise ValueError(msg)

        payload = (
            ArraySlotUnassignRequest(allow_parity=allow_parity).model_dump(
                exclude_defaults=True
            )
            or None
        )
        data = await self._request(
            "DELETE",
            f"/array/slots/{quote(slot, safe='')}",
            json=payload,
        )
        return ArraySlotAssignmentResponse.model_validate(data)

    # Disk endpoints

    async def list_disks(self) -> list[DiskInfo]:
        """
        List all disks.

        Returns:
            List of disk information

        """
        data = await self._request("GET", "/disks")
        return [DiskInfo.model_validate(d) for d in data]

    async def list_assignable_disks(self) -> AssignableDiskList:
        """
        List unassigned physical drives reported by Unraid's native devs.ini.

        Works without the Unassigned Devices plugin and enriches entries with
        zero-spin-up kernel metadata from lsblk.

        Returns:
            Assignable disk list envelope

        Raises:
            UnraidNotFoundError: On older agents lacking /disks/assignable (404)
            UnraidAPIError: When devs.ini cannot be read (503) or on server errors

        """
        data = await self._request("GET", "/disks/assignable")
        return AssignableDiskList.model_validate(data)

    async def get_disk(self, disk_id: str) -> DiskInfo:
        """
        Get information about a specific disk.

        Args:
            disk_id: Disk identifier

        Returns:
            Disk information

        Raises:
            UnraidNotFoundError: If the disk is not found

        """
        data = await self._request("GET", f"/disks/{disk_id}")
        return DiskInfo.model_validate(data)

    async def spin_up_disk(self, disk_id: str) -> ActionResponse:
        """
        Spin up a disk.

        Args:
            disk_id: Disk identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/disks/{disk_id}/spinup")
        return ActionResponse.model_validate(data)

    async def spin_down_disk(self, disk_id: str) -> ActionResponse:
        """
        Spin down a disk.

        Args:
            disk_id: Disk identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/disks/{disk_id}/spindown")
        return ActionResponse.model_validate(data)

    # Docker endpoints

    async def list_containers(self) -> list[ContainerInfo]:
        """
        List all Docker containers.

        Returns:
            List of container information

        """
        data = await self._request("GET", "/docker")
        return [ContainerInfo.model_validate(c) for c in data]

    async def get_container(self, container_id: str) -> ContainerInfo:
        """
        Get information about a specific container.

        Args:
            container_id: Container identifier

        Returns:
            Container information

        Raises:
            UnraidNotFoundError: If the container is not found

        """
        data = await self._request("GET", f"/docker/{container_id}")
        return ContainerInfo.model_validate(data)

    async def get_docker_icon(
        self, container_ref: str, *, etag: str | None = None
    ) -> ResourceIcon | None:
        """
        Get a container's local icon (agents from v2026.12.03).

        Args:
            container_ref: Container name (stable across recreation) or ID
            etag: Unquoted ETag (``icon_hash``) of a copy already held

        Returns:
            The raster icon, or None when ``etag`` is still current

        Raises:
            UnraidNotFoundError: If the container has no local icon

        """
        return await self._request_icon(
            f"/docker/{quote(container_ref, safe='')}/icon", etag
        )

    async def start_container(self, container_id: str) -> ActionResponse:
        """
        Start a container.

        Args:
            container_id: Container identifier

        Returns:
            Success response

        Raises:
            UnraidConflictError: If the container is already running

        """
        data = await self._request("POST", f"/docker/{container_id}/start")
        return ActionResponse.model_validate(data)

    async def stop_container(self, container_id: str) -> ActionResponse:
        """
        Stop a container.

        Args:
            container_id: Container identifier

        Returns:
            Success response

        Raises:
            UnraidConflictError: If the container is already stopped

        """
        data = await self._request("POST", f"/docker/{container_id}/stop")
        return ActionResponse.model_validate(data)

    async def restart_container(self, container_id: str) -> ActionResponse:
        """
        Restart a container.

        Args:
            container_id: Container identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/docker/{container_id}/restart")
        return ActionResponse.model_validate(data)

    async def pause_container(self, container_id: str) -> ActionResponse:
        """
        Pause a container.

        Args:
            container_id: Container identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/docker/{container_id}/pause")
        return ActionResponse.model_validate(data)

    async def unpause_container(self, container_id: str) -> ActionResponse:
        """
        Unpause a container.

        Args:
            container_id: Container identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/docker/{container_id}/unpause")
        return ActionResponse.model_validate(data)

    async def remove_container(
        self,
        container_id: str,
        *,
        remove_image: bool = False,
        confirm: bool = True,
    ) -> ActionResponse:
        """
        Remove a container.

        Args:
            container_id: Container identifier
            remove_image: Whether to remove the associated image as well
            confirm: Confirmation flag required by the API

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            f"/docker/{container_id}/remove",
            json={"confirm": confirm, "remove_image": remove_image},
        )
        return ActionResponse.model_validate(data)

    async def list_docker_networks(self) -> DockerNetworkList:
        """
        List Docker networks and their connected container membership.

        Returns:
            Docker network inventory

        """
        data = await self._request("GET", "/docker/networks")
        return DockerNetworkList.model_validate(data)

    async def set_container_autostart(
        self,
        container_id: str,
        enabled: bool,
        *,
        wait_seconds: int | None = None,
        confirm: bool = True,
    ) -> ActionResponse:
        """
        Enable or disable container autostart with optional post-start wait delay.

        Args:
            container_id: Container identifier
            enabled: True to enable autostart, False to disable
            wait_seconds: Optional post-start wait delay in seconds (0..3600).
                When omitted, an existing wait delay is preserved; 0 clears it.
            confirm: Deprecated unused flag retained for backward compatibility.

        Returns:
            Success response

        """
        safe_container_id = _safe_path_segment(container_id, "container_id")
        payload: dict[str, Any] = {"enabled": enabled}
        if wait_seconds is not None:
            if (
                isinstance(wait_seconds, bool)
                or wait_seconds < 0
                or wait_seconds > 3600
            ):
                raise UnraidValidationError(
                    f"wait_seconds must be between 0 and 3600, got {wait_seconds}"
                )
            payload["wait_seconds"] = wait_seconds
        data = await self._request(
            "POST",
            f"/docker/{safe_container_id}/autostart",
            json=payload,
        )
        return ActionResponse.model_validate(data)

    async def set_docker_autostart_order(
        self,
        containers: list[DockerAutostartEntry | dict[str, Any]],
    ) -> DockerAutostartOrderResult:
        """
        Replace Docker autostart ordering and optional per-container wait delays.

        Args:
            containers: Ordered list of container autostart entries.

        Returns:
            Applied autostart order result

        """
        serialized: list[dict[str, Any]] = []
        for entry in containers:
            item = (
                entry.model_dump(exclude_none=True)
                if isinstance(entry, DockerAutostartEntry)
                else dict(entry)
            )
            wait = item.get("wait_seconds")
            if wait is not None and (isinstance(wait, bool) or wait < 0 or wait > 3600):
                raise UnraidValidationError(
                    f"wait_seconds must be between 0 and 3600, got {wait}"
                )
            serialized.append(item)

        data = await self._request(
            "PUT",
            "/docker/autostart",
            json={"containers": serialized},
        )
        inner = (
            data["data"]
            if isinstance(data, dict) and isinstance(data.get("data"), dict)
            else data
        )
        return DockerAutostartOrderResult.model_validate(inner)

    async def attach_container_network(
        self,
        container_id: str,
        network: str,
        *,
        gw_priority: int | None = None,
        confirm: bool = True,
    ) -> ContainerNetworkAttachResult:
        """
        Attach a Docker container to an existing Docker network.

        Args:
            container_id: Container ID or name
            network: Target Docker network name or ID
            gw_priority: Optional gateway priority (nonzero requires Engine API >= 1.48)
            confirm: Explicit confirmation flag required by the API

        Returns:
            Verified network attachment result

        """
        safe_container_id = _safe_path_segment(container_id, "container_id")
        payload: dict[str, Any] = {"network": network, "confirm": confirm}
        if gw_priority is not None:
            payload["gw_priority"] = gw_priority
        data = await self._request(
            "POST",
            f"/docker/{safe_container_id}/networks/attach",
            json=payload,
        )
        inner = (
            data["data"]
            if isinstance(data, dict) and isinstance(data.get("data"), dict)
            else data
        )
        return ContainerNetworkAttachResult.model_validate(inner)

    # VM endpoints

    async def list_vms(self) -> list[VMInfo]:
        """
        List all virtual machines.

        Returns:
            List of VM information

        """
        data = await self._request("GET", "/vm")
        return [VMInfo.model_validate(v) for v in data]

    async def get_vm_guest(self) -> list[VMGuestInfo]:
        """
        Get data read from inside the configured VMs through the guest agent.

        Requires an agent with the vm_guest_agent feature; older agents answer
        404 (UnraidNotFoundError). Readings are null while a VM is off.

        Returns:
            One entry per configured VM (empty when none is configured)

        """
        data = await self._request("GET", "/vm/guest")
        return [VMGuestInfo.model_validate(v) for v in data or []]

    async def get_vm(self, vm_id: str) -> VMInfo:
        """
        Get information about a specific VM.

        Args:
            vm_id: VM identifier

        Returns:
            VM information

        Raises:
            UnraidNotFoundError: If the VM is not found

        """
        data = await self._request("GET", f"/vm/{vm_id}")
        return VMInfo.model_validate(data)

    async def get_vm_icon(
        self, vm_ref: str, *, etag: str | None = None
    ) -> ResourceIcon | None:
        """
        Get a VM's local icon (agents from v2026.12.03).

        Args:
            vm_ref: VM ID (libvirt UUID, stable across renames) or name
            etag: Unquoted ETag (``icon_hash``) of a copy already held

        Returns:
            The raster icon, or None when ``etag`` is still current

        Raises:
            UnraidNotFoundError: If the VM has no local icon

        """
        return await self._request_icon(f"/vm/{quote(vm_ref, safe='')}/icon", etag)

    async def start_vm(self, vm_id: str) -> ActionResponse:
        """
        Start a VM.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        Raises:
            UnraidConflictError: If the VM is already running

        """
        data = await self._request("POST", f"/vm/{vm_id}/start")
        return ActionResponse.model_validate(data)

    async def stop_vm(self, vm_id: str) -> ActionResponse:
        """
        Stop a VM gracefully.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        Raises:
            UnraidConflictError: If the VM is already stopped

        """
        data = await self._request("POST", f"/vm/{vm_id}/stop")
        return ActionResponse.model_validate(data)

    async def restart_vm(self, vm_id: str) -> ActionResponse:
        """
        Restart a VM.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_id}/restart")
        return ActionResponse.model_validate(data)

    async def pause_vm(self, vm_id: str) -> ActionResponse:
        """
        Pause a VM.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_id}/pause")
        return ActionResponse.model_validate(data)

    async def resume_vm(self, vm_id: str) -> ActionResponse:
        """
        Resume a paused VM.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_id}/resume")
        return ActionResponse.model_validate(data)

    async def hibernate_vm(self, vm_id: str) -> ActionResponse:
        """
        Hibernate a VM.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_id}/hibernate")
        return ActionResponse.model_validate(data)

    async def force_stop_vm(self, vm_id: str) -> ActionResponse:
        """
        Force stop a VM.

        Args:
            vm_id: VM identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_id}/force-stop")
        return ActionResponse.model_validate(data)

    async def reset_vm(self, vm_id: str, *, confirm: bool = True) -> ActionResponse:
        """
        Force reset a VM.

        Args:
            vm_id: VM identifier
            confirm: Confirmation flag required by the API

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            f"/vm/{vm_id}/reset",
            json={"confirm": confirm},
        )
        return ActionResponse.model_validate(data)

    async def clear_array_disk_stats(self, *, confirm: bool = True) -> ActionResponse:
        """
        Clear array disk statistics.

        Args:
            confirm: Confirmation flag required by the API

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/array/clear-disk-stats",
            json={"confirm": confirm},
        )
        return ActionResponse.model_validate(data)

    # Share endpoints

    async def list_shares(self) -> list[ShareInfo]:
        """
        List all user shares.

        Returns:
            List of share information

        """
        data = await self._request("GET", "/shares")
        return [ShareInfo.model_validate(s) for s in data]

    async def get_share(self, share_name: str) -> ShareInfo:
        """
        Get information about a specific share.

        Note: The API doesn't have a direct single-share endpoint.
        This method fetches all shares and filters by name.

        Args:
            share_name: Share name

        Returns:
            Share information

        Raises:
            UnraidNotFoundError: If the share is not found

        """
        shares = await self.list_shares()
        for share in shares:
            if share.name == share_name:
                return share
        raise UnraidNotFoundError(
            status_code=404,
            message=f"Share '{share_name}' not found",
            error_code="SHARE_NOT_FOUND",
        )

    # Network endpoints

    async def list_network_interfaces(self) -> list[NetworkInterface]:
        """
        List all network interfaces.

        Returns:
            List of network interface information

        """
        data = await self._request("GET", "/network")
        return [NetworkInterface.model_validate(n) for n in data]

    async def get_network_interface(self, interface_name: str) -> NetworkInterface:
        """
        Get information about a specific network interface.

        Note: The API doesn't have a direct single-interface endpoint.
        This method fetches all interfaces and filters by name.

        Args:
            interface_name: Network interface name

        Returns:
            Network interface information

        Raises:
            UnraidNotFoundError: If the interface is not found

        """
        interfaces = await self.list_network_interfaces()
        for iface in interfaces:
            if iface.name == interface_name:
                return iface
        raise UnraidNotFoundError(
            status_code=404,
            message=f"Network interface '{interface_name}' not found",
            error_code="INTERFACE_NOT_FOUND",
        )

    async def get_network_access_urls(self) -> NetworkAccessUrls:
        """
        Get network access URLs.

        Returns:
            Network access URLs

        """
        data = await self._request("GET", "/network/access-urls")
        return NetworkAccessUrls.model_validate(data)

    # Hardware endpoints

    async def get_hardware_info(self) -> HardwareFullInfo:
        """
        Get hardware information.

        This is an alias for get_hardware_full_info() for convenience.

        Returns:
            Full hardware information

        """
        return await self.get_hardware_full_info()

    async def get_hardware_full_info(self) -> HardwareFullInfo:
        """
        Get detailed hardware information.

        Returns:
            Full hardware information

        """
        data = await self._request("GET", "/hardware/full")
        return HardwareFullInfo.model_validate(data)

    async def list_pci_devices(self, vfio_only: bool = False) -> PCIDeviceList:
        """
        List host PCI devices from sysfs with IOMMU and VFIO status.

        Args:
            vfio_only: When True, return only VFIO-bound or VFIO-configured devices.

        Returns:
            Host PCI device list

        """
        params = {"vfio_only": "true"} if vfio_only else None
        data = await self._request("GET", "/hardware/pci", params=params)
        return PCIDeviceList.model_validate(data)

    async def list_usb_devices(self) -> USBDeviceList:
        """
        List attached host USB devices from sysfs (without serial numbers).

        Returns:
            Host USB device list

        """
        data = await self._request("GET", "/hardware/usb")
        return USBDeviceList.model_validate(data)

    async def list_gpus(self) -> list[GPUInfo]:
        """
        List all GPUs.

        Returns:
            List of GPU information

        """
        data = await self._request("GET", "/gpu")
        return [GPUInfo.model_validate(g) for g in data]

    async def get_bios_info(self) -> BIOSInfo:
        """
        Get BIOS information.

        Returns:
            BIOS information

        """
        data = await self._request("GET", "/hardware/bios")
        return BIOSInfo.model_validate(data)

    async def get_baseboard_info(self) -> BaseboardInfo:
        """
        Get motherboard/baseboard information.

        Returns:
            Baseboard information

        """
        data = await self._request("GET", "/hardware/baseboard")
        return BaseboardInfo.model_validate(data)

    async def get_cpu_hardware_info(self) -> CPUHardwareInfo:
        """
        Get CPU hardware information.

        Returns:
            CPU hardware information

        """
        data = await self._request("GET", "/hardware/cpu")
        return CPUHardwareInfo.model_validate(data)

    async def get_memory_array_info(self) -> MemoryArrayInfo:
        """
        Get physical memory array information.

        Returns:
            Memory array information

        """
        data = await self._request("GET", "/hardware/memory-array")
        return MemoryArrayInfo.model_validate(data)

    async def get_memory_devices(self) -> list[MemoryDeviceInfo]:
        """
        Get individual DIMM information.

        Returns:
            List of memory device information

        """
        data = await self._request("GET", "/hardware/memory-devices")
        return [MemoryDeviceInfo.model_validate(m) for m in data]

    async def get_cpu_cache_info(self) -> list[CPUCacheInfo]:
        """
        Get CPU cache hierarchy information.

        Returns:
            List of CPU cache information

        """
        data = await self._request("GET", "/hardware/cache")
        return [CPUCacheInfo.model_validate(c) for c in data]

    # UPS endpoint

    async def get_ups_info(self) -> UPSInfo:
        """
        Get UPS information.

        Returns:
            UPS information

        """
        data = await self._request("GET", "/ups")
        return UPSInfo.model_validate(data)

    # Registration endpoint

    async def get_registration_info(self) -> RegistrationInfo:
        """
        Get registration information.

        Returns:
            Registration information

        """
        data = await self._request("GET", "/registration")
        return RegistrationInfo.model_validate(data)

    # Logs endpoints

    async def list_logs(self) -> LogList:
        """
        List available log files.

        Returns:
            List of log files

        """
        data = await self._request("GET", "/logs")
        return LogList.model_validate(data)

    async def get_log(self, filename: str, lines: int = 100) -> LogContent:
        """
        Get log file content.

        Args:
            filename: Log filename
            lines: Number of lines to retrieve (default: 100)

        Returns:
            Log content

        """
        data = await self._request("GET", f"/logs/{filename}", params={"lines": lines})
        return LogContent.model_validate(data)

    # Notification endpoints

    async def list_notifications(
        self, importance: str | None = None
    ) -> NotificationsResponse:
        """
        List all notifications, optionally filtered by importance.

        Args:
            importance: Optional importance filter (alert, warning, info, normal)

        Returns:
            Notifications response

        """
        params = {"importance": importance} if importance is not None else None
        data = await self._request("GET", "/notifications", params=params)
        return NotificationsResponse.model_validate(data)

    async def list_unread_notifications(self) -> NotificationsResponse:
        """
        List unread notifications.

        Returns:
            Notifications response with unread notifications

        """
        data = await self._request("GET", "/notifications/unread")
        return NotificationsResponse.model_validate(data)

    async def list_archived_notifications(self) -> NotificationsResponse:
        """
        List archived notifications.

        Returns:
            Notifications response with archived notifications

        """
        data = await self._request("GET", "/notifications/archive")
        return NotificationsResponse.model_validate(data)

    async def get_notification_overview(self) -> NotificationOverview:
        """
        Get notification overview.

        Returns:
            Notification overview

        """
        data = await self._request("GET", "/notifications/overview")
        return NotificationOverview.model_validate(data)

    async def get_warnings_and_alerts(
        self, limit: int | None = None
    ) -> WarningsAndAlertsResponse:
        """
        Get deduplicated unread warnings and alerts ordered newest-first.

        Args:
            limit: Optional maximum notifications to return (1-200)

        Returns:
            Deduplicated unread warnings and alerts response

        """
        params = {"limit": limit} if limit is not None else None
        data = await self._request(
            "GET", "/notifications/warnings-and-alerts", params=params
        )
        return WarningsAndAlertsResponse.model_validate(data)

    async def get_notification(self, notification_id: str) -> Notification:
        """
        Get a specific notification.

        Args:
            notification_id: Notification identifier

        Returns:
            Notification details

        Raises:
            UnraidNotFoundError: If the notification is not found

        """
        data = await self._request("GET", f"/notifications/{notification_id}")
        return Notification.model_validate(data)

    async def create_notification(
        self,
        subject: str,
        message: str = "",
        importance: str = "info",
        *,
        title: str | None = None,
        description: str | None = None,
        link: str | None = None,
        if_unique: bool = False,
    ) -> NotificationCreateResponse:
        """
        Create a new notification, optionally deduplicating against unread copies.

        Args:
            subject: Notification subject
            message: Notification description/body (used when description is omitted)
            importance: Importance level (info, normal, warning, alert)
            title: Notification title/event header (defaults to subject)
            description: Notification description (overrides message when provided)
            link: Optional Unraid web UI link path
            if_unique: Suppress duplicate creation when an equivalent unread exists

        Returns:
            Notification creation result (201 Created, 200 deduplicated, or legacy)

        """
        effective_title = title if title is not None else subject
        effective_description = description if description is not None else message
        payload: dict[str, Any] = {
            "title": effective_title,
            "subject": subject,
            "description": effective_description,
            "importance": importance,
        }
        if link:
            payload["link"] = link
        if if_unique:
            payload["if_unique"] = True

        data = await self._request(
            "POST",
            "/notifications",
            data=payload,
        )
        return NotificationCreateResponse.model_validate(data)

    async def delete_notification(
        self, notification_id: str, archived: bool = False
    ) -> ActionResponse:
        """
        Delete a notification.

        Args:
            notification_id: Notification identifier
            archived: Whether the notification is archived

        Returns:
            Success response

        """
        params = {"archived": str(archived).lower()} if archived else None
        data = await self._request(
            "DELETE", f"/notifications/{notification_id}", params=params
        )
        return ActionResponse.model_validate(data)

    async def archive_notification(self, notification_id: str) -> ActionResponse:
        """
        Archive a notification.

        Args:
            notification_id: Notification identifier

        Returns:
            Success response

        """
        data = await self._request("POST", f"/notifications/{notification_id}/archive")
        return ActionResponse.model_validate(data)

    async def unarchive_notification(self, notification_id: str) -> ActionResponse:
        """
        Unarchive a notification.

        Args:
            notification_id: Notification identifier

        Returns:
            Success response

        """
        data = await self._request(
            "POST", f"/notifications/{notification_id}/unarchive"
        )
        return ActionResponse.model_validate(data)

    async def archive_all_notifications(
        self, importance: str | None = None
    ) -> NotificationBulkResponse:
        """
        Archive all unread notifications, optionally filtered by importance.

        Args:
            importance: Optional importance filter (alert, warning, info, normal)

        Returns:
            Bulk notification operation result

        """
        params = {"importance": importance} if importance is not None else None
        data = await self._request("POST", "/notifications/archive/all", params=params)
        return NotificationBulkResponse.model_validate(data)

    async def unarchive_all_notifications(
        self, importance: str | None = None
    ) -> NotificationBulkResponse:
        """
        Unarchive all archived notifications, optionally filtered by importance.

        Args:
            importance: Optional importance filter (alert, warning, info, normal)

        Returns:
            Bulk notification operation result including skipped_count

        """
        params = {"importance": importance} if importance is not None else None
        data = await self._request(
            "POST", "/notifications/unarchive/all", params=params
        )
        return NotificationBulkResponse.model_validate(data)

    async def archive_notifications_batch(
        self, ids: list[str]
    ) -> NotificationBatchResponse:
        """
        Archive a batch of notification IDs continue-on-error.

        Args:
            ids: List of notification IDs to archive (1-200 items)

        Returns:
            Batch notification operation result with per-ID outcomes

        """
        data = await self._request(
            "POST", "/notifications/archive/batch", data={"ids": ids}
        )
        return NotificationBatchResponse.model_validate(data)

    async def unarchive_notifications_batch(
        self, ids: list[str]
    ) -> NotificationBatchResponse:
        """
        Unarchive a batch of notification IDs continue-on-error.

        Args:
            ids: List of notification IDs to unarchive (1-200 items)

        Returns:
            Batch notification operation result with per-ID outcomes

        """
        data = await self._request(
            "POST", "/notifications/unarchive/batch", data={"ids": ids}
        )
        return NotificationBatchResponse.model_validate(data)

    async def purge_archived_notifications(self) -> NotificationBulkResponse:
        """
        Delete all archived notification files while preserving unread notifications.

        Returns:
            Bulk notification operation result

        """
        data = await self._request("DELETE", "/notifications/archive")
        return NotificationBulkResponse.model_validate(data)

    # Unassigned devices endpoints

    async def get_unassigned_info(self) -> UnassignedInfo:
        """
        Get unassigned devices plugin info.

        Returns:
            Unassigned devices info

        """
        data = await self._request("GET", "/unassigned")
        return UnassignedInfo.model_validate(data)

    async def list_unassigned_devices(self) -> UnassignedDevicesResponse:
        """
        List unassigned devices.

        Returns:
            Unassigned devices response

        """
        data = await self._request("GET", "/unassigned/devices")
        return UnassignedDevicesResponse.model_validate(data)

    async def list_remote_shares(self) -> RemoteSharesResponse:
        """
        List remote shares.

        Returns:
            Remote shares response

        """
        data = await self._request("GET", "/unassigned/remote-shares")
        return RemoteSharesResponse.model_validate(data)

    async def mount_remote_share(self, source: str) -> ActionResponse:
        """
        Mount a remote share by its source path.

        Args:
            source: Network source path (e.g. "//server/share")

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/unassigned/remote-shares/mount",
            json={"source": source},
        )
        return ActionResponse.model_validate(data)

    async def unmount_remote_share(self, source: str) -> ActionResponse:
        """
        Unmount a remote share by its source path.

        Args:
            source: Network source path (e.g. "//server/share")

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/unassigned/remote-shares/unmount",
            json={"source": source},
        )
        return ActionResponse.model_validate(data)

    # Settings endpoints

    async def get_system_settings(self) -> SystemSettings:
        """
        Get system settings.

        Returns:
            System settings

        """
        data = await self._request("GET", "/settings/system")
        return SystemSettings.model_validate(data)

    async def update_system_settings(self, settings: dict[str, Any]) -> ActionResponse:
        """
        Update system settings.

        Args:
            settings: Dictionary of settings to update (server_name, timezone, etc.)

        Returns:
            Success response

        Example:
            >>> result = await client.update_system_settings({"server_name": "MyServer"})
            >>> print(result.success)

        """
        data = await self._request("POST", "/settings/system", data=settings)
        return ActionResponse.model_validate(data)

    async def get_docker_settings(self) -> DockerSettings:
        """
        Get Docker settings.

        Returns:
            Docker settings

        """
        data = await self._request("GET", "/settings/docker")
        return DockerSettings.model_validate(data)

    async def get_vm_settings(self) -> VMSettings:
        """
        Get VM settings.

        Returns:
            VM settings

        """
        data = await self._request("GET", "/settings/vm")
        return VMSettings.model_validate(data)

    async def get_disk_settings(self) -> DiskSettings:
        """
        Get disk temperature threshold settings.

        Returns:
            Disk settings including temperature thresholds and utilization limits

        Example:
            >>> settings = await client.get_disk_settings()
            >>> print(f"HDD Warning: {settings.hdd_temp_warning_celsius}°C")

        """
        data = await self._request("GET", "/settings/disk-thresholds")
        return DiskSettings.model_validate(data)

    async def get_basic_disk_settings(self) -> DiskSettings:
        """
        Get basic disk settings.

        Returns:
            Basic disk settings (spindown, startup, filesystem defaults)

        Example:
            >>> settings = await client.get_basic_disk_settings()
            >>> print(f"Spindown delay: {settings.spindown_delay_minutes} minutes")

        """
        data = await self._request("GET", "/settings/disks")
        return DiskSettings.model_validate(data)

    async def get_mover_settings(self) -> MoverSettings:
        """
        Get mover settings and status.

        Returns:
            Mover settings including schedule and current status

        Example:
            >>> mover = await client.get_mover_settings()
            >>> print(f"Mover active: {mover.active}, Schedule: {mover.schedule}")

        """
        try:
            data = await self._request("GET", "/mover")
        except Exception:
            data = await self._request("GET", "/settings/mover")
        return MoverSettings.model_validate(data)

    async def get_service_status(self) -> ServiceStatus:
        """
        Get Docker and VM service enabled status.

        Returns:
            Service status for Docker and VM manager

        Example:
            >>> status = await client.get_service_status()
            >>> print(f"Docker enabled: {status.docker_enabled}")

        """
        data = await self._request("GET", "/settings/services")
        return ServiceStatus.model_validate(data)

    async def get_network_services(self) -> NetworkServicesStatus:
        """
        Get status of all network services.

        Returns:
            Network services status including SMB, NFS, SSH, etc.

        Example:
            >>> services = await client.get_network_services()
            >>> print(f"SMB running: {services.smb.running}")

        """
        data = await self._request("GET", "/settings/network-services")
        return NetworkServicesStatus.model_validate(data)

    async def get_share_config(self, share_name: str) -> ShareConfig:
        """
        Get share configuration.

        Args:
            share_name: Share name

        Returns:
            Share configuration

        """
        data = await self._request("GET", f"/shares/{share_name}/config")
        return ShareConfig.model_validate(data)

    async def update_share_config(
        self, share_name: str, config: dict[str, Any]
    ) -> ActionResponse:
        """
        Update share configuration.

        Args:
            share_name: Share name
            config: Configuration updates

        Returns:
            Success response

        """
        data = await self._request("PUT", f"/shares/{share_name}/config", data=config)
        return ActionResponse.model_validate(data)

    async def get_network_config(self, interface: str) -> NetworkConfig:
        """
        Get network interface configuration.

        Args:
            interface: Interface name (e.g., eth0, bond0)

        Returns:
            Network configuration

        """
        data = await self._request("GET", f"/network/{interface}/config")
        return NetworkConfig.model_validate(data)

    # User scripts endpoints

    async def list_user_scripts(self) -> list[UserScript]:
        """
        List all user scripts.

        Returns:
            List of user scripts

        """
        data = await self._request("GET", "/user-scripts")
        return [UserScript.model_validate(s) for s in data]

    async def execute_user_script(
        self,
        script_name: str,
        background: bool = False,
        wait: bool = True,
        args: list[str] | None = None,
    ) -> UserScriptExecuteResponse:
        """
        Execute a user script.

        Args:
            script_name: Name of the script to execute
            background: Run in background (default: False)
            wait: Wait for completion (default: True)
            args: Optional positional command-line arguments

        Returns:
            Execution response

        """
        payload: dict[str, Any] = {"background": background, "wait": wait}
        if args is not None:
            payload["args"] = args
        data = await self._request(
            "POST",
            f"/user-scripts/{script_name}/execute",
            data=payload,
        )
        return UserScriptExecuteResponse.model_validate(data)

    # Plugins endpoints

    async def list_plugins(self) -> PluginList:
        """
        List all installed plugins.

        Returns:
            Plugin list with update information

        Example:
            >>> plugins = await client.list_plugins()
            >>> for p in plugins.plugins:
            ...     print(f"{p.name}: {p.version}")

        """
        data = await self._request("GET", "/plugins")
        return PluginList.model_validate(data)

    # Updates endpoint

    async def get_update_status(self) -> UpdateStatus:
        """
        Get Unraid OS and plugin update availability.

        Returns:
            Update status information

        Example:
            >>> status = await client.get_update_status()
            >>> if status.os_update_available:
            ...     print(f"Update available! Current: {status.current_version}")

        """
        try:
            data = await self._request("GET", "/os/update")
        except Exception:
            data = await self._request("GET", "/updates")
        return UpdateStatus.model_validate(data)

    async def get_diagnostics_self_test(self) -> DiagnosticsSelfTestResponse:
        """Get diagnostics self-test status and subsystem health."""
        data = await self._request("GET", "/diagnostics/self-test")
        return DiagnosticsSelfTestResponse.model_validate(data)

    async def get_docker_port_conflicts(self) -> list[DockerPortConflict]:
        """List Docker port conflicts detected by the agent."""
        data = await self._request("GET", "/docker/port-conflicts")
        return [DockerPortConflict.model_validate(item) for item in data]

    # ZFS endpoints

    async def list_zfs_pools(self) -> list[ZFSPool]:
        """
        List ZFS pools.

        Returns:
            List of ZFS pools

        """
        data = await self._request("GET", "/zfs/pools")
        return [ZFSPool.model_validate(p) for p in data]

    async def get_zfs_pool(self, pool_name: str) -> ZFSPool:
        """
        Get a specific ZFS pool.

        Args:
            pool_name: Name of the ZFS pool

        Returns:
            ZFS pool details

        Raises:
            UnraidNotFoundError: If the pool is not found

        """
        data = await self._request("GET", f"/zfs/pools/{pool_name}")
        return ZFSPool.model_validate(data)

    async def list_zfs_datasets(self) -> list[ZFSDataset]:
        """
        List ZFS datasets.

        Returns:
            List of ZFS datasets

        """
        data = await self._request("GET", "/zfs/datasets")
        return [ZFSDataset.model_validate(d) for d in data]

    async def list_zfs_snapshots(self) -> list[ZFSSnapshot]:
        """
        List ZFS snapshots.

        Returns:
            List of ZFS snapshots

        """
        data = await self._request("GET", "/zfs/snapshots")
        return [ZFSSnapshot.model_validate(s) for s in data]

    async def get_zfs_arc_stats(self) -> ZFSArcStats:
        """
        Get ZFS ARC statistics.

        Returns:
            ZFS ARC statistics

        """
        data = await self._request("GET", "/zfs/arc")
        return ZFSArcStats.model_validate(data)

    # NUT endpoint

    async def get_nut_info(self) -> NUTInfo:
        """
        Get NUT (Network UPS Tools) information.

        Returns:
            NUT information

        """
        data = await self._request("GET", "/nut")
        return NUTInfo.model_validate(data)

    # Collector endpoints

    async def get_collectors_status(self) -> CollectorStatus:
        """
        Get status of all collectors.

        Returns:
            Collectors status

        """
        data = await self._request("GET", "/collectors/status")
        return CollectorStatus.model_validate(data)

    async def get_collector(self, name: str) -> CollectorInfo:
        """
        Get status of a specific collector.

        Args:
            name: Collector name

        Returns:
            Collector information

        Raises:
            UnraidNotFoundError: If the collector is not found

        """
        data = await self._request("GET", f"/collectors/{name}")
        return CollectorInfo.model_validate(data)

    async def enable_collector(self, name: str) -> CollectorInfo:
        """
        Enable a collector.

        Args:
            name: Collector name

        Returns:
            Updated collector information

        """
        data = await self._request("POST", f"/collectors/{name}/enable")
        return CollectorInfo.model_validate(data)

    async def disable_collector(self, name: str) -> CollectorInfo:
        """
        Disable a collector.

        Args:
            name: Collector name

        Returns:
            Updated collector information

        """
        data = await self._request("POST", f"/collectors/{name}/disable")
        return CollectorInfo.model_validate(data)

    async def update_collector_interval(
        self, name: str, interval_seconds: int
    ) -> CollectorInfo:
        """
        Update a collector's interval.

        Args:
            name: Collector name
            interval_seconds: New interval in seconds

        Returns:
            Updated collector information

        Raises:
            UnraidDynamicCollectionModeError: If the agent is in Dynamic
                collection mode, where it manages collector intervals itself

        """
        try:
            data = await self._request(
                "PATCH",
                f"/collectors/{name}/interval",
                data={"interval": interval_seconds},
            )
        except UnraidConflictError as err:
            raise UnraidDynamicCollectionModeError(
                f"The {name} collector's interval is managed by the agent "
                "in Dynamic collection mode",
                error_code=err.error_code,
                status_code=409,
            ) from err
        return CollectorInfo.model_validate(data)

    # Docker extended endpoints (Issue #39)

    async def get_container_logs(
        self,
        container_id: str,
        tail: int | None = None,
        since: str | None = None,
        timestamps: bool = False,
        *,
        until: str | None = None,
        contains: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> ContainerLogs:
        """
        Get logs from a Docker container.

        Args:
            container_id: Container ID or name
            tail: Number of lines from the end
            since: Only logs since this timestamp (RFC3339)
            timestamps: Include timestamps in log output
            until: Only logs up to this timestamp (RFC3339)
            contains: Case-sensitive substring filter
            limit: Maximum number of lines to return in a forward window
            cursor: Opaque pagination cursor returned in next_cursor

        Returns:
            Container log output

        """
        safe_container_id = _safe_path_segment(container_id, "container_id")
        params: dict[str, Any] = {}
        if tail is not None:
            params["tail"] = tail
        if since is not None:
            params["since"] = since
        if timestamps:
            params["timestamps"] = True
        if until is not None:
            params["until"] = until
        if contains is not None:
            params["contains"] = contains
        if limit is not None:
            if isinstance(limit, bool) or limit <= 0:
                raise UnraidValidationError(
                    f"limit must be a positive integer, got {limit}"
                )
            params["limit"] = limit
        if cursor is not None:
            params["cursor"] = cursor
        data = await self._request(
            "GET", f"/docker/{safe_container_id}/logs", params=params or None
        )
        return ContainerLogs.model_validate(data)

    async def get_container_size(self, container_id: str) -> ContainerSizeInfo:
        """
        Get size information for a Docker container.

        Args:
            container_id: Container ID or name

        Returns:
            Container size breakdown

        """
        data = await self._request("GET", f"/docker/{container_id}/size")
        return ContainerSizeInfo.model_validate(data)

    async def check_container_update(self, container_id: str) -> ContainerUpdateInfo:
        """
        Check if a container has an available update.

        Args:
            container_id: Container ID or name

        Returns:
            Update availability with current/latest digest comparison

        """
        data = await self._request("GET", f"/docker/{container_id}/check-update")
        return ContainerUpdateInfo.model_validate(data)

    async def check_all_container_updates(self) -> ContainerUpdatesResult:
        """
        Check update availability for all Docker containers.

        Returns:
            Update status for every container with summary counts

        """
        # Checking every container's registry digest can legitimately take a
        # while, so allow well beyond the default request timeout.
        data = await self._request("GET", "/docker/updates", timeout_seconds=120)
        return ContainerUpdatesResult.model_validate(data)

    async def update_container(self, container_id: str) -> ContainerUpdateResult:
        """
        Update a single container (pull latest image and recreate).

        Args:
            container_id: Container ID or name

        Returns:
            Update result with previous/new digest and status

        """
        data = await self._request(
            "POST", f"/docker/{container_id}/update", timeout_seconds=_UPDATE_TIMEOUT
        )
        return ContainerUpdateResult.model_validate(data)

    async def update_containers(
        self,
        containers: list[str],
        *,
        force: bool = False,
    ) -> ContainerBulkUpdateResult:
        """
        Update a selected subset of Docker containers sequentially.

        Args:
            containers: Ordered list of 1..100 container IDs or names to update
            force: Recreate containers even if their image did not change

        Returns:
            Selective batch update results with succeeded/failed/skipped counts

        """
        if not containers or len(containers) > 100:
            raise UnraidValidationError(
                f"containers must contain between 1 and 100 entries, got {len(containers)}"
            )
        payload: dict[str, Any] = {"containers": list(containers)}
        if force:
            payload["force"] = True
        data = await self._request(
            "POST",
            "/docker/update",
            json=payload,
            timeout_seconds=_UPDATE_TIMEOUT,
        )
        return ContainerBulkUpdateResult.model_validate(data)

    async def update_all_containers(self) -> ContainerBulkUpdateResult:
        """
        Update all containers that have available updates.

        Returns:
            Bulk update results with succeeded/failed/skipped counts

        """
        data = await self._request("POST", "/docker/update-all")
        return ContainerBulkUpdateResult.model_validate(data)

    # VM snapshot endpoints (Issue #40)

    async def list_vm_snapshots(self, vm_name: str) -> VMSnapshotList:
        """
        List all snapshots for a virtual machine.

        Args:
            vm_name: VM name

        Returns:
            List of snapshots with metadata

        """
        data = await self._request("GET", f"/vm/{vm_name}/snapshots")
        return VMSnapshotList.model_validate(data)

    async def create_vm_snapshot(self, vm_name: str) -> ActionResponse:
        """
        Create a new snapshot of a virtual machine.

        Args:
            vm_name: VM name

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_name}/snapshot")
        return ActionResponse.model_validate(data)

    async def delete_vm_snapshot(
        self, vm_name: str, snapshot_name: str
    ) -> ActionResponse:
        """
        Delete a VM snapshot.

        Args:
            vm_name: VM name
            snapshot_name: Snapshot name to delete

        Returns:
            Success response

        """
        data = await self._request("DELETE", f"/vm/{vm_name}/snapshots/{snapshot_name}")
        return ActionResponse.model_validate(data)

    async def restore_vm_snapshot(
        self, vm_name: str, snapshot_name: str
    ) -> ActionResponse:
        """
        Restore a VM to a specific snapshot.

        Args:
            vm_name: VM name
            snapshot_name: Snapshot name to restore

        Returns:
            Success response

        """
        data = await self._request(
            "POST", f"/vm/{vm_name}/snapshots/{snapshot_name}/restore"
        )
        return ActionResponse.model_validate(data)

    async def clone_vm(self, vm_name: str) -> ActionResponse:
        """
        Clone a virtual machine.

        Args:
            vm_name: VM name to clone

        Returns:
            Success response

        """
        data = await self._request("POST", f"/vm/{vm_name}/clone")
        return ActionResponse.model_validate(data)

    # Process monitoring endpoint (Issue #41)

    async def list_processes(
        self,
        sort_by: str | None = None,
        limit: int | None = None,
        *,
        name: str | None = None,
        command: str | None = None,
        pid: int | None = None,
        user: str | None = None,
        offset: int | None = None,
        compact: bool | None = None,
    ) -> ProcessList:
        """
        List running processes on the Unraid server.

        Args:
            sort_by: Sort field (e.g., "cpu", "memory")
            limit: Maximum number of processes to return
            name: Optional process name filter
            command: Optional command substring filter
            pid: Optional exact process ID filter
            user: Optional username filter
            offset: Optional pagination offset
            compact: Optional compact field projection toggle

        Returns:
            List of running processes with resource usage and pagination metadata

        """
        params: dict[str, Any] = {}
        if sort_by is not None:
            params["sort_by"] = sort_by
        if limit is not None:
            params["limit"] = limit
        if name is not None:
            params["name"] = name
        if command is not None:
            params["command"] = command
        if pid is not None:
            params["pid"] = pid
        if user is not None:
            params["user"] = user
        if offset is not None:
            params["offset"] = offset
        if compact is not None:
            params["compact"] = "true" if compact else "false"
        data = await self._request("GET", "/processes", params=params or None)
        return ProcessList.model_validate(data)

    # System service endpoints (Issue #42)

    async def list_services(self) -> SystemServiceList:
        """
        List all managed system services with their status.

        Returns:
            List of services with running state

        """
        data = await self._request("GET", "/services")
        return SystemServiceList.model_validate(data)

    async def control_service(self, name: str, action: str) -> ActionResponse:
        """
        Control a system service.

        Args:
            name: Service name (e.g., "docker", "libvirtd", "sshd")
            action: Action to perform ("start", "stop", "restart")

        Returns:
            Success response

        """
        data = await self._request("POST", f"/services/{name}/{action}")
        return ActionResponse.model_validate(data)

    # Plugin update endpoints (Issue #43)

    async def check_plugin_updates(self) -> PluginUpdatesResult:
        """
        Check for available plugin updates.

        Returns:
            Plugins with update availability info

        """
        data = await self._request("GET", "/plugins/check-updates")
        return PluginUpdatesResult.model_validate(data)

    async def update_plugin(
        self, name: str, force: bool = False
    ) -> PluginOperationAccepted:
        """
        Start an asynchronous update for an installed non-protected plugin.

        Args:
            name: Plugin manifest name, .plg filename, or stem.
            force: Override validation_failed status when supported.

        Returns:
            Accepted async plugin operation metadata (HTTP 202).

        """
        safe_name = _safe_path_segment(name, "plugin name")
        payload = {"force": True} if force else None
        data = await self._request(
            "POST",
            f"/plugins/{safe_name}/update",
            json=payload,
        )
        return PluginOperationAccepted.model_validate(data)

    async def update_all_plugins(self) -> PluginOperationAccepted:
        """
        Start a sequential asynchronous update of all eligible plugins.

        Returns 202 Accepted (``started == True``) when a batch operation begins,
        or 200 OK (``started == False``) when zero plugins are eligible.
        """
        data = await self._request("POST", "/plugins/update-all")
        return PluginOperationAccepted.model_validate(data)

    async def install_plugin(
        self, url: str, forced: bool = False
    ) -> PluginOperationAccepted:
        """
        Start an asynchronous installation of an Unraid .plg plugin from URL.

        Client-only method; intentionally not exposed as a Home Assistant service.
        """
        data = await self._request(
            "POST",
            "/plugins/install",
            json={"url": url, "forced": forced},
        )
        return PluginOperationAccepted.model_validate(data)

    async def remove_plugin(self, name: str) -> PluginOperationAccepted:
        """
        Start an asynchronous removal of an installed non-protected plugin.

        Client-only method; intentionally not exposed as a Home Assistant service.
        """
        safe_name = _safe_path_segment(name, "plugin name")
        data = await self._request("DELETE", f"/plugins/{safe_name}")
        return PluginOperationAccepted.model_validate(data)

    async def list_plugin_operations(self) -> PluginOperationList:
        """List active and recently completed plugin lifecycle operations."""
        data = await self._request("GET", "/plugins/operations")
        return PluginOperationList.model_validate(data)

    async def get_plugin_operation(self, operation_id: str) -> PluginOperation:
        """Get status, bounded output, and results for one plugin operation."""
        safe_operation_id = _safe_path_segment(operation_id, "operation_id")
        data = await self._request("GET", f"/plugins/operations/{safe_operation_id}")
        return PluginOperation.model_validate(data)

    async def cancel_plugin_operation(self, operation_id: str) -> PluginOperation:
        """
        Cancel a running plugin lifecycle operation.

        Client-only method; intentionally not exposed as a Home Assistant service.
        """
        safe_operation_id = _safe_path_segment(operation_id, "operation_id")
        data = await self._request(
            "POST", f"/plugins/operations/{safe_operation_id}/cancel"
        )
        return PluginOperation.model_validate(data)

    # MQTT endpoints (Issue #44)

    async def get_mqtt_status(self) -> MQTTStatus:
        """
        Get MQTT connection status and configuration.

        Returns:
            MQTT status including connection state and broker info

        """
        data = await self._request("GET", "/mqtt/status")
        return MQTTStatus.model_validate(data)

    async def test_mqtt_connection(self) -> MQTTTestResponse:
        """
        Test MQTT broker connectivity.

        Returns:
            Test result with success status and latency

        """
        data = await self._request("POST", "/mqtt/test")
        return MQTTTestResponse.model_validate(data)

    async def publish_mqtt_message(
        self,
        topic: str,
        payload: Any,
        retained: bool | None = None,
        qos: int | None = None,
    ) -> MQTTPublishResponse:
        """
        Publish a message to an MQTT topic.

        Args:
            topic: MQTT topic to publish to
            payload: Message payload
            retained: Whether the message should be retained (omitted uses agent default)
            qos: Optional MQTT QoS level (0, 1, or 2; omitted uses agent default)

        Returns:
            Publish result

        Raises:
            ValueError: If qos is outside 0..2.

        """
        if qos is not None and (isinstance(qos, bool) or qos < 0 or qos > 2):
            msg = "qos must be 0, 1, or 2"
            raise ValueError(msg)
        body: dict[str, Any] = {"topic": topic, "payload": payload}
        if retained is not None:
            body["retained"] = retained
        if qos is not None:
            body["qos"] = qos
        data = await self._request(
            "POST",
            "/mqtt/publish",
            data=body,
        )
        return MQTTPublishResponse.model_validate(data)

    # Alerting engine endpoints (Issue #45)

    async def list_alert_rules(self) -> list[AlertRule]:
        """
        List all configured alert rules.

        Returns:
            List of alert rules

        """
        data = await self._request("GET", "/alerts/rules")
        return [AlertRule.model_validate(r) for r in data]

    async def create_alert_rule(self, rule: dict[str, Any]) -> AlertRule:
        """
        Create a new alert rule.

        Args:
            rule: Alert rule configuration

        Returns:
            Created alert rule

        """
        data = await self._request("POST", "/alerts/rules", data=rule)
        return AlertRule.model_validate(data)

    async def get_alert_rule(self, rule_id: str) -> AlertRule:
        """
        Get a specific alert rule by ID.

        Args:
            rule_id: Alert rule ID

        Returns:
            Alert rule details

        """
        data = await self._request("GET", f"/alerts/rules/{rule_id}")
        return AlertRule.model_validate(data)

    async def update_alert_rule(self, rule_id: str, rule: dict[str, Any]) -> AlertRule:
        """
        Update an existing alert rule.

        Args:
            rule_id: Alert rule ID
            rule: Updated rule configuration

        Returns:
            Updated alert rule

        """
        data = await self._request("PUT", f"/alerts/rules/{rule_id}", data=rule)
        return AlertRule.model_validate(data)

    async def delete_alert_rule(self, rule_id: str) -> ActionResponse:
        """
        Delete an alert rule.

        Args:
            rule_id: Alert rule ID

        Returns:
            Success response

        """
        data = await self._request("DELETE", f"/alerts/rules/{rule_id}")
        return ActionResponse.model_validate(data)

    async def get_alerts_status(self) -> AlertsStatusResponse:
        """
        Get current status of all alert rules.

        Returns:
            Alert statuses (ok/pending/firing)

        """
        data = await self._request("GET", "/alerts/status")
        return AlertsStatusResponse.model_validate(data)

    async def get_alert_history(self) -> AlertHistoryResponse:
        """
        Get alert event history.

        Returns:
            Alert events (firing and resolved)

        """
        data = await self._request("GET", "/alerts/history")
        return AlertHistoryResponse.model_validate(data)

    async def get_firing_alerts(self) -> list[AlertStatus]:
        """
        Get only currently firing alerts.

        Returns:
            List of currently firing alerts

        """
        data = await self._request("GET", "/alerts/firing")
        if data is None:
            return []
        return [AlertStatus.model_validate(a) for a in data]

    # Health check (watchdog) endpoints (Issue #46)

    async def list_health_checks(self) -> list[HealthCheck]:
        """
        List all configured health check probes.

        Returns:
            List of health checks

        """
        data = await self._request("GET", "/healthchecks")
        return [HealthCheck.model_validate(hc) for hc in data]

    async def create_health_check(self, check: dict[str, Any]) -> HealthCheck:
        """
        Create a new health check probe.

        Args:
            check: Health check config

        Returns:
            Created health check

        """
        data = await self._request("POST", "/healthchecks", data=check)
        return HealthCheck.model_validate(data)

    async def get_health_check(self, check_id: str) -> HealthCheck:
        """
        Get a specific health check by ID.

        Args:
            check_id: Health check ID

        Returns:
            Health check details

        """
        data = await self._request("GET", f"/healthchecks/{check_id}")
        return HealthCheck.model_validate(data)

    async def update_health_check(
        self, check_id: str, check: dict[str, Any]
    ) -> HealthCheck:
        """
        Update an existing health check.

        Args:
            check_id: Health check ID
            check: Updated health check configuration

        Returns:
            Updated health check

        """
        data = await self._request("PUT", f"/healthchecks/{check_id}", data=check)
        return HealthCheck.model_validate(data)

    async def delete_health_check(self, check_id: str) -> ActionResponse:
        """
        Delete a health check.

        Args:
            check_id: Health check ID

        Returns:
            Success response

        """
        data = await self._request("DELETE", f"/healthchecks/{check_id}")
        return ActionResponse.model_validate(data)

    async def get_health_checks_status(self) -> HealthChecksStatusResponse:
        """
        Get current status of all health checks.

        Returns:
            Health check statuses (healthy/unhealthy)

        """
        data = await self._request("GET", "/healthchecks/status")
        return HealthChecksStatusResponse.model_validate(data)

    async def get_health_check_history(self) -> HealthCheckHistoryResponse:
        """
        Get health check event history.

        Returns:
            Health check events

        """
        data = await self._request("GET", "/healthchecks/history")
        return HealthCheckHistoryResponse.model_validate(data)

    async def run_health_check(self, check_id: str) -> HealthCheckStatus:
        """
        Manually trigger a health check and return the result.

        Args:
            check_id: Health check ID to run

        Returns:
            Health check result

        """
        data = await self._request("POST", f"/healthchecks/{check_id}/run")
        return HealthCheckStatus.model_validate(data)

    # Fan control endpoints

    async def get_storage_topology(self) -> StorageTopology:
        """
        Get the SAS storage topology (controllers, enclosures, drive paths).

        Requires an agent with the storage_topology collector; older agents
        answer 404 (UnraidNotFoundError).

        Returns:
            Storage topology; its state is "pending" until the agent's first
            collection and "unsupported" without storcli or SES devices.

        """
        data = await self._request("GET", "/storage/topology")
        return StorageTopology.model_validate(data)

    async def get_network_cards(self) -> NICList:
        """
        Get the physical network cards (temperatures, ports and optics).

        Requires an agent with the nic collector; older agents answer 404
        (UnraidNotFoundError).

        Returns:
            Network cards; the state is "pending" until the agent's first
            collection.

        """
        data = await self._request("GET", "/network/cards")
        return NICList.model_validate(data)

    async def get_fan_status(self) -> FanControlStatus:
        """
        Get full fan control status including fans, profiles, and config.

        Returns:
            Fan control status with fans, profiles, config, and summary

        """
        data = await self._request("GET", "/fans")
        return FanControlStatus.model_validate(data)

    async def set_fan_speed(self, fan_id: str, speed_percent: int) -> ActionResponse:
        """
        Set a specific fan's speed manually.

        Args:
            fan_id: Fan device ID (e.g. "hwmon4_fan1")
            speed_percent: Target speed percentage (0-100)

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/fans/speed",
            json={"fan_id": fan_id, "speed_percent": speed_percent},
        )
        return ActionResponse.model_validate(data)

    async def set_fan_mode(self, fan_id: str, mode: str) -> ActionResponse:
        """
        Set a fan's control mode.

        Args:
            fan_id: Fan device ID
            mode: Control mode ("off", "manual", "auto")

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/fans/mode",
            json={"fan_id": fan_id, "mode": mode},
        )
        return ActionResponse.model_validate(data)

    async def set_fan_profile(self, profile_name: str) -> ActionResponse:
        """
        Activate a fan profile for auto mode.

        Args:
            profile_name: Name of the profile to activate

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/fans/profile",
            json={"profile_name": profile_name},
        )
        return ActionResponse.model_validate(data)

    async def create_fan_profile(
        self,
        name: str,
        description: str,
        curve_points: list[dict[str, float]],
    ) -> ActionResponse:
        """
        Create a custom fan profile.

        Args:
            name: Profile name
            description: Profile description
            curve_points: List of {"temp_celsius": float, "speed_percent": float}

        Returns:
            Success response

        """
        data = await self._request(
            "POST",
            "/fans/profile/create",
            json={
                "name": name,
                "description": description,
                "curve_points": curve_points,
            },
        )
        return ActionResponse.model_validate(data)

    async def restore_fan_defaults(self) -> ActionResponse:
        """
        Restore all fans to default (uncontrolled) state.

        Returns:
            Success response

        """
        data = await self._request("POST", "/fans/defaults")
        return ActionResponse.model_validate(data)

    async def update_fan_config(self, config: dict[str, Any]) -> ActionResponse:
        """
        Update fan control configuration.

        Args:
            config: Configuration fields to update

        Returns:
            Success response

        """
        data = await self._request("PUT", "/fans/config", json=config)
        return ActionResponse.model_validate(data)

    async def get_auth_me(self) -> AuthMeResponse:
        """
        Get the effective authorization principal for the current API token.

        Returns:
            AuthMeResponse describing role, optional operator domains, and legacy flag.

        Raises:
            UnraidAuthenticationError: If the API token is rejected or missing (401)
            UnraidNotFoundError: On older Management Agent versions without /auth/me (404)
            UnraidConnectionError: If unable to connect to the API

        """
        data = await self._request("GET", "/auth/me")
        return AuthMeResponse.model_validate(data)

    # Persistent host settings endpoints (Issue #371)

    async def get_system_time(self) -> SystemTimeSettings:
        """Get current system time, timezone, and NTP configuration."""
        data = await self._request("GET", "/settings/time")
        return SystemTimeSettings.model_validate(data)

    async def update_system_time(
        self,
        *,
        time_zone: str | None = None,
        use_ntp: bool | None = None,
        ntp_servers: list[str] | None = None,
        manual_date_time: str | None = None,
    ) -> SystemTimeSettings:
        """Apply a partial persistent update to system time and NTP configuration."""
        payload: dict[str, Any] = {}
        if time_zone is not None:
            payload["time_zone"] = time_zone
        if use_ntp is not None:
            payload["use_ntp"] = use_ntp
        if ntp_servers is not None:
            payload["ntp_servers"] = ntp_servers
        if manual_date_time is not None:
            payload["manual_date_time"] = manual_date_time
        data = await self._request("PUT", "/settings/time", json=payload)
        return SystemTimeSettings.model_validate(data)

    async def list_timezones(self) -> TimezoneList:
        """List selectable Unraid timezones from timezones.key."""
        data = await self._request("GET", "/settings/timezones")
        return TimezoneList.model_validate(data)

    async def get_ssh_settings(self) -> SSHSettings:
        """Get persistent SSH configuration and live sshd daemon status."""
        data = await self._request("GET", "/settings/ssh")
        return SSHSettings.model_validate(data)

    async def update_ssh_settings(
        self,
        *,
        enabled: bool | None = None,
        port: int | None = None,
    ) -> SSHSettings:
        """Apply a partial persistent update to SSH configuration."""
        payload: dict[str, Any] = {}
        if enabled is not None:
            payload["enabled"] = enabled
        if port is not None:
            payload["port"] = port
        data = await self._request("PUT", "/settings/ssh", json=payload)
        return SSHSettings.model_validate(data)

    async def get_ups_config(self) -> UPSConfig:
        """Get built-in Unraid apcupsd UPS configuration and live daemon status."""
        data = await self._request("GET", "/settings/ups")
        return UPSConfig.model_validate(data)

    async def update_ups_config(
        self,
        *,
        enabled: bool | None = None,
        ups_cable: str | None = None,
        custom_ups_cable: str | None = None,
        ups_type: str | None = None,
        device: str | None = None,
        override_ups_capacity: int | _UnsetType | None = UNSET,
        battery_level: int | None = None,
        minutes: int | None = None,
        timeout: int | None = None,
        kill_ups: bool | None = None,
    ) -> UPSConfig:
        """
        Apply a partial persistent update to built-in apcupsd UPS configuration.

        ``override_ups_capacity`` is tri-state:
        - Omitted / ``UNSET``: preserve existing override value.
        - ``int``: set manual nominal UPS capacity override in watts.
        - ``None``: send explicit JSON ``null`` to clear the override.
        """
        payload: dict[str, Any] = {}
        if enabled is not None:
            payload["enabled"] = enabled
        if ups_cable is not None:
            payload["ups_cable"] = ups_cable
        if custom_ups_cable is not None:
            payload["custom_ups_cable"] = custom_ups_cable
        if ups_type is not None:
            payload["ups_type"] = ups_type
        if device is not None:
            payload["device"] = device
        if override_ups_capacity is not UNSET:
            payload["override_ups_capacity"] = override_ups_capacity
        if battery_level is not None:
            payload["battery_level"] = battery_level
        if minutes is not None:
            payload["minutes"] = minutes
        if timeout is not None:
            payload["timeout"] = timeout
        if kill_ups is not None:
            payload["kill_ups"] = kill_ups
        data = await self._request("PUT", "/settings/ups", json=payload)
        return UPSConfig.model_validate(data)

    # Managed API token CRUD endpoints (Issue #371 — client-only)

    async def list_auth_tokens(self) -> TokenListResponse:
        """List metadata for all managed API tokens (requires admin bearer token)."""
        data = await self._request("GET", "/auth/tokens")
        return TokenListResponse.model_validate(data)

    async def create_auth_token(
        self,
        name: str,
        role: str,
        *,
        domains: list[str] | None = None,
        expires_at: str | None = None,
    ) -> CreateTokenResponse:
        """Create a scoped managed API token (returns one-time plaintext secret)."""
        payload: dict[str, Any] = {"name": name, "role": role}
        if domains is not None:
            payload["domains"] = domains
        if expires_at is not None:
            payload["expires_at"] = expires_at
        data = await self._request("POST", "/auth/tokens", json=payload)
        return CreateTokenResponse.model_validate(data)

    async def revoke_auth_token(self, token_id: str) -> RevokeTokenResponse:
        """
        Revoke a managed API token by ID.

        Raises:
            ValueError: If token_id fails format validation.
            UnraidForbiddenError: If caller lacks admin bearer credentials (403).
            UnraidNotFoundError: If token_id is unknown (404).
            UnraidConflictError: If revoking the last active admin token without
                legacy API_TOKEN configured (409).

        """
        if not _TOKEN_ID_RE.fullmatch(token_id):
            msg = "token_id must be 1-64 alphanumeric, underscore, or hyphen characters"
            raise ValueError(msg)
        data = await self._request("DELETE", f"/auth/tokens/{quote(token_id, safe='')}")
        return RevokeTokenResponse.model_validate(data)
