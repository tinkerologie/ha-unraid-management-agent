import { css, html, nothing, type TemplateResult } from "lit";
import {
  NOTIFICATIONS_CARD_TAG,
  NOTIFICATIONS_EDITOR_TAG,
} from "./config";
import { BaseUnraidCard } from "./dashboard-cards-base";
import { UnraidNotificationsCardEditor } from "./dashboard-cards-editor";
import {
  iconTemplate,
  mdiAlertCircle,
  mdiBell,
  mdiCheckCircle,
  mdiInformation,
} from "./icons";
import { registerDashboardCard } from "./register-dashboard-card";

export class UnraidNotificationsCard extends BaseUnraidCard {
  static override editorTag = NOTIFICATIONS_EDITOR_TAG;

  static override styles = [
    ...BaseUnraidCard.styles,
    css`
      .notif-actions {
        display: flex;
        flex-wrap: wrap;
        gap: var(--ha-space-2, 8px);
      }
      .notif-error {
        margin: var(--ha-space-2, 8px) 0 0;
        color: var(--unraid-error);
        font-size: var(--ha-font-size-s, 12px);
      }
    `,
  ];

  static override properties = {
    ...BaseUnraidCard.properties,
    _confirmPurge: { state: true },
    _busy: { state: true },
    _error: { state: true },
  };

  declare private _confirmPurge: boolean;
  declare private _busy: boolean;
  declare private _error: string;

  constructor() {
    super();
    this._confirmPurge = false;
    this._busy = false;
    this._error = "";
  }

  override updated(): void {
    const dialog = this.renderRoot.querySelector<HTMLDialogElement>("dialog");
    if (this._confirmPurge && dialog && !dialog.open) {
      if (typeof dialog.showModal === "function") dialog.showModal();
      else dialog.setAttribute("open", "");
    } else if (!this._confirmPurge && dialog?.open) {
      if (typeof dialog.close === "function") dialog.close();
      else dialog.removeAttribute("open");
    }
  }

  private getServerConfigEntryId(): string | undefined {
    const device = this.getActiveDevice();
    const match = device?.identifiers?.find(
      ([domain]) => domain === "unraid_management_agent"
    );
    return match?.[1];
  }

  private async runArchiveNotifications(importance?: string): Promise<void> {
    if (!this.hass || this._busy) return;
    const controlEntity = this.getEntity("archive_all_notifications", "button");
    if (!controlEntity) return;
    const configEntryId = this.getServerConfigEntryId();
    const data: Record<string, unknown> = {};
    if (configEntryId) data.config_entry_id = configEntryId;
    if (importance) data.importance = importance;

    this._busy = true;
    this._error = "";
    try {
      await this.hass.callService(
        "unraid_management_agent",
        "archive_notifications",
        data
      );
    } catch {
      this._error =
        "The notification action failed. Check server permissions and connection.";
    } finally {
      this._busy = false;
    }
  }

  private async runPurgeArchived(): Promise<void> {
    if (!this.hass || this._busy) return;
    const controlEntity = this.getEntity("archive_all_notifications", "button");
    if (!controlEntity) {
      this._confirmPurge = false;
      return;
    }
    const configEntryId = this.getServerConfigEntryId();
    const data: Record<string, unknown> = configEntryId
      ? { config_entry_id: configEntryId }
      : {};

    this._busy = true;
    this._error = "";
    try {
      await this.hass.callService(
        "unraid_management_agent",
        "purge_archived_notifications",
        data
      );
      this._confirmPurge = false;
    } catch {
      this._error =
        "Purging archived notifications failed. Check server permissions and connection.";
    } finally {
      this._busy = false;
    }
  }

