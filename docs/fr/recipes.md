# Exemples d'automatisations

Chaque exemple est une automatisation complète. Pour l'utiliser, allez dans
*Paramètres > Automatisations et scènes*, créez une automatisation, ouvrez le
menu à trois points, choisissez *Modifier en YAML* et collez.

`notify.notify` envoie à vos services de notification : remplacez-le par celui de
votre téléphone, par exemple `notify.mobile_app_mon_telephone`.

## Me prévenir la veille d'un jour rouge

Seulement quand la prévision est fiable :

```yaml
alias: Me prévenir la veille d'un jour rouge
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
        Demain sera probablement un jour rouge
        ({{ (state_attr('sensor.open_dpe_tempo_j1', 'probability') * 100) | round }} %).
```

## Me signaler un jour rouge qui apparaît dans la prévision

Une fois par jour rouge, dès que sa prévision est fiable :

```yaml
alias: Me signaler un jour rouge qui apparaît dans la prévision
triggers:
  - trigger: state
    entity_id: sensor.open_dpe_tempo_next_red
conditions:
  - condition: template
    value_template: >-
      {{ state_attr('sensor.open_dpe_tempo_next_red', 'reliable') == true
         and trigger.from_state is not none
         and trigger.from_state.state != 'unavailable'
         and (trigger.from_state.state != trigger.to_state.state
              or not trigger.from_state.attributes.get('reliable')) }}
actions:
  - action: notify.notify
    data:
      message: >-
        Jour rouge prévu dans
        {{ state_attr('sensor.open_dpe_tempo_next_red', 'days_until') }} jours,
        le {{ as_datetime(states('sensor.open_dpe_tempo_next_red')).strftime('%d/%m') }}.
```

## Lancer le lave-vaisselle la veille d'un jour rouge

Remplacez `switch.dishwasher` par votre appareil :

```yaml
alias: Lancer le lave-vaisselle la veille d'un jour rouge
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
