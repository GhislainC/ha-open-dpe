# Open DPE for Home Assistant

[![Coverage](https://codecov.io/gh/GhislainC/ha-open-dpe/graph/badge.svg)](https://codecov.io/gh/GhislainC/ha-open-dpe)

The [Tempo colour forecast](https://open-dpe.fr/tempo-forecast/) of open-dpe.fr in Home Assistant: the probable colour (blue, white, red) of EDF Tempo days several days ahead.

[Français](#français)

> This is an estimate, not the official colour, which RTE announces the day before. This project is not affiliated with Home Assistant, Open DPE, EDF or RTE.

<!-- ha-marketplace:exclude-start -->

## Install

Needs Home Assistant 2026.11.0 or later.

- **HACS:** use this button to open the repository in HACS, download *Open DPE*, restart.

  [![Open this repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GhislainC&repository=ha-open-dpe&category=integration)

- **By hand:** unzip `open_dpe.zip` from the [latest release](https://github.com/GhislainC/ha-open-dpe/releases/latest) into `custom_components/open_dpe` in your configuration folder, restart.

<!-- ha-marketplace:exclude-end -->

## Set up

*Settings → Devices & services → Add integration → Open DPE*, then choose:

- **Number of days:** how many daily colour sensors to create, from 1 to 12 (9 by default).
- **Reliability threshold:** how far ahead of the second colour the most probable one must be for a day to be `reliable`, from 0 to 100 % (15 % by default).

To change them later, use *Configure* on the integration. Lowering the number of days removes the sensors of the days beyond, so automations which use them stop working. The other sensors always cover the whole forecast.

## Entities

| Entity | State | Attributes |
|---|---|---|
| `sensor.open_dpe_tempo_j1` … `_j9` (up to `_j12`) | `bleu`, `blanc` or `rouge` | `date`, `probability`, `probability_bleu`, `probability_blanc`, `probability_rouge`, `margin`, `reliable` |
| `sensor.open_dpe_tempo_forecast` | number of days forecast | `days` (all of them, with the attributes above and `color`), `fetched_at`, `published_at` |
| `sensor.open_dpe_tempo_next_red` | date of the next forecast red day | `probability`, `reliable`, `days_until` |
| `sensor.open_dpe_tempo_next_white` | date of the next forecast white day | `probability`, `reliable`, `days_until` |

- **Probabilities** go from 0 to 1. `margin` is the lead of the most probable colour over the second; a day is `reliable` when its `margin` reaches the threshold, 15 % by default (a `margin` of 0.15).
- **A day the forecast does not reach** has the state `unknown`.
- **Days start at 6:00**, like Tempo days. J+1 is the Tempo day after the running one, so before 6:00 it is the day starting that morning. `days_until` counts the same way.
- **A next red or white day** can be an unreliable one: check `reliable` before acting on it. The state is `unknown` when none is forecast.
- **Updates:** the site publishes at about 7:00 and 15:00, and the integration reads it every hour. If the site cannot be reached, the last forecast is kept for 24 hours, then the entities become unavailable. It is not kept across a restart.

### History

`_j1` to `_j9` describe another day every morning, so their attributes are not recorded. Their states still are: an integration cannot exclude them itself. To do so, add this to `configuration.yaml` (merge it with your `recorder:` section if you have one), then restart:

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.open_dpe_tempo_j*
```

Use `sensor.open_dpe_*` to exclude all the sensors. Adapt the pattern if you renamed them.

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

<!-- ha-marketplace:exclude-start -->

## Contributing

Bug reports, ideas and pull requests are welcome: see
[CONTRIBUTING.md](CONTRIBUTING.md).

<!-- ha-marketplace:exclude-end -->

## Licence

The code is under the [MIT licence](LICENSE). The forecast data is published by [Open DPE](https://open-dpe.fr/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); `tests/fixtures/tempo_days.json` is a copy of it saved on 26 December 2026.

---

## Français

La [prévision des couleurs Tempo](https://open-dpe.fr/tempo-forecast/) d'open-dpe.fr dans Home Assistant : la couleur probable (bleu, blanc, rouge) des jours Tempo d'EDF plusieurs jours à l'avance.

> Il s'agit d'une estimation, pas de la couleur officielle, annoncée par RTE la veille. Ce projet n'est affilié ni à Home Assistant, ni à Open DPE, ni à EDF, ni à RTE.

<!-- ha-marketplace:exclude-start -->

**Installation** (Home Assistant 2026.11.0 ou plus récent) : ouvrez le dépôt dans HACS avec ce bouton, téléchargez *Open DPE*, puis redémarrez.

[![Ouvrir ce dépôt dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GhislainC&repository=ha-open-dpe&category=integration)

<!-- ha-marketplace:exclude-end -->

**Configuration :** *Paramètres → Appareils et services → Ajouter une intégration → Open DPE*. Choisissez le nombre de jours, c'est-à-dire de capteurs de couleur quotidiens, de 1 à 12 (9 par défaut), et le seuil de fiabilité, de 0 à 100 % (15 % par défaut). Ils se changent ensuite avec *Configurer* sur l'intégration. Réduire le nombre de jours supprime les capteurs des jours au-delà : les automatisations qui les utilisent ne fonctionnent plus. Les autres capteurs couvrent toujours toute la prévision.

**Entités :**

- `sensor.open_dpe_tempo_j1` à `_j9` (jusqu'à `_j12`) : couleur prévue de J+1 à J+9, avec les probabilités. Un jour que la prévision n'atteint pas est `unknown`.
- `sensor.open_dpe_tempo_forecast` : toute la prévision dans l'attribut `days`, pour les cartes.
- `sensor.open_dpe_tempo_next_red` et `_next_white` : date du prochain jour rouge ou blanc prévu.

Comme les jours Tempo, les jours changent à 6 h : J+1 est le jour Tempo qui suit celui en cours. Une prévision est dite fiable (`reliable`) quand sa couleur la plus probable devance la suivante d'au moins le seuil choisi, 15 % par défaut (une `margin` de 0,15). Si le site est injoignable, la dernière prévision est conservée 24 heures.

**Historique :** les attributs de `_j1` à `_j9` ne sont pas enregistrés, leurs états le sont. Pour les exclure aussi, ajoutez à `configuration.yaml` (à fusionner avec une section `recorder:` existante), puis redémarrez :

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.open_dpe_tempo_j*
```