  private renderPurgeConfirmation(): TemplateResult {
    const title = "Purge archived notifications?";
    const content = html`
      <p>All archived notifications on this Unraid server will be permanently deleted. Unread notifications will be kept.</p>
      ${this._error ? html`<p role="alert" class="notif-error">${this._error}</p>` : nothing}
    `;
    const actions = html`
      <div class="dialog-actions" slot="footer">
        <button
          type="button"
          class="btn"
          autofocus
          ?disabled=${this._busy}
          @click=${() => {
            this._confirmPurge = false;
          }}
        >Cancel</button>
        <button
          type="button"
          class="btn btn-danger"
          ?disabled=${this._busy}
          @click=${() => void this.runPurgeArchived()}
        >${this._busy ? "Working…" : "Purge"}</button>
      </div>
    `;
    if (customElements.get("ha-dialog")) {
      return html`<ha-dialog
        type="alert"
        width="small"
        .open=${this._confirmPurge}
        .headerTitle=${title}
        .preventScrimClose=${this._busy}
        @closed=${() => {
          this._confirmPurge = false;
        }}
      >${content}${actions}</ha-dialog>`;
    }
    return html`<dialog
      aria-labelledby="notif-purge-title"
      @cancel=${(event: Event) => {
        if (this._busy) event.preventDefault();
        else this._confirmPurge = false;
      }}
      @close=${() => {
        this._confirmPurge = false;
      }}
    >
      <h2 id="notif-purge-title">${title}</h2>${content}${actions}
    </dialog>`;
  }

