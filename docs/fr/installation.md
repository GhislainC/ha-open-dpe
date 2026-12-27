# Installation

Nécessite Home Assistant 2026.11.0 ou plus récent.

## Télécharger

=== "Avec HACS"

    [![Ouvrir ce dépôt dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=GhislainC&repository=ha-open-dpe&category=integration)

    Ouvrez le dépôt dans [HACS](https://hacs.xyz/) avec ce bouton, téléchargez
    **Open DPE**, puis redémarrez Home Assistant.

=== "À la main"

    Décompressez `open_dpe.zip` de la
    [dernière version](https://github.com/GhislainC/ha-open-dpe/releases/latest)
    dans `custom_components/open_dpe` de votre dossier de configuration, puis
    redémarrez Home Assistant.

Puis [ajoutez et configurez l'intégration](configuration.md).

## Supprimer

1. Dans *Paramètres > Appareils et services > Open DPE*, supprimez
   l'intégration.
2. Supprimez **Open DPE** dans HACS, ou le dossier
   `custom_components/open_dpe`.
3. Redémarrez Home Assistant.

Les automatisations et les cartes qui utilisent ses capteurs ne fonctionnent
plus.
