import { html, nothing, type PropertyValues, type TemplateResult } from "lit";
import {
  DOCKER_CARD_TAG,
  DOCKER_EDITOR_TAG,
} from "./config";
import { BaseUnraidCard } from "./dashboard-cards-base";
import { UnraidDockerCardEditor } from "./dashboard-cards-editor";
import {
  iconTemplate,
  mdiAlertCircle,
  mdiDocker,
  mdiPower,
  mdiRestart,
  mdiViewGrid,
  mdiViewList,
} from "./icons";
import { registerDashboardCard } from "./register-dashboard-card";
import { resourceIconTemplate } from "./resource-icon";

interface ContainerItem {
  id: string;
  name: string;
  isRunning: boolean;
  switchEntityId: string;
  picture?: unknown;
  restartEntityId?: string;
  autostartEntityId?: string;
  cpuPct?: number;
  memoryUsage?: string;
  hasUpdate?: boolean;
  updateEntityId?: string;
}

function extractEntityContainerSlug(entityId: string): string {
  const objectId = entityId.split(".")[1] || "";
  return (
    objectId
      .replace(/^.*?_container_restart_/, "")
      .replace(/^.*?_docker_container_restart_/, "")
      .replace(/^.*?_container_autostart_/, "")
      .replace(/^.*?_docker_container_autostart_/, "")
      .replace(/^.*?_container_update_/, "")
      .replace(/^.*?_docker_container_update_/, "")
      .replace(/^.*?_docker_container_/, "")
      .replace(/^.*?_container_switch_/, "")
      .replace(/^docker_container_/, "")
      .replace(/^container_switch_/, "")
      .replace(/_cpu$/, "")
      .replace(/_memory_usage$/, "")
      .replace(/_memory$/, "")
      .replace(/_docker_container$/, "")
      .replace(/_container_switch$/, "")
      .replace(/^.*?_container_/, "") || objectId
  );
}

export class UnraidDockerCard extends BaseUnraidCard {
  static override editorTag = DOCKER_EDITOR_TAG;

  static override properties = {
    ...BaseUnraidCard.properties,
    _filter: { state: true },
    _viewMode: { state: true },
    _pendingAction: { state: true },
    _busy: { state: true },
    _error: { state: true },
  };

  declare _filter: "all" | "running" | "stopped" | "updates";
  declare _viewMode: "grid" | "list";

  declare private _pendingAction?: { entityId: string; name: string; action: "stop" | "restart" };
  declare private _busy: boolean;
  declare private _error: string;

  constructor() {
    super();
    this._pendingAction = undefined;
    this._busy = false;
    this._error = "";
    this._filter = "all";
    this._viewMode = "grid";
  }

  override willUpdate(changedProperties: PropertyValues<this>): void {
    super.willUpdate(changedProperties);
    if (changedProperties.has("config") && this.config.view_mode) {
      const previous = changedProperties.get("config") as
        | { view_mode?: "grid" | "list" }
        | undefined;
      if (previous?.view_mode !== this.config.view_mode) {
        this._viewMode = this.config.view_mode;
      }
    }
  }

  override updated(): void {
    const dialog = this.renderRoot.querySelector<HTMLDialogElement>("dialog");
    if (this._pendingAction && dialog && !dialog.open) dialog.showModal();
    else if (!this._pendingAction && dialog?.open) dialog.close();
  }

  private handleToggle(entityId: string, isRunning: boolean, name: string): void {
    this._error = "";
    if (isRunning) this._pendingAction = { entityId, name, action: "stop" };
    else void this.runContainerAction(entityId, "start");
  }

  private requestRestart(entityId: string, name: string): void {
    this._error = "";
    this._pendingAction = { entityId, name, action: "restart" };
  }

  private async runContainerAction(entityId: string, action: "start" | "stop" | "restart"): Promise<void> {
    if (!this.hass || this._busy) return;
    // Recheck ownership when a confirmation is accepted after a state update.
    if (!this.agentStates[entityId]) {
      this._pendingAction = undefined;
      this._error = "This container is no longer available from Unraid Management Agent.";
      return;
    }
    this._busy = true;
    this._error = "";
    try {
      await this.hass.callService(
        action === "restart" ? "button" : "switch",
        action === "restart" ? "press" : action === "start" ? "turn_on" : "turn_off",
        { entity_id: entityId }
      );
      this._pendingAction = undefined;
    } catch {
      this._error = "The container action failed. Check the server connection and try again.";
    } finally {
      this._busy = false;
    }
  }

