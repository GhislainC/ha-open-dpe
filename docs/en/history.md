# History

`_j1` to `_j9` (up to `_j12`) describe another day every morning, so their
attributes are not recorded. Their states still are: an integration cannot
exclude them itself. To do so, add this to `configuration.yaml` (merge it with
your `recorder:` section if you have one), then restart:

```yaml
recorder:
  exclude:
    entity_globs:
      - sensor.open_dpe_tempo_j*
```

Use `sensor.open_dpe_*` to exclude all the sensors. Adapt the pattern if you
renamed them.
