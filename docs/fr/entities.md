# Capteurs

| Entité | État | Attributs |
|---|---|---|
| `sensor.open_dpe_tempo_j1` à `_j9` (jusqu'à `_j12`) | `bleu`, `blanc` ou `rouge` | `date`, `probability`, `probability_bleu`, `probability_blanc`, `probability_rouge`, `margin`, `reliable`, `change_bleu`, `change_blanc`, `change_rouge`, `history` |
| `sensor.open_dpe_tempo_forecast` | nombre de jours prévus | `days` (tous, avec les attributs ci-dessus et `color`), `fetched_at`, `published_at` |
| `sensor.open_dpe_tempo_next_red` | date du prochain jour rouge prévu | `probability`, `reliable`, `days_until` |
| `sensor.open_dpe_tempo_next_white` | date du prochain jour blanc prévu | `probability`, `reliable`, `days_until` |

![Les capteurs d'Open DPE dans Home Assistant](images/entities.png)

## Jours

Comme les jours Tempo, les jours changent à 6 h. J+1 est le jour Tempo qui suit
celui en cours : avant 6 h, c'est donc le jour qui commence ce matin-là.
`days_until` compte de la même façon.

Un jour que la prévision n'atteint pas est `unknown`.

## Fiabilité

Les probabilités vont de 0 à 1. `margin` est l'avance de la couleur la plus
probable sur la deuxième. Un jour est fiable (`reliable`) quand sa `margin`
atteint le [seuil](configuration.md#choisir-un-seuil), 15 % par défaut (une
`margin` de 0,15). Par exemple :

```yaml
date: "2027-01-02"
probability: 0.6
probability_bleu: 0.4
probability_blanc: 0.6
probability_rouge: 0
margin: 0.2
reliable: true
```

Le prochain jour rouge ou blanc peut être peu fiable : vérifiez `reliable` avant
d'agir. L'état est `unknown` quand aucun n'est prévu.

## Tendance

Le site révise la prévision d'une date jusqu'à ce que ce jour arrive.

- `change_bleu`, `change_blanc` et `change_rouge` sont la variation de chaque
  probabilité depuis la publication précédente : `0.2` signifie 20 points de
  plus.
- `history` liste ce que chaque publication disait de cette date, de la plus
  ancienne à la plus récente : `published_at` et les trois probabilités.

La tendance suit la date : ce que J+2 montrait hier, J+1 le montre aujourd'hui.

L'intégration construit elle-même l'historique, qui commence donc à
l'installation. Les variations sont vides tant qu'une date n'a pas deux relevés.
Une publication qui ne change aucun jour à venir n'est pas relevée. L'historique
est conservé après un redémarrage, et supprimé avec l'intégration.

L'intégration ne voit que ce qu'elle lit toutes les heures. Une publication
remplacée avant la lecture suivante est manquée, comme celles faites pendant que
Home Assistant est arrêté.

`published_at` est l'heure à laquelle le site a publié la prévision. S'il ne la
donne pas, c'est celle à laquelle Home Assistant l'a lue.

## Mises à jour

Le site publie vers 7 h et 15 h, et l'intégration le lit toutes les heures. Si le
site est injoignable, la dernière prévision est conservée 24 heures, puis les
entités deviennent indisponibles. La prévision elle-même n'est pas
conservée après un redémarrage.
