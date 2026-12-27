# Recipes

Each recipe is a complete automation. To use one, go to *Settings > Automations &
scenes*, create an automation, open the three-dot menu, choose *Edit in YAML* and
paste.

`notify.notify` sends to your notification services: replace it with the one of
your phone, such as `notify.mobile_app_my_phone`.

## Warn me the evening before a red day

Only when the forecast is reliable:

```yaml
alias: Warn me the evening before a red day
triggers:
  - trigger: time
    at: "20:00:00"
conditions:
  - condition: state
    entity_id: sensor.open_dpe_tempo_j1
    state: rouge
  - condition: template
    value_template: "{{ state_attr('sensor.open_dpe_tempo_j1', 'reliable') }}"
actions:
  - action: notify.notify
    data:
      message: >-
        Tomorrow is probably a red day
        ({{ (state_attr('sensor.open_dpe_tempo_j1', 'probability') * 100) | round }} %).
```

## Tell me when a red day appears in the forecast

```yaml
alias: Tell me when a red day appears in the forecast
triggers:
  - trigger: state
    entity_id: sensor.open_dpe_tempo_next_red
    not_from: unavailable
    not_to:
      - unknown
      - unavailable
conditions:
  - condition: template
    value_template: "{{ state_attr('sensor.open_dpe_tempo_next_red', 'reliable') }}"
actions:
  - action: notify.notify
    data:
      message: >-
        Red day forecast in
        {{ state_attr('sensor.open_dpe_tempo_next_red', 'days_until') }} days,
        on {{ states('sensor.open_dpe_tempo_next_red') }}.
```

## Run the dishwasher the night before a red day

Replace `switch.dishwasher` with your appliance:

```yaml
alias: Run the dishwasher the night before a red day
triggers:
  - trigger: time
    at: "22:30:00"
conditions:
  - condition: state
    entity_id: sensor.open_dpe_tempo_j1
    state: rouge
actions:
  - action: switch.turn_on
    target:
      entity_id: switch.dishwasher
```