  private renderConfirmation(): TemplateResult {
    const title = `${this._pendingAction?.action === "restart" ? "Restart" : "Stop"} container?`;
    const content = html`
      <p>${this._pendingAction?.name} will be ${this._pendingAction?.action === "restart" ? "restarted" : "stopped"}. Its services will be interrupted.</p>
      ${this._error ? html`<p role="alert">${this._error}</p>` : nothing}
    `;
    const actions = html`
      <div class="dialog-actions" slot="footer">
        <button class="btn" autofocus ?disabled=${this._busy} @click=${() => { this._pendingAction = undefined; }}>Cancel</button>
        <button class="btn btn-danger" ?disabled=${this._busy} @click=${() => {
          const action = this._pendingAction;
          if (action) void this.runContainerAction(action.entityId, action.action);
        }}>${this._busy ? "Working…" : this._pendingAction?.action === "restart" ? "Restart" : "Stop"}</button>
      </div>
    `;
    // Prefer Home Assistant's current dialog; the native fallback also works
    // before HA's lazy-loaded dialog component has been registered.
    if (customElements.get("ha-dialog")) {
      return html`<ha-dialog type="alert" width="small" .open=${!!this._pendingAction}
        .headerTitle=${title} .preventScrimClose=${this._busy}
        @closed=${() => { this._pendingAction = undefined; }}>${content}${actions}</ha-dialog>`;
    }
    return html`<dialog aria-labelledby="container-action-title"
      @cancel=${(event: Event) => { if (this._busy) event.preventDefault(); else this._pendingAction = undefined; }}
      @close=${() => { this._pendingAction = undefined; }}>
      <h2 id="container-action-title">${title}</h2>${content}${actions}
    </dialog>`;
  }

  private getContainers(): ContainerItem[] {
    const autostarts = this.getEntities("docker_container_autostart", "switch");
    const autostartIds = new Set(autostarts.map((a) => a.entity_id));
    const switches = this.getEntities("docker_container", "switch").filter(
      (s) => !autostartIds.has(s.entity_id)
    );
    const restarts = this.getEntities("docker_container_restart", "button");
    const cpus = this.getEntities("container_cpu");
    const mems = this.getEntities("container_memory_usage");
    const updates = this.getEntities("docker_container_update", "update");

    const list: ContainerItem[] = [];
    const server = this.getActiveDevice();
    const serverNames = [server?.name_by_user, server?.name].filter(
      (name): name is string => !!name
    );

    for (const sw of switches) {
      const slug = extractEntityContainerSlug(sw.entity_id);
      let cleanName = this.entityName(sw, (sw.attributes.friendly_name as string) || slug);
      // Keep the distinctive container name visible in narrow tiles. Registry
      // names and service targets remain unchanged.
      for (const name of serverNames) {
        if (!cleanName.toLowerCase().startsWith(`${name.toLowerCase()} `)) continue;
        const remainder = cleanName.slice(name.length).trimStart();
        const shortName = remainder.replace(/^(?:docker )?container\s+/i, "");
        if (shortName && shortName !== remainder) cleanName = shortName;
        break;
      }
      const isRunning = sw.state === "on";

      const restart = restarts.find(
        (r) => extractEntityContainerSlug(r.entity_id) === slug
      );
      const autostart = autostarts.find(
        (a) => extractEntityContainerSlug(a.entity_id) === slug
      );
      const cpu = cpus.find(
        (c) => extractEntityContainerSlug(c.entity_id) === slug
      );
      const mem = mems.find(
        (m) => extractEntityContainerSlug(m.entity_id) === slug
      );
      const update = updates.find(
        (u) => extractEntityContainerSlug(u.entity_id) === slug
      );

      list.push({
        id: slug,
        name: cleanName,
        isRunning,
        switchEntityId: sw.entity_id,
        picture: sw.attributes.entity_picture,
        restartEntityId: restart?.entity_id,
        autostartEntityId: autostart?.entity_id,
        cpuPct:
          cpu?.state && Number.isFinite(parseFloat(cpu.state))
            ? parseFloat(cpu.state)
            : undefined,
        memoryUsage:
          mem?.state && mem.state !== "unavailable"
            ? `${mem.state} ${mem.attributes.unit_of_measurement || "B"}`
            : undefined,
        hasUpdate: update?.state === "on",
        updateEntityId: update?.entity_id,
      });
    }

    return list.sort((a, b) => {
      if (a.isRunning && !b.isRunning) return -1;
      if (!a.isRunning && b.isRunning) return 1;
      return a.name.localeCompare(b.name);
    });
  }

