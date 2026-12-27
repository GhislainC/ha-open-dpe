# Configuration

Allez dans *Paramètres > Appareils et services > Ajouter une intégration* et
choisissez **Open DPE**. Il n'y a ni compte ni clé à saisir.

![Les options d'Open DPE : nombre de jours et seuil de fiabilité](images/configure.png)

| Option | Valeurs | Par défaut | Rôle |
|---|---|---|---|
| **Nombre de jours** | 1 à 12 | 9 | nombre de capteurs de couleur quotidiens, à partir de J+1 |
| **Seuil de fiabilité** | 0 à 100 % | 15 % | avance de la couleur la plus probable sur la deuxième pour qu'un jour soit fiable (`reliable`) |

Pour les changer ensuite, sélectionnez la roue dentée de l'intégration.

!!! warning "Attention"

    Réduire le nombre de jours supprime les capteurs des jours au-delà : les
    automatisations qui les utilisent ne fonctionnent plus. Les autres capteurs
    couvrent toujours toute la prévision.

## Choisir un seuil

Prenons un jour prévu bleu à 50 %, blanc à 35 % et rouge à 15 %. La marge entre
les deux premières couleurs est de 15 points. Avec un seuil de 15 %, ce jour est
fiable. Avec 20 %, il ne l'est pas. Un seuil plus élevé est plus strict.
