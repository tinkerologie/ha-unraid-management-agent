import { css } from "lit";

// Classic HA theme variables win; semantic --ha-color-* tokens fill in for
// themes built only on the design tokens; literals cover a bare page.
export const themeTokens = css`
  :host {
    --unraid-primary: var(
      --primary-color,
      var(--ha-color-fill-primary-loud-resting, #03a9f4)
    );
    --unraid-accent: var(--unraid-primary);
    --unraid-online: var(
      --success-color,
      var(--ha-color-fill-success-loud-resting, #00883c)
    );
    --unraid-warning: var(
      --warning-color,
      var(--ha-color-fill-warning-loud-resting, #c94e00)
    );
    --unraid-error: var(
      --error-color,
      var(--ha-color-fill-danger-loud-resting, #db4437)
    );
    --unraid-standby: var(
      --disabled-text-color,
      var(--ha-color-text-disabled, #7a7a7a)
    );
    /* HA has no semantic info token; fall back to the primary accent. */
    --unraid-info: var(--info-color, var(--unraid-primary));
    --unraid-card-bg: var(
      --ha-card-background,
      var(--card-background-color, var(--ha-color-surface-default, #ffffff))
    );
    --unraid-border: var(
      --ha-card-border-color,
      var(--divider-color, var(--ha-color-border-neutral-quiet, #e0e0e0))
    );
    --unraid-radius: var(--ha-card-border-radius, var(--ha-border-radius-lg, 12px));
    --unraid-text: var(--primary-text-color, var(--ha-color-text-primary, #212121));
    --unraid-subtext: var(
      --secondary-text-color,
      var(--ha-color-text-secondary, #5e5e5e)
    );
    --unraid-on-primary: var(
      --text-primary-color,
      var(--ha-color-on-primary-loud, #ffffff)
    );
    --unraid-focus: var(--ha-color-focus, var(--unraid-text));
  }
`;