  protected override render(): TemplateResult {
    const device = this.getActiveDevice();
    const serverName = this.config.title || device?.name_by_user || device?.name || "Unraid Server";

    const alertsState = this.getEntity("notifications_unread_alert");
    const warningsState = this.getEntity("notifications_unread_warning");
    const infoState = this.getEntity("notifications_unread_info");
    const totalState =
      this.getEntity("notification_count") || this.getEntity("notifications");
    const eventState =
      this.getEntity("notification_event", "event") ||
      this.getEntity("notification", "event");
    const archiveAllControl = this.getEntity("archive_all_notifications", "button");

    const alertCount = Number(alertsState?.state) || 0;
    const warningCount = Number(warningsState?.state) || 0;
    const infoCount = Number(infoState?.state) || 0;
    const totalCount = Number(totalState?.state) || (alertCount + warningCount + infoCount);
    const archivedRaw = totalState?.attributes?.archived_count;
    const archivedCount =
      typeof archivedRaw === "number" && Number.isFinite(archivedRaw)
        ? archivedRaw
        : undefined;

    const hasUnread = totalCount > 0;
    const canManage = Boolean(archiveAllControl);
    const showArchiveNotices = infoCount > 0 && infoCount < totalCount;
    const showArchiveWarnings = warningCount > 0 && warningCount < totalCount;
    const canPurgeArchive = archivedCount === undefined || archivedCount > 0;

    const hasTimestamp =
      Boolean(eventState?.state) &&
      eventState?.state !== "unavailable" &&
      eventState?.state !== "unknown";
    const hasContent = Boolean(
      eventState?.attributes?.subject ||
        eventState?.attributes?.description ||
        eventState?.attributes?.message
    );
    const latestEvent =
      hasTimestamp && hasContent ? eventState?.attributes : undefined;

    return html`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(
          serverName,
          "Notifications Center",
          mdiBell,
          html`
            <span class="badge ${alertCount > 0 ? "badge-error" : warningCount > 0 ? "badge-warning" : "badge-online"}">
              <span class="pulse-dot"></span>
              <span>${totalCount} Unread</span>
            </span>
          `
        )}

        <div class="rings-grid">
          <button
            type="button"
            ?disabled=${!(alertsState)}
            class="interactive ring-card"
            @click=${() => alertsState && this.openMoreInfo(alertsState.entity_id)}
            title="Click for Alerts"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${alertCount > 0 ? 100 : 0}; --ring-color: var(--unraid-error)"
            >
              <span class="ring-content">${alertCount}</span>
            </span>
            <span class="ring-label">Alerts</span>
            <span class="ring-subtext">Critical Issues</span>
          </button>

          <button
            type="button"
            ?disabled=${!(warningsState)}
            class="interactive ring-card"
            @click=${() => warningsState && this.openMoreInfo(warningsState.entity_id)}
            title="Click for Warnings"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${warningCount > 0 ? 100 : 0}; --ring-color: var(--unraid-warning)"
            >
              <span class="ring-content">${warningCount}</span>
            </span>
            <span class="ring-label">Warnings</span>
            <span class="ring-subtext">Action Required</span>
          </button>

          <button
            type="button"
            ?disabled=${!(infoState)}
            class="interactive ring-card"
            @click=${() => infoState && this.openMoreInfo(infoState.entity_id)}
            title="Click for Informational"
          >
            <span data-block
              class="ring-gauge"
              style="--pct: ${infoCount > 0 ? 100 : 0}; --ring-color: var(--unraid-info)"
            >
              <span class="ring-content">${infoCount}</span>
            </span>
            <span class="ring-label">Notices</span>
            <span class="ring-subtext">System Information</span>
          </button>
        </div>

        ${canManage
          ? html`
              <div class="divider"></div>
              <div class="notif-actions">
                <button
                  type="button"
                  class="btn"
                  ?disabled=${!hasUnread || this._busy}
                  @click=${() => void this.runArchiveNotifications()}
                >Archive All</button>
                ${showArchiveNotices
                  ? html`
                      <button
                        type="button"
                        class="btn"
                        ?disabled=${this._busy}
                        @click=${() => void this.runArchiveNotifications("info")}
                      >Archive Notices</button>
                    `
                  : nothing}
                ${showArchiveWarnings
                  ? html`
                      <button
                        type="button"
                        class="btn"
                        ?disabled=${this._busy}
                        @click=${() => void this.runArchiveNotifications("warning")}
                      >Archive Warnings</button>
                    `
                  : nothing}
                <button
                  type="button"
                  class="btn btn-danger"
                  ?disabled=${!canPurgeArchive || this._busy}
                  @click=${() => {
                    this._error = "";
                    this._confirmPurge = true;
                  }}
                >${archivedCount !== undefined ? `Purge Archive (${archivedCount})` : "Purge Archive"}</button>
              </div>
              ${this._error && !this._confirmPurge
                ? html`<p role="alert" class="notif-error">${this._error}</p>`
                : nothing}
            `
          : nothing}

        ${!hasUnread && !latestEvent
          ? html`
              <div class="divider"></div>
              <div class="empty-state">
                ${iconTemplate(mdiCheckCircle, 32)}
                <div class="empty-title">All Clear</div>
                <div class="empty-subtext">There are no unread notifications on this Unraid server.</div>
              </div>
            `
          : latestEvent
          ? html`
              <div class="divider"></div>
              <div class="disk-list">
                <div class="disk-row">
                  <div class="disk-main">
                    <span class="disk-icon ${latestEvent.importance === "alert" ? "disk-warning" : "disk-online"}">
                      ${iconTemplate(
                        latestEvent.importance === "alert"
                          ? mdiAlertCircle
                          : latestEvent.importance === "warning"
                          ? mdiAlertCircle
                          : mdiInformation,
                        18
                      )}
                    </span>
                    <div class="disk-info">
                      <span class="disk-name">${latestEvent.subject || "Latest Notification"}</span>
                      <span class="disk-subtext">${latestEvent.description || latestEvent.message || "No message content"}</span>
                    </div>
                  </div>
                  <div class="disk-meta">
                    <span class="badge ${latestEvent.importance === "alert" ? "badge-error" : latestEvent.importance === "warning" ? "badge-warning" : "badge-online"}">
                      ${latestEvent.importance || "Info"}
                    </span>
                  </div>
                </div>
              </div>
            `
          : nothing}
      </div>
      ${canManage ? this.renderPurgeConfirmation() : nothing}
      </ha-card>
    `;
  }
}

registerDashboardCard({
  tag: NOTIFICATIONS_CARD_TAG,
  editorTag: NOTIFICATIONS_EDITOR_TAG,
  card: UnraidNotificationsCard,
  editor: UnraidNotificationsCardEditor,
  name: "Unraid Notifications Card",
  description: "View Unraid notification counts, severity alerts, and latest messages",
});