  protected override render(): TemplateResult {
    const containers = this.getContainers();
    const runningCount = containers.filter((c) => c.isRunning).length;
    const stoppedCount = containers.length - runningCount;
    const updateCount = containers.filter((c) => c.hasUpdate).length;

    const checkUpdatesBtn = this.getEntity("check_container_updates", "button");

    const filtered = containers.filter((c) => {
      if (this._filter === "running") return c.isRunning;
      if (this._filter === "stopped") return !c.isRunning;
      if (this._filter === "updates") return c.hasUpdate;
      return true;
    });

    const badge = html`
      <span class="badge ${runningCount > 0 ? "badge-online" : "badge-standby"}">
        ${runningCount} Running
      </span>
      ${updateCount > 0
        ? html`
            <span class="badge badge-warning">
              ${iconTemplate(mdiAlertCircle, 12)}
              <span>${updateCount} Updates</span>
            </span>
          `
        : nothing}
    `;

    return html`
      <ha-card>
        <div class="uma-card-content">
        ${this.renderHeader(
          this.config.title || "Docker Containers",
          `Unraid Management Agent · ${runningCount} running • ${stoppedCount} stopped`,
          mdiDocker,
          badge
        )}
        <div style="display: flex; align-items: center; justify-content: space-between; gap: var(--ha-space-2, 8px); flex-wrap: wrap;">
          <div role="group" aria-label="Container status" style="display: flex; gap: var(--ha-space-1, 4px); overflow-x: auto;">
            <button
              class="tab-btn ${this._filter === "all" ? "active" : ""}"
              aria-pressed=${this._filter === "all"}
              @click=${() => (this._filter = "all")}
            >
              All (${containers.length})
            </button>
            <button
              class="tab-btn ${this._filter === "running" ? "active" : ""}"
              aria-pressed=${this._filter === "running"}
              @click=${() => (this._filter = "running")}
            >
              Running (${runningCount})
            </button>
            <button
              class="tab-btn ${this._filter === "stopped" ? "active" : ""}"
              aria-pressed=${this._filter === "stopped"}
              @click=${() => (this._filter = "stopped")}
            >
              Stopped (${stoppedCount})
            </button>
            ${updateCount > 0
              ? html`
                  <button
                    class="tab-btn ${this._filter === "updates" ? "active" : ""}"
                    style="color: var(--unraid-warning);"
                    aria-pressed=${this._filter === "updates"}
              @click=${() => (this._filter = "updates")}
                  >
                    Updates (${updateCount})
                  </button>
                `
              : nothing}
          </div>

          <div style="display: flex; align-items: center; gap: var(--ha-space-2, 8px);">
            ${checkUpdatesBtn
              ? html`
                  <button
                    class="btn"
                    title="Check for updates"
                    @click=${() => this.pressButton(checkUpdatesBtn.entity_id)}
                  >
                    Check Updates
                  </button>
                `
              : nothing}
            <button
              class="btn-icon"
              title="Toggle View Mode"
              aria-label=${this._viewMode === "grid" ? "Switch to list view" : "Switch to grid view"}
              @click=${() =>
                (this._viewMode = this._viewMode === "grid" ? "list" : "grid")}
            >
              ${iconTemplate(this._viewMode === "grid" ? mdiViewList : mdiViewGrid, 18)}
            </button>
          </div>
        </div>
        ${this._error ? html`<ha-alert alert-type="error" role="alert">${this._error}</ha-alert>` : nothing}
        ${this.renderConfirmation()}
        ${this._viewMode === "grid"
          ? html`
              <div class="container-grid">
                ${filtered.map(
                  (c) => html`
                    <div
                      class="container-tile"
                      role="group" aria-label=${c.name}
                    >
                      <div style="display: flex; align-items: center; gap: var(--ha-space-2, 8px); min-width: 0;">
                        <span class="status-dot ${c.isRunning ? "online" : "offline"}"></span>
                        ${resourceIconTemplate(this, c.picture, "grid")}
                        <button class="tile-name btn" title=${c.name} aria-label=${`Show details for ${c.name}`}
                          @click=${() => this.openMoreInfo(c.switchEntityId)}>${c.name}</button>
                      </div>
                      <div style="display: flex; align-items: center; gap: var(--ha-space-1, 4px);">
                        ${c.hasUpdate
                          ? html`<span style="color: var(--unraid-warning);">${iconTemplate(mdiAlertCircle, 14)}</span>`
                          : nothing}
                        ${c.restartEntityId
                          ? html`
                              <button
                                class="btn-icon btn-compact"
                                title="Restart ${c.name}" aria-label=${`Restart ${c.name}`} ?disabled=${this._busy}
                                @click=${(e: Event) => {
                                  e.stopPropagation();
                                  this.requestRestart(c.restartEntityId!, c.name);
                                }}
                              >
                                ${iconTemplate(mdiRestart, 14)}
                              </button>
                            `
                          : nothing}
                        <button
                          class="btn-icon btn-compact"
                          style="color: ${c.isRunning ? "var(--unraid-online)" : "var(--unraid-subtext)"};"
                          title="${c.isRunning ? "Stop" : "Start"} ${c.name}"
                          aria-label=${`${c.isRunning ? "Stop" : "Start"} ${c.name}`} ?disabled=${this._busy}
                          @click=${(e: Event) => {
                            e.stopPropagation();
                            this.handleToggle(c.switchEntityId, c.isRunning, c.name);
                          }}
                        >
                          ${iconTemplate(mdiPower, 14)}
                        </button>
                      </div>
                    </div>
                  `
                )}
              </div>
            `
          : html`
              <div class="item-list">
                ${filtered.map(
                  (c) => html`
                    <div class="list-row">
                      <div class="row-left">
                        <span class="status-dot ${c.isRunning ? "online" : "offline"}"></span>
                        ${resourceIconTemplate(this, c.picture, "row")}
                        <span style="font-weight: var(--ha-font-weight-bold, 700); min-width: 0; flex: 1 1 90px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">
                          ${c.name}
                        </span>
                        ${c.cpuPct !== undefined
                          ? html`<span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">${c.cpuPct}% CPU</span>`
                          : nothing}
                        ${c.memoryUsage
                          ? html`<span style="font-size: var(--ha-font-size-s, 12px); color: var(--unraid-subtext);">${c.memoryUsage}</span>`
                          : nothing}
                      </div>
                      <div class="row-right">
                        ${c.hasUpdate
                          ? html`
                              <span class="badge badge-warning">Update Available</span>
                            `
                          : nothing}
                        ${c.restartEntityId
                          ? html`
                              <button
                                class="btn btn-compact"
                                aria-label=${`Restart ${c.name}`} ?disabled=${this._busy}
                                @click=${() => this.requestRestart(c.restartEntityId!, c.name)}
                              >
                                ${iconTemplate(mdiRestart, 13)}
                                <span>Restart</span>
                              </button>
                            `
                          : nothing}
                        <button
                          class="btn btn-compact ${c.isRunning ? "" : "btn-primary"}"
                          aria-label=${`${c.isRunning ? "Stop" : "Start"} ${c.name}`} ?disabled=${this._busy}
                          @click=${() => this.handleToggle(c.switchEntityId, c.isRunning, c.name)}
                        >
                          ${iconTemplate(mdiPower, 13)}
                          <span>${c.isRunning ? "Stop" : "Start"}</span>
                        </button>
                      </div>
                    </div>
                  `
                )}
              </div>
            `}
      </div>
      </ha-card>
    `;
  }
}

registerDashboardCard({
  tag: DOCKER_CARD_TAG,
  editorTag: DOCKER_EDITOR_TAG,
  card: UnraidDockerCard,
  editor: UnraidDockerCardEditor,
  name: "Unraid Docker Containers Card",
  description: "Monitor, start, stop, restart, and update Docker containers in grid or list view.",
});
