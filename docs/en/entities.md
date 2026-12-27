# Sensors

| Entity | State | Attributes |
|---|---|---|
| `sensor.open_dpe_tempo_j1` … `_j9` (up to `_j12`) | `bleu`, `blanc` or `rouge` | `date`, `probability`, `probability_bleu`, `probability_blanc`, `probability_rouge`, `margin`, `reliable` |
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

## Updates

The site publishes at about 7:00 and 15:00, and the integration reads it every
hour. If the site cannot be reached, the last forecast is kept for 24 hours, then
the entities become unavailable. It is not kept across a restart.
