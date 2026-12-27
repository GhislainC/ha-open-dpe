# Open DPE for Home Assistant

The [Tempo colour forecast](https://open-dpe.fr/tempo-forecast/) of open-dpe.fr
in Home Assistant: the probable colour (blue, white, red) of EDF Tempo days
several days ahead.

!!! warning "An estimate"

    This is not the official colour, which RTE announces the day before. This
    project is not affiliated with Home Assistant, Open DPE, EDF or RTE.

![A dashboard with the forecast of the next days](images/dashboard.png)

## What is Tempo?

[Tempo](https://particulier.edf.fr/fr/accueil/gestion-contrat/options/tempo.html)
is an EDF electricity tariff. Each day has a colour, which sets the price of the
kilowatt-hour: there are 300 blue days a year, 43 white and 22 red. Red days are
in winter and are the most expensive. Knowing them ahead lets you move your
consumption.

## What you get

- [Sensors](entities.md) with the colour and the probabilities of each day ahead.
- The date of the next forecast red and white days.
- A [reliability](entities.md#reliability) flag, to act only when the forecast is
  clear.
- [Dashboard cards](dashboards.md) and [automations](recipes.md) ready to copy.

## Start here

1. [Install the integration](installation.md).
2. [Configure it](configuration.md).

Requires Home Assistant 2026.11.0 or later.

## Data

The forecast is published by [Open DPE](https://open-dpe.fr/) under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
