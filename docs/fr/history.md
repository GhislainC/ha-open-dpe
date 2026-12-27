# Historique

`_j1` à `_j9` (jusqu'à `_j12`) décrivent un autre jour chaque matin : leurs
attributs ne sont donc pas enregistrés. Leurs états le sont : une intégration ne
peut pas les exclure elle-même. Pour le faire, ajoutez à `configuration.yaml` (à
fusionner avec une section `recorder:` existante), puis redémarrez :

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.open_dpe_tempo_j*
```

`sensor.open_dpe_*` exclut tous les capteurs. Adaptez le motif si vous les avez
renommés.
