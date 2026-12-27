# Dépannage

## « Impossible de joindre open-dpe.fr » à l'ajout de l'intégration

Vérifiez l'accès à Internet de Home Assistant, et que
[open-dpe.fr](https://open-dpe.fr/tempo-forecast/) s'ouvre. Puis réessayez.

## « open-dpe.fr n'a pas renvoyé de prévision valide »

Le site a répondu autre chose qu'une prévision. Réessayez plus tard. Si cela
dure, [ouvrez un ticket](https://github.com/GhislainC/ha-open-dpe/issues/new/choose),
en français si vous préférez.

## Les capteurs sont indisponibles

Le site n'a pas pu être lu depuis 24 heures, ou depuis le redémarrage de Home
Assistant.

## Un capteur est `unknown`

La prévision n'atteint pas ce jour, ou aucun jour rouge ou blanc n'est prévu.

## La couleur était fausse

C'est une estimation. La prévision vient
d'[open-dpe.fr](https://open-dpe.fr/tempo-forecast/) : cette intégration ne fait
que la lire, une couleur fausse ne peut pas être corrigée ici.

## Signaler un problème

Sur l'intégration, ouvrez le menu à trois points, choisissez *Télécharger les
diagnostics*, puis joignez le fichier à votre
[ticket](https://github.com/GhislainC/ha-open-dpe/issues/new/choose).
