# Open DPE for Home Assistant

[![Release](https://img.shields.io/github/v/release/GhislainC/ha-open-dpe)](https://github.com/GhislainC/ha-open-dpe/releases/latest)
[![HACS](https://img.shields.io/badge/HACS-custom-41BDF5)](https://hacs.xyz/)
[![Validate](https://github.com/GhislainC/ha-open-dpe/actions/workflows/validate.yaml/badge.svg?branch=main)](https://github.com/GhislainC/ha-open-dpe/actions/workflows/validate.yaml)
[![Coverage](https://codecov.io/gh/GhislainC/ha-open-dpe/graph/badge.svg)](https://codecov.io/gh/GhislainC/ha-open-dpe)
[![Licence](https://img.shields.io/github/license/GhislainC/ha-open-dpe)](LICENSE)

**Know the colour of the next EDF Tempo days in Home Assistant.** The
[Tempo colour forecast](https://open-dpe.fr/tempo-forecast/) of open-dpe.fr: the
probable colour (blue, white, red) several days ahead, so that you can move your
consumption before a red day.

[**Documentation**](https://ghislainc.github.io/ha-open-dpe/) · [**En français**](https://ghislainc.github.io/ha-open-dpe/fr/)

> This is an estimate, not the official colour, which RTE announces the day
> before. This project is not affiliated with Home Assistant, Open DPE, EDF or
> RTE.

![A dashboard with the forecast of the next days](https://raw.githubusercontent.com/GhislainC/ha-open-dpe/main/docs/en/images/dashboard.png)

## Features

- **[A sensor per day](https://ghislainc.github.io/ha-open-dpe/entities/)**, up to 12 days ahead, with the probability
  of each colour.
- **[The trend of each day](https://ghislainc.github.io/ha-open-dpe/entities/#trend)**, to see whether a red day is becoming more or
  less likely.
- **[The next red and white days](https://ghislainc.github.io/ha-open-dpe/entities/)**, as dates.
- **[A reliability flag](https://ghislainc.github.io/ha-open-dpe/entities/#reliability)**, with a threshold you
  choose, to act only on clear forecasts.
- **[Dashboard cards](https://ghislainc.github.io/ha-open-dpe/dashboards/)** and **[automations](https://ghislainc.github.io/ha-open-dpe/recipes/)** ready
  to copy.
- **Set up from the user interface**, without account or key, in English and
  French.

<!-- ha-marketplace:exclude-start -->

## Installation

Requires Home Assistant 2026.11.0 or later.

[![Open this repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GhislainC&repository=ha-open-dpe&category=integration)

1. Download **Open DPE** in HACS, then restart Home Assistant.
2. Add **Open DPE** in *Settings > Devices & services*.

[Full instructions](https://ghislainc.github.io/ha-open-dpe/installation/), also to install by hand.

<!-- ha-marketplace:exclude-end -->

## En français

La prévision des couleurs Tempo d'open-dpe.fr dans Home Assistant : la couleur
probable des jours Tempo d'EDF plusieurs jours à l'avance. Il s'agit d'une
estimation, pas de la couleur officielle, et ce projet n'est affilié ni à Home
Assistant, ni à Open DPE, ni à EDF, ni à RTE.
**[Lire la documentation en français](https://ghislainc.github.io/ha-open-dpe/fr/)**.

<!-- ha-marketplace:exclude-start -->

## Contributing

Bug reports, ideas and pull requests are welcome: see
[CONTRIBUTING.md](CONTRIBUTING.md).

<!-- ha-marketplace:exclude-end -->

## Licence

The code is under the [MIT licence](LICENSE). The forecast data is published by
[Open DPE](https://open-dpe.fr/) under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
`tests/fixtures/tempo_days.json` is a copy of it saved on 26 December 2026.
