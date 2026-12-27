# Installation

Requires Home Assistant 2026.11.0 or later.

## Download

=== "With HACS"

    [![Open this repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GhislainC&repository=ha-open-dpe&category=integration)

    Use this button to open the repository in [HACS](https://hacs.xyz/),
    download **Open DPE**, then restart Home Assistant.

=== "By hand"

    Unzip `open_dpe.zip` from the
    [latest release](https://github.com/GhislainC/ha-open-dpe/releases/latest)
    into `custom_components/open_dpe` in your configuration folder, then restart
    Home Assistant.

Then [add and configure the integration](configuration.md).

## Remove

1. In *Settings > Devices & services > Open DPE*, delete the integration.
2. Remove **Open DPE** in HACS, or delete `custom_components/open_dpe`.
3. Restart Home Assistant.

Automations and cards which use its sensors stop working.
