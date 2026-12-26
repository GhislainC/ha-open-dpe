# Open DPE for Home Assistant

The [Tempo colour forecast](https://open-dpe.fr/tempo-forecast/) of open-dpe.fr in Home Assistant: the probable colour (blue, white, red) of EDF Tempo days several days ahead.

[Français](#français)

> This is an estimate, not the official colour, which RTE announces the day before. This project is not affiliated with Home Assistant, Open DPE, EDF or RTE.

## Install

Needs Home Assistant 2026.11.0 or later.

- **HACS:** add `https://github.com/GhislainC/ha-open-dpe` as a custom repository of type *Integration*, install *Open DPE*, restart.
- **By hand:** unzip `open_dpe.zip` from the [latest release](https://github.com/GhislainC/ha-open-dpe/releases/latest) into `custom_components/open_dpe` in your configuration folder, restart.

Then *Settings → Devices & services → Add integration → Open DPE*. There is nothing to fill in.

## Entities

| Entity | State | Attributes |
|---|---|---|
| `sensor.open_dpe_tempo_j1` … `_j9` | `bleu`, `blanc` or `rouge` | `date`, `probability`, `probability_bleu`, `probability_blanc`, `probability_rouge`, `margin`, `reliable` |
| `sensor.open_dpe_tempo_forecast` | number of days forecast | `days` (all of them, with the attributes above and `color`), `fetched_at`, `published_at` |
| `sensor.open_dpe_tempo_next_red` | date of the next forecast red day | `probability`, `reliable`, `days_until` |
| `sensor.open_dpe_tempo_next_white` | date of the next forecast white day | `probability`, `reliable`, `days_until` |

- **Probabilities** go from 0 to 1. `margin` is the lead of the most probable colour over the second; a day is `reliable` from 0.15.
- **Days start at 6:00**, like Tempo days. J+1 is the Tempo day after the running one, so before 6:00 it is the day starting that morning. `days_until` counts the same way.
- **A next red or white day** can be an unreliable one: check `reliable` before acting on it. The state is `unknown` when none is forecast.
- **Updates:** the site publishes at about 7:00 and 15:00, and the integration reads it every hour. If the site cannot be reached, the last forecast is kept for 24 hours, then the entities become unavailable. It is not kept across a restart.

### Example

Notify the evening before a probable red day:

```yaml
triggers:
  - trigger: time
    at: "20:00:00"
conditions:
  - condition: state
    entity_id: sensor.open_dpe_tempo_j1
    state: rouge
actions:
  - action: notify.notify
    data:
      message: >-
        Tomorrow is probably a red day
        ({{ (state_attr('sensor.open_dpe_tempo_j1', 'probability') * 100) | round }} %).
```

## Development

With [uv](https://docs.astral.sh/uv/), which creates the environment on the
first run:

```shell
uv run pytest
uv run ruff check
uv run ruff format
uv run ty check
```

[prek](https://github.com/j178/prek) runs the linters, the formatter and the type
checker before each commit:

```shell
uv run prek install
uv run prek run --all-files
```

The tests also run on each new Home Assistant beta and release, and an issue is
opened if they fail.

The JSON format of the live feed is checked every day too, and an issue is opened
if it changes. To run that check:

```shell
curl -sSfL -o feed.json https://open-dpe.fr/assets/tempo_days.json
OPEN_DPE_FEED=feed.json uv run pytest tests/test_live_feed.py
```

## Releasing

Changes reach `main` through squash merged pull requests. Each has one label,
which sets its section in the release notes and the next version:
`breaking-change` or `enhancement` (minor version), `bug`, `documentation`,
`maintenance` or `dependencies` (patch version), or `skip-changelog`.

Release Drafter keeps a draft release up to date. Publishing it is the release:
a workflow writes the version of the tag in `manifest.json` and attaches the zip
which HACS installs.

## Licence

The code is under the [MIT licence](LICENSE). The forecast data is published by [Open DPE](https://open-dpe.fr/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); `tests/fixtures/tempo_days.json` is a copy of it saved on 26 December 2026.

---

## Français

La [prévision des couleurs Tempo](https://open-dpe.fr/tempo-forecast/) d'open-dpe.fr dans Home Assistant : la couleur probable (bleu, blanc, rouge) des jours Tempo d'EDF plusieurs jours à l'avance.

> Il s'agit d'une estimation, pas de la couleur officielle, annoncée par RTE la veille. Ce projet n'est affilié ni à Home Assistant, ni à Open DPE, ni à EDF, ni à RTE.

**Installation** (Home Assistant 2026.11.0 ou plus récent) : ajoutez `https://github.com/GhislainC/ha-open-dpe` comme dépôt personnalisé HACS de type *Intégration*, installez *Open DPE*, redémarrez, puis *Paramètres → Appareils et services → Ajouter une intégration → Open DPE*.

**Entités :**

- `sensor.open_dpe_tempo_j1` à `_j9` : couleur prévue de J+1 à J+9, avec les probabilités.
- `sensor.open_dpe_tempo_forecast` : toute la prévision dans l'attribut `days`, pour les cartes.
- `sensor.open_dpe_tempo_next_red` et `_next_white` : date du prochain jour rouge ou blanc prévu.

Comme les jours Tempo, les jours changent à 6 h : J+1 est le jour Tempo qui suit celui en cours. Une prévision est dite fiable (`reliable`) quand sa couleur la plus probable devance la suivante d'au moins 0,15. Si le site est injoignable, la dernière prévision est conservée 24 heures.
