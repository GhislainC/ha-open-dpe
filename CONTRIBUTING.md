# Contributing

Bug reports, ideas and pull requests are welcome, in English.

**En français :** les tickets (*issues*) en français sont les bienvenus. Le
code, les commits et les *pull requests* sont en anglais.

## Issues

Use the [issue forms](https://github.com/GhislainC/ha-open-dpe/issues/new/choose).
Before writing a large change, open an issue to discuss it.

The forecast itself comes from [open-dpe.fr](https://open-dpe.fr/tempo-forecast/):
this integration only reads it, so a wrong colour cannot be fixed here.

Report a security problem privately, with
[*Report a vulnerability*](https://github.com/GhislainC/ha-open-dpe/security/advisories/new),
not in an issue.

## Set up and check

With [uv](https://docs.astral.sh/uv/), which creates the environment on the
first run:

```shell
uv run pytest
uv run ruff check
uv run ruff format
uv run ty check
```

To see which lines the tests do not cover:

```shell
uv run pytest --cov --cov-report=term-missing
```

[prek](https://github.com/j178/prek) runs the linters, the formatter and the type
checker before each commit:

```shell
uv run prek install
uv run prek run --all-files
```

These tests use the Home Assistant version of `uv.lock`. Pull requests are also
tested on the oldest supported one, the `homeassistant` value of
[hacs.json](hacs.json). To do the same, put that value in place of `VERSION`:

```shell
uv run --isolated --no-project --python 3.14 \
  --with "pytest-homeassistant[bluetooth]==VERSION" pytest
```

The tests also run on each new Home Assistant beta and release, and an issue is
opened if they fail.

The JSON format of the live feed is checked every day too, and an issue is opened
if it changes. To run that check:

```shell
curl -sSfL -o feed.json https://open-dpe.fr/assets/tempo_days.json
OPEN_DPE_FEED=feed.json uv run pytest tests/test_live_feed.py
```

## What a change needs

- One subject per pull request.
- A test for each fix or new feature.
- The README updated when the behaviour changes. Update its French
  section too, where it covers the change.
- New or changed texts in `strings.json`, in `translations/en.json` (an
  identical copy) and in `translations/fr.json`, all under
  `custom_components/open_dpe/`.
- The `version` of `manifest.json` left at `0.0.0`: releasing sets it.

## Pull requests

Pull requests are squash merged. The title becomes the commit title and a line of
the release notes, so say what changes for users. The description becomes the
commit message.

Each pull request has one label, which sets its section in the release notes and
the next version: `breaking-change` or `enhancement` (minor version), `bug`,
`documentation`, `maintenance` or `dependencies` (patch version), or
`skip-changelog`. If you cannot set it, the maintainer does.

The `checks` and `labels` checks must pass before merging.

## AI-assisted contributions

You may use AI tools. The person who submits the change must have reviewed,
understood and tested it, and answers the review. An agent does not open issues
or pull requests, or post comments, unless that person asks for it.

The instructions for coding agents are in [AGENTS.md](AGENTS.md).

## Releasing

For the maintainer. Release Drafter keeps a draft release up to date. Publishing
it is the release: a workflow writes the version of the tag in `manifest.json`
and attaches the zip which HACS installs.

## Licence

Contributions are under the [MIT licence](LICENSE) of this repository.
