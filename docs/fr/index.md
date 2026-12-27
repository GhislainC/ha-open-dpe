# Open DPE pour Home Assistant

La [prévision des couleurs Tempo](https://open-dpe.fr/tempo-forecast/)
d'open-dpe.fr dans Home Assistant : la couleur probable (bleu, blanc, rouge) des
jours Tempo d'EDF plusieurs jours à l'avance.

!!! warning "Une estimation"

    Ce n'est pas la couleur officielle, annoncée par RTE la veille. Ce projet
    n'est affilié ni à Home Assistant, ni à Open DPE, ni à EDF, ni à RTE.

![Un tableau de bord avec la prévision des prochains jours](images/dashboard.png)

## Qu'est-ce que Tempo ?

[Tempo](https://particulier.edf.fr/fr/accueil/gestion-contrat/options/tempo.html)
est une option tarifaire d'EDF. Chaque jour a une couleur, qui fixe le prix du
kilowattheure : il y a 300 jours bleus par an, 43 blancs et 22 rouges. Les jours
rouges sont en hiver et sont les plus chers. Les connaître à l'avance permet de
déplacer sa consommation.

## Ce que vous obtenez

- Des [capteurs](entities.md) avec la couleur et les probabilités de chaque jour à
  venir.
- La date des prochains jours rouge et blanc prévus.
- Un indicateur de [fiabilité](entities.md#fiabilite), pour n'agir que quand la
  prévision est nette.
- Des [cartes](dashboards.md) et des [automatisations](recipes.md) prêtes à
  copier.

## Pour commencer

1. [Installez l'intégration](installation.md).
2. [Configurez-la](configuration.md).

Nécessite Home Assistant 2026.11.0 ou plus récent.

## Données

La prévision est publiée par [Open DPE](https://open-dpe.fr/) sous licence
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr).
