# Dashboards

These cards are built into Home Assistant: nothing else to install. To add one,
edit a dashboard, select *Add card*, choose *Manual* and paste.

![The two cards below on a dashboard](images/dashboard.png)

## The whole forecast

```yaml
type: markdown
title: Tempo forecast
content: |
  {% set icons = {'bleu': '🔵', 'blanc': '⚪', 'rouge': '🔴'} %}
  {% set names = {'bleu': 'Blue', 'blanc': 'White', 'rouge': 'Red'} %}
  | Day | Colour | Probability |
  |---|---|---|
  {% for day in state_attr('sensor.open_dpe_tempo_forecast', 'days') or [] -%}
  | {{ as_datetime(day.date).strftime('%a %d/%m') }} | {{ icons[day.color] }} {{ names[day.color] }} | {{ (day.probability * 100) | round }} %{{ '' if day.reliable else ' (uncertain)' }} |
  {% endfor %}
```

## The next days

The card below shows three days. Remove the rows beyond your
[number of days](configuration.md).

```yaml
type: entities
title: Next days
entities:
  - entity: sensor.open_dpe_tempo_j1
    name: D+1
  - entity: sensor.open_dpe_tempo_j2
    name: D+2
  - entity: sensor.open_dpe_tempo_j3
    name: D+3
  - entity: sensor.open_dpe_tempo_next_red
    name: Next red day
  - entity: sensor.open_dpe_tempo_next_white
    name: Next white day
```
