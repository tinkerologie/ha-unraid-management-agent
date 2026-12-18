import { html, nothing, type ReactiveElement, type TemplateResult } from "lit";
import { ifDefined } from "lit/directives/if-defined.js";

/** Same-origin path of the integration's icon proxy (see resource_icon.py). */
const PROXY_PREFIX = "/api/unraid_management_agent/icon/";
const MAX_URL_LENGTH = 2048;
/** Whitespace, control characters and backslashes (browsers read `\` as `/`). */
const UNSAFE_CHARACTERS = /[\s\u0000-\u001f\u007f\\]/;
/** `.`/`..` path segments, literal or percent-encoded, which browsers resolve. */
const DOT_SEGMENT = /^(?:\.|%2e){1,2}$/i;

export const RESOURCE_ICON_RETRY_MS = 5 * 60 * 1000;
const FAILED_ICON_LIMIT = 200;

/**
 * Return `value` if it is a resource icon URL that is safe to render, else undefined.
 *
 * Accepts absolute http(s) URLs without credentials, and the integration's own
 * same-origin proxy path `/api/unraid_management_agent/icon/{entry}/{kind}/{id}`
 * with an optional query. Everything else (`javascript:`, `data:`,
 * protocol-relative `//host`, other paths) is rejected.
 */
export function safeResourceIconUrl(value: unknown): string | undefined {
  if (typeof value !== "string" || value.length === 0 || value.length > MAX_URL_LENGTH) {
    return undefined;
  }
  if (UNSAFE_CHARACTERS.test(value)) return undefined;
  if (value.startsWith("/")) return isProxyPath(value) ? value : undefined;
  return isExternalUrl(value) ? value : undefined;
}

function isProxyPath(value: string): boolean {
  if (!value.startsWith(PROXY_PREFIX) || value.includes("#")) return false;
  const path = value.split("?", 1)[0]!;
  const segments = path.slice(PROXY_PREFIX.length).split("/");
  return (
    segments.length === 3 &&
    segments.every((segment) => segment.length > 0 && !DOT_SEGMENT.test(segment))
  );
}

function isExternalUrl(value: string): boolean {
  if (!/^https?:\/\//i.test(value)) return false;
  let url: URL;
  try {
    url = new URL(value);
  } catch {
    return false;
  }
  return (
    (url.protocol === "http:" || url.protocol === "https:") &&
    url.hostname.length > 0 &&
    url.username === "" &&
    url.password === ""
  );
}

/**
 * Bounded record of icon URLs that failed to load, each blocked for a backoff.
 *
 * Shared by every card on the page, so one broken URL is requested at most once
 * per backoff however many cards or re-renders show it.
 */
export class FailedIconUrls {
  private readonly failures = new Map<string, number>();

  constructor(
    private readonly limit: number,
    private readonly backoffMs: number,
    private readonly now: () => number = () => Date.now()
  ) {}

  get size(): number {
    return this.failures.size;
  }

  isBlocked(url: string): boolean {
    const retryAt = this.failures.get(url);
    if (retryAt === undefined) return false;
    if (this.now() < retryAt) return true;
    this.failures.delete(url);
    return false;
  }

  markFailed(url: string): void {
    this.failures.delete(url);
    this.failures.set(url, this.now() + this.backoffMs);
    if (this.failures.size > this.limit) {
      this.failures.delete(this.failures.keys().next().value!);
    }
  }

  clear(): void {
    this.failures.clear();
  }
}

export const failedResourceIcons = new FailedIconUrls(FAILED_ICON_LIMIT, RESOURCE_ICON_RETRY_MS);

/**
 * Render a resource's `entity_picture` as a small decorative icon.
 *
 * Renders nothing for unsafe URLs and for URLs that failed within the backoff,
 * so the status dot beside it remains the indicator. A load error records the
 * URL and re-renders the host once; later errors for a blocked URL are ignored.
 */
export function resourceIconTemplate(
  host: ReactiveElement,
  picture: unknown,
  variant: "grid" | "row"
): TemplateResult | typeof nothing {
  const url = safeResourceIconUrl(picture);
  if (!url || failedResourceIcons.isBlocked(url)) return nothing;
  const size = variant === "grid" ? 24 : 28;
  const onError = (): void => {
    if (failedResourceIcons.isBlocked(url)) return;
    failedResourceIcons.markFailed(url);
    host.requestUpdate();
  };
  return html`<img
    class="resource-icon resource-icon-${variant}"
    src=${url}
    alt=""
    width=${size}
    height=${size}
    loading="lazy"
    decoding="async"
    referrerpolicy=${ifDefined(url.startsWith("/") ? undefined : "no-referrer")}
    @error=${onError}
  />`;
}
