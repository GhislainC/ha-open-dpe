# Tableaux de bord

Ces cartes sont fournies avec Home Assistant : rien d'autre à installer. Pour en
ajouter une, modifiez un tableau de bord, sélectionnez *Ajouter une carte*,
choisissez *Manuel* et collez.

![Les deux cartes ci-dessous sur un tableau de bord](images/dashboard.png)

## Toute la prévision

```yaml
type: markdown
title: Prévision Tempo
content: |
  {% set icons = {'bleu': '🔵', 'blanc': '⚪', 'rouge': '🔴'} %}
  {% set jours = ['lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.', 'dim.'] %}
  | Jour | Couleur | Probabilité |
  |---|---|---|
  {% for day in state_attr('sensor.open_dpe_tempo_forecast', 'days') or [] -%}
  {% set date = as_datetime(day.date) -%}
  | {{ jours[date.weekday()] }} {{ date.strftime('%d/%m') }} | {{ icons[day.color] }} {{ day.color | capitalize }} | {{ (day.probability * 100) | round }} %{{ '' if day.reliable else ' (incertain)' }} |
  {% endfor %}
```

## Les prochains jours

La carte ci-dessous montre trois jours. Retirez les lignes au-delà de votre
[nombre de jours](configuration.md).

```yaml
type: entities
title: Prochains jours
entities:
  - entity: sensor.open_dpe_tempo_j1
    name: J+1
  - entity: sensor.open_dpe_tempo_j2
    name: J+2
  - entity: sensor.open_dpe_tempo_j3
    name: J+3
  - entity: sensor.open_dpe_tempo_next_red
    name: Prochain jour rouge
  - entity: sensor.open_dpe_tempo_next_white
    name: Prochain jour blanc
```
