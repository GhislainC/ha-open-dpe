# Sensors

| Entity | State | Attributes |
|---|---|---|
| `sensor.open_dpe_tempo_j1` … `_j9` (up to `_j12`) | `bleu`, `blanc` or `rouge` | `date`, `probability`, `probability_bleu`, `probability_blanc`, `probability_rouge`, `margin`, `reliable`, `change_bleu`, `change_blanc`, `change_rouge`, `history` |
| `sensor.open_dpe_tempo_forecast` | number of days forecast | `days` (all of them, with the attributes above and `color`), `fetched_at`, `published_at` |
| `sensor.open_dpe_tempo_next_red` | date of the next forecast red day | `probability`, `reliable`, `days_until` |
| `sensor.open_dpe_tempo_next_white` | date of the next forecast white day | `probability`, `reliable`, `days_until` |

![The sensors of Open DPE in Home Assistant](images/entities.png)

The states are shown translated (*Blue*, *White*, *Red*). In automations, use
`bleu`, `blanc` and `rouge`.

## Days

Days start at 6:00, like Tempo days. J+1 (shown as D+1) is the Tempo day after
the running one, so before 6:00 it is the day starting that morning.
`days_until` counts the same way.

A day the forecast does not reach has the state `unknown`.

## Reliability

Probabilities go from 0 to 1. `margin` is the lead of the most probable colour
over the second. A day is `reliable` when its `margin` reaches the
[threshold](configuration.md#choose-a-threshold), 15 % by default (a `margin` of
0.15). For example:

```yaml
date: "2027-01-02"
probability: 0.6
probability_bleu: 0.4
probability_blanc: 0.6
probability_rouge: 0
margin: 0.2
reliable: true
```

A next red or white day can be an unreliable one: check `reliable` before acting
on it. The state is `unknown` when none is forecast.

## Trend

The site revises its forecast of a date until that day comes.

- `change_bleu`, `change_blanc` and `change_rouge` are the change of each
  probability since the previous publication: `0.2` means 20 points more.
- `history` lists what each publication said about that date, oldest first:
  `published_at` and the three probabilities.

The trend follows the date: what J+2 showed yesterday, J+1 shows today.

The integration builds the history itself, so it starts when you install it. The
changes are empty until a date has two records. A publication which changes no
upcoming day is not recorded. The history is kept across restarts, and deleted
with the integration.

The integration only sees what it reads every hour. A publication replaced before
the next reading is missed, as are those made while Home Assistant is stopped.

`published_at` is when the site published the forecast. If the site does not say,
it is when Home Assistant read it.

## Updates

The site publishes at about 7:00 and 15:00, and the integration reads it every
hour. If the site cannot be reached, the last forecast is kept for 24 hours, then
the entities become unavailable. The forecast itself is not kept across a
restart.
